import CoreGraphics
import CoreImage
import CoreImage.CIFilterBuiltins
import Foundation

struct ComposeHeader: Decodable {
    let version: Int
    let format: String
    let input: [Int], output: [Int]
    let records: Int, reads: Int
    let sourceAlpha: Bool, keepAlpha: Bool
}

/// 출력 프레임 하나. 원과 네모는 회전 전 저장 픽셀의 비율이고 `place`는 출력 픽셀이다.
///
/// `pts`는 이 프레임이 보여 줄 원본 프레임이다. 새로 읽으면 앞보다 뒤여야 하고, 반복이면 지금
/// 들고 있는 프레임과 같아야 한다. 빈 화면에는 둘 다 없다. 가림은 이 짝이 맞을 때만 옳은 화면에 놓인다.
struct FrameNote: Decodable {
    let read: Bool, blank: Bool
    let pts: Int?
    let rotate: Int
    let tilt: Double, cover: Double
    let circles: [[Double]], boxes: [[Double]]
    let ellipses: [[Double]]?
    let skin: SkinNote?
    let crop: [Double], place: [Double]
}

/// 저장 픽셀에서 사람을 먼저 가리고, 회전과 기울기와 확대를 한 번의 변환으로 적용한다.
final class Composer {
    private let lines: LineSource
    private let header: ComposeHeader
    private let input: CGSize, output: CGSize
    private let source: FrameSource
    private let frame: UnsafeMutableRawPointer, canvas: UnsafeMutableRawPointer
    private let context: CIContext

    init(path: String) throws {
        let reader = try LineSource(path: path)
        let given = try reader.next(ComposeHeader.self)
        guard [protocolVersion, ellipseProtocol].contains(given.version), given.format == rawFormat,
              given.input.count == 2, given.output.count == 2,
              (given.input + given.output).allSatisfy({ (2...16384).contains($0) }),
              given.records > 0, given.reads >= 0 else { throw Failure.job }
        let taken = given.input[0] * given.input[1] * 8
        lines = reader
        header = given
        input = CGSize(width: given.input[0], height: given.input[1])
        output = CGSize(width: given.output[0], height: given.output[1])
        source = FrameSource(size: taken)
        // 색은 이미 709로 바꾼 값이므로 Core Image가 다시 변환하지 않게 한다.
        context = CIContext(options: [
            .workingColorSpace: NSNull(), .outputColorSpace: NSNull(),
            .workingFormat: NSNumber(value: CIFormat.RGBAh.rawValue), .cacheIntermediates: false,
        ])
        frame = try allocate(taken)
        canvas = try allocate(given.output[0] * given.output[1] * 8)
    }

    deinit {
        free(frame)
        free(canvas)
    }

    func run() throws -> (frames: Int, reads: Int) {
        var frames = 0, reads = 0, held: Int?
        for _ in 0..<header.records {
            let note = try lines.next(FrameNote.self)
            if header.version == ellipseProtocol {
                guard note.circles.isEmpty, note.boxes.isEmpty, note.skin == nil,
                      (note.ellipses ?? []).allSatisfy({ e in
                          e.count == 6 && e.allSatisfy { $0.isFinite }
                              && (0...1).contains(e[0]) && (0...1).contains(e[1])
                              && e[2] > 0 && e[3] > 0 && e[5] > 0
                      }) else { throw Failure.job }
            } else if note.ellipses != nil {
                throw Failure.job
            }
            guard note.crop.count == 4, note.place.count == 4, note.cover >= 1,
                  note.circles.allSatisfy({ $0.count == 3 }),
                  note.boxes.allSatisfy({ $0.count == 4 }),
                  note.skin.map({ $0.circle.count == 3 && $0.shape.sound }) ?? true else {
                throw Failure.job
            }
            guard !note.blank || (!note.read && note.pts == nil) else { throw Failure.order }
            try autoreleasepool {
                if note.read {
                    guard let pts = note.pts, held.map({ pts > $0 }) ?? true else {
                        throw Failure.order
                    }
                    guard try source.fill(frame) else { throw Failure.input }
                    held = pts
                    reads += 1
                }
                guard note.blank || (held != nil && note.pts == held) else { throw Failure.order }
                try draw(note)
                try emit(canvas, count: header.output[0] * header.output[1] * 8)
                frames += 1
            }
        }
        guard reads == header.reads else { throw Failure.job }
        try source.finish()
        return (frames, reads)
    }

