import Accelerate
import CoreGraphics
import CoreVideo
import Foundation
import Vision

/// 가린 화면에서 사람의 윤곽을 구해 프레임마다 회색 한 장으로 낸다. 사람이 흰색이다.
///
/// 앞뒤 관계를 그리는 데만 쓴다. 누구인지 판단하지 않고, 사람을 가리는 원을 대신하지 않는다.
final class Silhouette {
    /// 크기를 바꿀 때 생기는 옅은 잔물결을 검정과 흰색으로 정리한다. 머리카락의 중간값은 남긴다.
    private static let levels: [UInt8] = (0...255).map { value in
        UInt8(min(max((value - 10) * 255 / 235, 0), 255))
    }
    private let layers: LayerReader
    private let canvas: UnsafeMutableRawPointer
    private var sequence = VNSequenceRequestHandler()
    private var request = VNGeneratePersonSegmentationRequest()

    init(path: String) throws {
        let reader = try LayerReader(path: path)
        guard reader.header.target == nil else { throw Failure.job }
        layers = reader
        canvas = try allocate(reader.width * reader.height)
    }

    deinit { free(canvas) }

    func run() throws -> Int {
        for index in 0..<layers.header.records {
            try autoreleasepool {
                let layer = try layers.next()
                if index == 0 || layer.fresh { renew() }
                try draw(try find(layer.picture), layer.place)
                try emit(canvas, count: layers.width * layers.height)
            }
        }
        try layers.finish()
        return layers.header.records
    }

    /// 이 요청은 앞 프레임의 결과를 이어 쓴다. 구도가 튄 자리에서는 새로 시작한다.
    private func renew() {
        sequence = VNSequenceRequestHandler()
        request = VNGeneratePersonSegmentationRequest()
        request.qualityLevel = .accurate
        request.outputPixelFormat = kCVPixelFormatType_OneComponent8
    }

    private func find(_ picture: CVPixelBuffer) throws -> CVPixelBuffer {
        try sequence.perform([request], on: picture)
        // 사람이 없으면 검은 그림이 온다. 그림 자체가 없으면 찾지 못한 것이므로 멈춘다.
        guard let mask = request.results?.first?.pixelBuffer,
              CVPixelBufferGetPixelFormatType(mask) == kCVPixelFormatType_OneComponent8 else {
            throw Failure.vision
        }
        return mask
    }

    /// Vision의 그림을 출력 크기로 되돌린다. 그림이 놓이지 않은 여백은 언제나 검정이다.
    private func draw(_ mask: CVPixelBuffer, _ place: CGRect) throws {
        guard CVPixelBufferLockBaseAddress(mask, .readOnly) == kCVReturnSuccess else {
            throw Failure.vision
        }
        defer { CVPixelBufferUnlockBaseAddress(mask, .readOnly) }
        guard let base = CVPixelBufferGetBaseAddress(mask) else { throw Failure.vision }
        let width = layers.width, height = layers.height
        var small = vImage_Buffer(
            data: base, height: vImagePixelCount(CVPixelBufferGetHeight(mask)),
            width: vImagePixelCount(CVPixelBufferGetWidth(mask)),
            rowBytes: CVPixelBufferGetBytesPerRow(mask))
        var full = vImage_Buffer(data: canvas, height: vImagePixelCount(height),
                                 width: vImagePixelCount(width), rowBytes: width)
        guard vImageScale_Planar8(&small, &full, nil, vImage_Flags(kvImageNoFlags))
                == kvImageNoError else { throw Failure.render }
        let area = place.integral.intersection(layers.bounds)
        let left = Int(area.minX), right = Int(area.maxX)
        let rows = Int(area.minY)..<Int(area.maxY)
        let bytes = canvas.assumingMemoryBound(to: UInt8.self)
        Self.levels.withUnsafeBufferPointer { levels in
            for row in 0..<height {
                let line = bytes + row * width
                guard rows.contains(row) else {
                    memset(line, 0, width)
                    continue
                }
                memset(line, 0, left)
                for column in left..<right { line[column] = levels[Int(line[column])] }
                memset(line + right, 0, width - right)
            }
        }
    }
}
