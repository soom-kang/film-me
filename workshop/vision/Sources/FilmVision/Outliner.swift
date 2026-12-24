import CoreGraphics
import CoreVideo
import Foundation
import Vision

struct OutlineHeader: Decodable {
    let version: Int
    let format: String
    let input: [Int]
    let records: Int
}

/// 윤곽을 찾을 원본 프레임 하나와 허락받은 사람의 자리.
struct FaceNote: Decodable {
    let pts: Int
    let circle: [Double]
    let turn: Int
}

/// 얼굴 윤곽과 제외할 눈, 눈썹, 입. 좌표는 회전 전 저장 픽셀의 비율이고 왼쪽 위가 0이다.
struct Shape: Codable {
    let face: Double
    let whole: [[Double]]
    let holes: [[[Double]]]

    var sound: Bool {
        face > 0 && whole.count > 2 && (whole + holes.flatMap { $0 }).allSatisfy { $0.count == 2 }
    }
}

struct Contour: Encodable {
    let pts: Int
    let shape: Shape?
}

/// 피부 보정에 쓸 얼굴 윤곽을 한 번만 찾는다. 합성은 여기서 정한 값만 읽는다.
///
/// 분명하지 않으면 shape를 비운다. 비운 프레임에서는 보정하지 않는다.
final class Outliner {
    private let lines: LineSource
    private let header: OutlineHeader
    private let width: CGFloat, height: CGFloat
    private let source: FrameSource
    private let frame: UnsafeMutableRawPointer
    private let encoder = JSONEncoder()

    init(path: String) throws {
        let reader = try LineSource(path: path)
        let given = try reader.next(OutlineHeader.self)
        guard given.version == protocolVersion, given.format == seenFormat,
              given.input.count == 2, given.records > 0,
              given.input.allSatisfy({ (2...16384).contains($0) }) else { throw Failure.job }
        let size = given.input[0] * given.input[1] * 4
        lines = reader
        header = given
        width = CGFloat(given.input[0])
        height = CGFloat(given.input[1])
        source = FrameSource(size: size)
        frame = try allocate(size)
    }

    deinit { free(frame) }

    func run() throws -> Int {
        var last: Int?
        for _ in 0..<header.records {
            let note = try lines.next(FaceNote.self)
            guard note.circle.count == 3, [0, 90, 180, 270].contains(note.turn) else {
                throw Failure.job
            }
            guard last.map({ note.pts > $0 }) ?? true else { throw Failure.order }
            guard try source.fill(frame) else { throw Failure.input }
            last = note.pts
            let shape = try autoreleasepool { try outline(note) }
            try emit(try encoder.encode(Contour(pts: note.pts, shape: shape)) + Data("\n".utf8))
        }
        try source.finish()
        return header.records
    }

    private func outline(_ note: FaceNote) throws -> Shape? {
        let center = CGPoint(x: CGFloat(note.circle[0]) * width, y: CGFloat(note.circle[1]) * height)
        let radius = CGFloat(note.circle[2]) * width, reach = radius * 1.05
        let area = CGRect(x: center.x - reach, y: center.y - reach, width: reach * 2,
                          height: reach * 2).integral
            .intersection(CGRect(x: 0, y: 0, width: width, height: height))
        guard !area.isNull, area.width >= 64, area.height >= 64 else { return nil }
        let request = VNDetectFaceLandmarksRequest()
        try VNImageRequestHandler(
            cvPixelBuffer: try window(frame, row: header.input[0] * 4, area),
            orientation: imageOrientation(note.turn), options: [:]).perform([request])
        guard let found = request.results else { throw Failure.vision }
        // 얼굴이 둘 이상이면 누구의 윤곽인지 정하지 않는다.
        guard found.count == 1, let face = found.first, face.confidence >= 0.6,
              let marks = face.landmarks, let jaw = marks.faceContour,
              let leftBrow = marks.leftEyebrow, let rightBrow = marks.rightEyebrow,
              let leftEye = marks.leftEye, let rightEye = marks.rightEye,
              let lips = marks.outerLips else { return nil }
        let turned = note.turn == 90 || note.turn == 270
        let upright = turned ? CGSize(width: area.height, height: area.width) : area.size
        let size = face.boundingBox.width * upright.width

        func stored(_ point: CGPoint) -> CGPoint {
            let part = restore(point, upright, note.turn)
            return CGPoint(x: area.minX + part.x * area.width, y: area.minY + part.y * area.height)
        }
        func ratios(_ points: [CGPoint]) -> [[Double]] {
            points.map(stored).map { [tidy($0.x / width), tidy($0.y / height)] }
        }
        // 찾은 얼굴이 허락받은 자취의 한가운데에 있어야 한다.
        let middle = stored(CGPoint(x: face.boundingBox.midX * upright.width,
                                    y: face.boundingBox.midY * upright.height))
        guard size >= 48, hypot(middle.x - center.x, middle.y - center.y) < radius * 0.5 else {
            return nil
        }
        let lift = face.boundingBox.height * upright.height * 0.2
        let brows = [leftBrow, rightBrow].flatMap { $0.pointsInImage(imageSize: upright) }
            .map { CGPoint(x: $0.x, y: $0.y + lift) }
        let shape = Shape(
            face: tidy(size / width),
            whole: ratios(hull(jaw.pointsInImage(imageSize: upright) + brows)),
            holes: [leftBrow, rightBrow, leftEye, rightEye, lips]
                .map { ratios(hull($0.pointsInImage(imageSize: upright))) })
        return shape.sound ? shape : nil
    }

    private func tidy(_ value: CGFloat) -> Double { (Double(value) * 100000).rounded() / 100000 }

    /// 바른 화면의 점(왼쪽 아래가 0)을 회전 전 조각의 비율(왼쪽 위가 0)로 되돌린다.
    private func restore(_ point: CGPoint, _ upright: CGSize, _ turn: Int) -> CGPoint {
        let u = point.x / upright.width, v = 1 - point.y / upright.height
        switch turn {
        case 90: return CGPoint(x: v, y: 1 - u)
        case 180: return CGPoint(x: 1 - u, y: 1 - v)
        case 270: return CGPoint(x: 1 - v, y: u)
        default: return CGPoint(x: u, y: v)
        }
    }

    private func hull(_ points: [CGPoint]) -> [CGPoint] {
        let sorted = points.sorted { ($0.x, $0.y) < ($1.x, $1.y) }
        guard sorted.count > 2 else { return sorted }
        func half(_ line: [CGPoint]) -> [CGPoint] {
            var kept: [CGPoint] = []
            for point in line {
                while kept.count > 1 {
                    let a = kept[kept.count - 2], b = kept[kept.count - 1]
                    let turn = (b.x - a.x) * (point.y - a.y) - (b.y - a.y) * (point.x - a.x)
                    if turn > 0 { break }
                    kept.removeLast()
                }
                kept.append(point)
            }
            return Array(kept.dropLast())
        }
        return half(sorted) + half(sorted.reversed())
    }
}