    private func draw(_ note: FrameNote) throws {
        let bounds = CGRect(origin: .zero, size: output)
        let ground = CIImage(color: header.keepAlpha ? .clear : .black).cropped(to: bounds)
        var picture = ground
        if !note.blank { picture = try placed(note, bounds).composited(over: ground) }
        if header.keepAlpha { picture = picture.unpremultiplyingAlpha() }
        try render(picture, with: context, into: canvas, bounds, row: header.output[0] * 8,
                   format: .RGBA16)
    }

    private func placed(_ note: FrameNote, _ bounds: CGRect) throws -> CIImage {
        let data = Data(bytesNoCopy: frame, count: source.size, deallocator: .none)
        let raw = CIImage(bitmapData: data, bytesPerRow: header.input[0] * 8, size: input,
                          format: .RGBA16, colorSpace: nil)
        let original = header.sourceAlpha ? raw.premultiplyingAlpha()
            : raw.settingAlphaOne(in: raw.extent)
        var picture = original
        // 사람을 먼저 가리고 피부는 가린 화면에서만 고른다. 피부 보정은 가리기 전 픽셀을 받지 않는다.
        for circle in note.circles { picture = try veiled(picture, original, pixels(circle)) }
        // 각 타원은 같은 원본에서 한 번만 흐린다. 겹치는 곳은 더 강한 마스크를 나중에 놓는다.
        for ellipse in (note.ellipses ?? []).sorted(by: { $0[5] < $1[5] }) {
            picture = try masked(picture, original, ellipse)
        }
        for item in note.boxes {
            let box = item.map { CGFloat($0) }
            let area = CGRect(x: box[0] * input.width, y: input.height * (1 - box[1] - box[3]),
                              width: box[2] * input.width, height: box[3] * input.height).integral
                .intersection(original.extent)
            guard !area.isNull else { continue }
            picture = CIImage(color: .black).cropped(to: area).composited(over: picture)
        }
        if let skin = note.skin {
            picture = try Skin(context: context, input: input).apply(to: picture, skin)
        }
        let (matrix, scale) = try transform(note)
        let spot = note.place.map { CGFloat($0) }
        let place = CGRect(x: spot[0], y: output.height - spot[1] - spot[3], width: spot[2],
                           height: spot[3])
        return picture.clampedToExtent()
            .transformed(by: matrix, highQualityDownsample: scale < 0.75)
            .cropped(to: place.intersection(bounds))
    }

    /// 비율 좌표(왼쪽 위가 0)를 Core Image 픽셀(왼쪽 아래가 0)로 바꾼다.
    private func pixels(_ circle: [Double]) -> [CGFloat] {
        let part = circle.map { CGFloat($0) }
        return [part[0] * input.width, (1 - part[1]) * input.height, part[2] * input.width]
    }

    /// 크게 줄인 뒤 흐려서 되돌릴 수 없는 그림으로 원 안을 채운다.
    private func veiled(_ picture: CIImage, _ original: CIImage,
                        _ circle: [CGFloat]) throws -> CIImage {
        let radius = max(circle[2], 4), reach = radius * 1.1 + 4, cell = max(radius / 3, 2)
        let area = CGRect(x: circle[0] - reach, y: circle[1] - reach, width: reach * 2,
                          height: reach * 2)
        let soft = original.clampedToExtent().applyingGaussianBlur(sigma: Double(cell * 0.6))
            .cropped(to: area)
            .transformed(by: CGAffineTransform(scaleX: 1 / cell, y: 1 / cell))
            .clampedToExtent().applyingGaussianBlur(sigma: 1)
            .transformed(by: CGAffineTransform(scaleX: cell, y: cell))
            .cropped(to: area)
        let ring = CIFilter.radialGradient()
        ring.center = CGPoint(x: circle[0], y: circle[1])
        ring.radius0 = Float(radius)
        ring.radius1 = Float(radius * 1.06 + 1)
        ring.color0 = .white
        ring.color1 = .clear
        let mix = CIFilter.blendWithAlphaMask()
        mix.inputImage = soft
        mix.backgroundImage = picture
        mix.maskImage = ring.outputImage?.cropped(to: area)
        guard mix.maskImage != nil, let done = mix.outputImage else { throw Failure.vision }
        return done.cropped(to: original.extent)
    }

