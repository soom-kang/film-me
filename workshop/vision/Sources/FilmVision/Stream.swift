import CoreGraphics
import CoreImage
import CoreVideo
import Darwin
import Foundation

let toolVersion = "1.3.0"
let protocolVersion = 2
let ellipseProtocol = 3
/// 프로세스 사이를 흐르는 픽셀 형식. 시작 정보에 적힌 값과 다르면 읽지 않는다.
let rawFormat = "rgba64le", seenFormat = "bgra"

/// 원인만 짧은 코드로 알린다. 경로나 좌표는 오류에 넣지 않는다.
enum Failure: String, Error {
    case usage, job, input, order, output, render, vision, memory
}

/// 표준 입력의 원시 프레임을 한 장씩 읽는다. 디스크에는 쓰지 않는다.
struct FrameSource {
    let size: Int

    /// 프레임 경계에서 끝났으면 false, 프레임 중간에 끊겼으면 오류다.
    func fill(_ buffer: UnsafeMutableRawPointer) throws -> Bool {
        var done = 0
        while done < size {
            let got = Darwin.read(STDIN_FILENO, buffer + done, min(size - done, 1 << 23))
            if got > 0 {
                done += got
            } else if got == 0 {
                break
            } else if errno != EINTR {
                throw Failure.input
            }
        }
        if done == 0 { return false }
        guard done == size else { throw Failure.input }
        return true
    }

    /// 약속한 프레임을 모두 읽은 뒤에 남은 자료가 있으면 짝이 어긋난 것이다.
    func finish() throws {
        var extra: UInt8 = 0
        guard Darwin.read(STDIN_FILENO, &extra, 1) == 0 else { throw Failure.input }
    }
}

func emit(_ buffer: UnsafeRawPointer, count: Int) throws {
    var done = 0
    while done < count {
        let put = Darwin.write(STDOUT_FILENO, buffer + done, min(count - done, 1 << 23))
        if put > 0 {
            done += put
        } else if put < 0 && errno != EINTR {
            throw Failure.output
        }
    }
}

func emit(_ data: Data) throws {
    try data.withUnsafeBytes { raw in
        if let base = raw.baseAddress { try emit(base, count: raw.count) }
    }
}

/// 긴 작업 기록도 한 줄씩만 메모리에 올린다.
final class LineSource {
    private let file: UnsafeMutablePointer<FILE>
    private var line: UnsafeMutablePointer<CChar>?
    private var capacity = 0
    private let decoder = JSONDecoder()

    init(path: String) throws {
        guard let opened = fopen(path, "r") else { throw Failure.job }
        file = opened
    }

    deinit {
        free(line)
        fclose(file)
    }

    func next<Value: Decodable>(_ type: Value.Type) throws -> Value {
        let length = getline(&line, &capacity, file)
        guard length > 0, let line else { throw Failure.job }
        do {
            return try decoder.decode(type, from: Data(bytes: line, count: length))
        } catch {
            throw Failure.job
        }
    }
}

func allocate(_ size: Int) throws -> UnsafeMutableRawPointer {
    var pointer: UnsafeMutableRawPointer?
    guard posix_memalign(&pointer, 16384, max(size, 1)) == 0, let pointer else {
        throw Failure.memory
    }
    return pointer
}

/// 저장 픽셀의 한 조각을 복사하지 않고 Vision에 보여 준다. 좌표는 왼쪽 위가 0이다.
func window(_ base: UnsafeMutableRawPointer, row: Int, _ area: CGRect) throws -> CVPixelBuffer {
    var buffer: CVPixelBuffer?
    let start = base + Int(area.minY) * row + Int(area.minX) * 4
    let status = CVPixelBufferCreateWithBytes(
        nil, Int(area.width), Int(area.height), kCVPixelFormatType_32BGRA, start, row,
        nil, nil, nil, &buffer)
    guard status == kCVReturnSuccess, let buffer else { throw Failure.memory }
    return buffer
}

/// 렌더가 실제로 끝난 버퍼만 돌려준다. 실패하면 앞 프레임이 남은 버퍼를 쓰지 않고 멈춘다.
func render(_ image: CIImage, with context: CIContext, into buffer: UnsafeMutableRawPointer,
            _ bounds: CGRect, row: Int, format: CIFormat) throws {
    let target = CIRenderDestination(
        bitmapData: buffer, width: Int(bounds.width), height: Int(bounds.height),
        bytesPerRow: row, format: format)
    target.isFlipped = true
    target.colorSpace = nil
    target.alphaMode = .premultiplied
    do {
        let task = try context.startTask(toRender: image, from: bounds, to: target, at: .zero)
        _ = try task.waitUntilCompleted()
    } catch {
        throw Failure.render
    }
}

func report(_ fields: [String: Any]) {
    guard let data = try? JSONSerialization.data(withJSONObject: fields) else { return }
    FileHandle.standardError.write(data + Data("\n".utf8))
}
