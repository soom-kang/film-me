import CoreGraphics
import CoreImage
import CoreImage.CIFilterBuiltins
import Foundation

/// 이 프레임에 쓰기로 미리 정한 피부 보정. 값이 없는 프레임은 보정하지 않는다.
struct SkinNote: Decodable {
    let circle: [Double]
    let strength: Double
    let shape: Shape
}

/// 허락받은 한 사람의 얼굴 피부만 약하게 고른다. 윤곽은 미리보기 때 정한 값만 쓰고 다시 찾지 않는다.
///
/// 화면을 고운 결, 중간 얼룩, 넓은 명암으로 나누고 중간 얼룩을 주로 줄인다. 넓은 명암에 든
/// 조명과 고운 결에 든 피부결은 남는다. 조금이라도 비치는 픽셀은 그대로 두고 알파는 고치지 않는다.
struct Skin {
    /// 완전히 불투명하다고 볼 알파. 흐린 화면의 반올림만 봐준다.
    private static let solid: Float = 0.998
    let context: CIContext
    let input: CGSize

    func apply(to image: CIImage, _ note: SkinNote) throws -> CIImage {
        let reach = CGFloat(note.circle[2]) * input.width * 1.05
        let center = CGPoint(x: CGFloat(note.circle[0]) * input.width,
                             y: (1 - CGFloat(note.circle[1])) * input.height)
        let area = CGRect(x: center.x - reach, y: center.y - reach, width: reach * 2,
                          height: reach * 2).integral.intersection(image.extent)
        guard note.strength > 0, !area.isNull, area.width >= 64, area.height >= 64 else {
            return image
        }
        let size = note.shape.face * Double(input.width)
        let mask = try cover(note.shape, area, CGFloat(size))
        let width = Int(area.width), height = Int(area.height)
        let clear = image.clampedToExtent()
        let near = try floats(clear.applyingGaussianBlur(sigma: size * 0.006), area)
        let wide = try floats(clear.applyingGaussianBlur(sigma: size * 0.05), area)
        let here = try floats(image, area)
        let veil = try floats(mask, area)
        var result = Data(count: width * height * 16)
        result.withUnsafeMutableBytes { raw in
            blend(raw.bindMemory(to: Float.self), here, near, wide, veil, Float(note.strength))
        }
        // 겹쳐 놓으면 비치는 픽셀이 두 번 섞인다. 고른 네모만 통째로 바꾼다.
        let swap = CIFilter.blendWithAlphaMask()
        swap.inputImage = CIImage(bitmapData: result, bytesPerRow: width * 16, size: area.size,
                                  format: .RGBAf, colorSpace: nil)
            .transformed(by: CGAffineTransform(translationX: area.minX, y: area.minY))
        swap.backgroundImage = image
        swap.maskImage = CIImage(color: .white).cropped(to: area)
        guard let done = swap.outputImage else { throw Failure.vision }
        return done.cropped(to: image.extent)
    }

    private func floats(_ image: CIImage, _ area: CGRect) throws -> [Float] {
        let width = Int(area.width), height = Int(area.height)
        var values = [Float](repeating: 0, count: width * height * 4)
        try values.withUnsafeMutableBytes { raw in
            guard let base = raw.baseAddress else { throw Failure.memory }
            try render(image, with: context, into: base, area, row: width * 16, format: .RGBAf)
        }
        return values
    }

    private func blend(_ result: UnsafeMutableBufferPointer<Float>, _ here: [Float],
                       _ near: [Float], _ wide: [Float], _ veil: [Float], _ strength: Float) {
        func opaque(_ at: Int) -> Bool {
            min(here[at + 3], near[at + 3], wide[at + 3]) > Self.solid
        }
        // 얼굴 안쪽의 평균 색과 밝기를 그 프레임의 피부 기준으로 삼는다.
        var red: Float = 0, green: Float = 0, light: Float = 0, count: Float = 0
        for at in stride(from: 0, to: veil.count, by: 4) where veil[at] > 0.8 && opaque(at) {
            let sum = max(wide[at] + wide[at + 1] + wide[at + 2], 0.001)
            red += wide[at] / sum
            green += wide[at + 1] / sum
            light += sum
            count += 1
        }
        guard count > 0 else {
            for at in here.indices { result[at] = here[at] }
            return
        }
        red /= count
        green /= count
        light /= count
        for at in stride(from: 0, to: here.count, by: 4) {
            guard opaque(at) else {
                for channel in at..<at + 4 { result[channel] = here[channel] }
                continue
            }
            let sum = max(near[at] + near[at + 1] + near[at + 2], 0.001)
            let away = hypotf(near[at] / sum - red, near[at + 1] / sum - green)
            // 머리카락처럼 색이나 밝기가 피부와 다른 곳은 뺀다.
            let tone = max(0, min(1, (0.09 - away) / 0.05))
            let dark = max(0, min(1, (sum / max(light, 0.001) - 0.3) / 0.2))
            let weight = min(1, max(0, veil[at])) * tone * dark * strength
            for channel in at..<at + 3 {
                let middle = near[channel] - wide[channel]
                let fine = here[channel] - near[channel]
                // 콧날이나 턱처럼 큰 차이는 윤곽이므로 건드리지 않는다.
                let keep = 1 / (1 + (middle / 0.05) * (middle / 0.05))
                result[channel] = here[channel] - weight * (0.6 * keep * middle + 0.18 * fine)
            }
            result[at + 3] = here[at + 3]
        }
    }

    /// 얼굴 윤곽에서 눈, 눈썹, 입을 뺀 부드러운 마스크.
    private func cover(_ shape: Shape, _ area: CGRect, _ size: CGFloat) throws -> CIImage {
        guard let canvas = CGContext(
            data: nil, width: Int(area.width), height: Int(area.height), bitsPerComponent: 8,
            bytesPerRow: 0, space: CGColorSpaceCreateDeviceGray(),
            bitmapInfo: CGImageAlphaInfo.none.rawValue) else { throw Failure.memory }
        func trace(_ points: [[Double]], fill: CGFloat, edge: CGFloat) {
            guard points.count > 2 else { return }
            let path = CGMutablePath()
            path.addLines(between: points.map {
                CGPoint(x: CGFloat($0[0]) * input.width - area.minX,
                        y: (1 - CGFloat($0[1])) * input.height - area.minY)
            })
            path.closeSubpath()
            canvas.setFillColor(gray: fill, alpha: 1)
            canvas.addPath(path)
            canvas.fillPath()
            canvas.setStrokeColor(gray: 0, alpha: 1)
            canvas.setLineWidth(edge)
            canvas.setLineJoin(.round)
            canvas.addPath(path)
            canvas.strokePath()
        }
        canvas.setFillColor(gray: 0, alpha: 1)
        canvas.fill(CGRect(origin: .zero, size: area.size))
        trace(shape.whole, fill: 1, edge: size * 0.06)
        for hole in shape.holes { trace(hole, fill: 0, edge: size * 0.07) }
        guard let drawn = canvas.makeImage() else { throw Failure.memory }
        return CIImage(cgImage: drawn, options: [.colorSpace: NSNull()])
            .transformed(by: CGAffineTransform(translationX: area.minX, y: area.minY))
            .clampedToExtent().applyingGaussianBlur(sigma: Double(size) * 0.025)
    }
}