    /// 저장 화면 폭으로 정규화한 반축과 표준편차. Core Image의 Y축 전환은 회전 부호에도 적용한다.
    private func masked(_ picture: CIImage, _ original: CIImage,
                        _ ellipse: [Double]) throws -> CIImage {
        let p = ellipse.map { CGFloat($0) }
        let cx = p[0] * input.width, cy = (1 - p[1]) * input.height
        let rx = p[2] * input.width, ry = p[3] * input.width
        let reach = max(rx, ry) * 1.14 + 2
        let area = CGRect(x: cx - reach, y: cy - reach, width: 2 * reach, height: 2 * reach)
            .intersection(original.extent)
        guard !area.isNull else { throw Failure.job }
        let gradient = CIFilter.radialGradient()
        gradient.center = .zero
        gradient.radius0 = 100
        gradient.radius1 = 114
        gradient.color0 = .white
        gradient.color1 = .clear
        let position = CGAffineTransform(translationX: cx, y: cy)
            .rotated(by: -p[4]).scaledBy(x: rx / 100, y: ry / 100)
        let mix = CIFilter.blendWithAlphaMask()
        mix.maskImage = gradient.outputImage?.transformed(by: position).cropped(to: area)
        mix.inputImage = original.clampedToExtent()
            .applyingGaussianBlur(sigma: max(1, ellipse[5] * Double(input.width)))
            .cropped(to: area)
        mix.backgroundImage = picture
        guard mix.maskImage != nil, let done = mix.outputImage else { throw Failure.vision }
        return done.cropped(to: original.extent)
    }

    /// 저장 픽셀에서 출력 픽셀까지의 변환 전체. 방향과 기울기는 여기에서 한 번만 들어간다.
    private func transform(_ note: FrameNote) throws -> (CGAffineTransform, CGFloat) {
        let w = input.width, h = input.height
        let turn: CGAffineTransform, upright: CGSize
        switch note.rotate {
        case 0: (turn, upright) = (.identity, input)
        case 90:
            turn = CGAffineTransform(a: 0, b: 1, c: -1, d: 0, tx: h, ty: 0)
            upright = CGSize(width: h, height: w)
        case 180:
            turn = CGAffineTransform(a: -1, b: 0, c: 0, d: -1, tx: w, ty: h)
            upright = input
        case 270:
            turn = CGAffineTransform(a: 0, b: -1, c: 1, d: 0, tx: 0, ty: w)
            upright = CGSize(width: h, height: w)
        default: throw Failure.job
        }
        let crop = note.crop.map { CGFloat($0) }, place = note.place.map { CGFloat($0) }
        guard crop[2] > 0, crop[3] > 0, place[2] > 0, place[3] > 0 else { throw Failure.job }
        let cover = CGFloat(note.cover), angle = CGFloat(note.tilt) * CGFloat.pi / 180
        let x = place[2] / (crop[2] * upright.width), y = place[3] / (crop[3] * upright.height)
        // 위에서 아래로 세는 좌표에서는 양의 각이 시계 방향이다.
        let level = CGAffineTransform(translationX: -upright.width / 2, y: -upright.height / 2)
            .concatenating(CGAffineTransform(scaleX: cover, y: cover))
            .concatenating(CGAffineTransform(rotationAngle: angle))
            .concatenating(CGAffineTransform(translationX: upright.width / 2,
                                             y: upright.height / 2))
        let fit = CGAffineTransform(a: x, b: 0, c: 0, d: y,
                                    tx: place[0] - crop[0] * upright.width * x,
                                    ty: place[1] - crop[1] * upright.height * y)
        let matrix = CGAffineTransform(a: 1, b: 0, c: 0, d: -1, tx: 0, ty: h)
            .concatenating(turn).concatenating(level).concatenating(fit)
            .concatenating(CGAffineTransform(a: 1, b: 0, c: 0, d: -1, tx: 0, ty: output.height))
        return (matrix, min(x, y) * cover)
    }
}
