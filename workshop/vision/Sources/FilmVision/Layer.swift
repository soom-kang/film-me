import CoreGraphics
import CoreVideo
import Foundation

struct LayerHeader: Decodable {
    let version: Int
    let format: String
    let input: [Int]
    let records: Int
    /// 따라갈 대상. 첫 화면의 비율이고 왼쪽 위가 0이다. 사람의 윤곽을 구할 때는 없다.
    let target: [Double]?
}

/// 출력 프레임 하나에서 그림이 놓인 자리와 최상위 검은 보호 면. 좌표는 출력 화면의 비율이다.
struct LayerNote: Decodable {
    let place: [Double]
    let masks: [[Double]]
    /// 구도가 앞 프레임에서 이어지지 않는다. 앞에서 쌓은 근거를 그대로 쓰지 않는다.
    let fresh: Bool
}

/// Vision에 보여 줄 화면 한 장. `place`는 출력 픽셀이고 왼쪽 위가 0이다.
struct Layer {
    let picture: CVPixelBuffer
    let pixels: UnsafeMutableRawPointer
    let place: CGRect
    let fresh: Bool
}

/// Composer가 이미 가리고 방향과 구도까지 잡은 화면만 받는다. 원본 프레임은 여기로 오지 않는다.
///
/// 최상위 보호 면까지 검게 덮은 뒤에야 Vision이 화면을 본다.
final class LayerReader {
    let header: LayerHeader
    let width: Int, height: Int
    let bounds: CGRect
    private let lines: LineSource
    private let source: FrameSource
    private let raw: UnsafeMutableRawPointer
    private let memory: [UnsafeMutableRawPointer]
    private var count = 0

    init(path: String) throws {
        let reader = try LineSource(path: path)
        let given = try reader.next(LayerHeader.self)
        guard given.version == protocolVersion, given.format == rawFormat,
              given.input.count == 2, given.records > 0,
              given.input.allSatisfy({ (2...16384).contains($0) }) else { throw Failure.job }
        header = given
        width = given.input[0]
        height = given.input[1]
        bounds = CGRect(x: 0, y: 0, width: given.input[0], height: given.input[1])
        lines = reader
        source = FrameSource(size: given.input[0] * given.input[1] * 8)
        raw = try allocate(given.input[0] * given.input[1] * 8)
        // 앞 프레임을 아직 읽는 요청이 있을 수 있으므로 세 장을 돌려 쓴다.
        memory = try (0..<3).map { _ in try allocate(given.input[0] * given.input[1] * 4) }
    }

    deinit {
        free(raw)
        memory.forEach { free($0) }
    }

    func next() throws -> Layer {
        let note = try lines.next(LayerNote.self)
        guard note.place.count == 4, note.place[2] > 0, note.place[3] > 0,
              note.masks.allSatisfy({ $0.count == 4 }) else { throw Failure.job }
        let place = CGRect(x: note.place[0] * Double(width), y: note.place[1] * Double(height),
                           width: note.place[2] * Double(width),
                           height: note.place[3] * Double(height))
        guard place.intersects(bounds) else { throw Failure.job }
        guard try source.fill(raw) else { throw Failure.input }
        let base = memory[count % memory.count]
        count += 1
        convert(into: base)
        for mask in note.masks { cover(mask, base) }
        return Layer(picture: try window(base, row: width * 4, bounds), pixels: base, place: place,
                     fresh: note.fresh)
    }

    func finish() throws { try source.finish() }

    /// 16비트 RGBA의 위쪽 8비트만 BGRA로 옮긴다. 배경은 Composer가 이미 검게 채웠다.
    private func convert(into base: UnsafeMutableRawPointer) {
        let from = raw.assumingMemoryBound(to: UInt16.self)
        let to = base.assumingMemoryBound(to: UInt8.self)
        for at in stride(from: 0, to: width * height * 4, by: 4) {
            to[at] = UInt8(truncatingIfNeeded: from[at + 2] >> 8)
            to[at + 1] = UInt8(truncatingIfNeeded: from[at + 1] >> 8)
            to[at + 2] = UInt8(truncatingIfNeeded: from[at] >> 8)
            to[at + 3] = 255
        }
    }

    /// 최종 화면의 검은 면과 같은 방식으로 짝수 픽셀까지 바깥쪽으로 넓힌다.
    private func cover(_ mask: [Double], _ base: UnsafeMutableRawPointer) {
        let w = Double(width), h = Double(height)
        let left = max(0, 2 * (mask[0] * w / 2).rounded(.down))
        let top = max(0, 2 * (mask[1] * h / 2).rounded(.down))
        let right = min(w, 2 * ((mask[0] + mask[2]) * w / 2).rounded(.up))
        let bottom = min(h, 2 * ((mask[1] + mask[3]) * h / 2).rounded(.up))
        guard left < right, top < bottom else { return }
        for row in Int(top)..<Int(bottom) {
            for column in Int(left)..<Int(right) {
                base.storeBytes(of: UInt32(0xFF00_0000), toByteOffset: (row * width + column) * 4,
                                as: UInt32.self)
            }
        }
    }
}
