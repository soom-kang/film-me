import CoreGraphics
import CoreVideo
import Foundation
import Vision

/// 프레임 하나에서 본 대상의 중심. 출력 화면의 비율이고 왼쪽 위가 0이다. 놓쳤으면 이유만 있다.
struct Aim: Encodable {
    let i: Int
    var x: Double?, y: Double?
    var lost: String?
}

/// 가린 화면에서 고른 대상 하나를 따라간다. 무엇인지, 누구인지는 판단하지 않는다.
///
/// 분명하지 않으면 자리를 짐작해 채우지 않는다. 이유를 한 줄로 알리고 거기서 끝낸다.
final class Follower {
    private enum Loss: String, Error {
        /// 처음부터 따라갈 만한 모양이 없음, 화면 밖으로 나감, 도중에 놓침.
        case vague, edge, lost
    }

    /// 이보다 낮으면 의심하고, 몇 프레임 이어지거나 바닥까지 떨어지면 놓친 것으로 본다.
    private static let unsure: Float = 0.5, hopeless: Float = 0.3
    private static let patience = 3
    /// 한 프레임에 자기 크기의 절반 넘게 움직이거나 크기가 크게 바뀌면 다른 것을 잡은 것이다.
    private static let stride: CGFloat = 0.5, growth: CGFloat = 1.6
    private static let smallest: CGFloat = 16
    private let layers: LayerReader
    private let encoder = JSONEncoder()
    private let sequence = VNSequenceRequestHandler()
    private var guide: VNTrackObjectRequest?
    private var box: CGRect, place: CGRect
    private var doubts = 0

    init(path: String) throws {
        let reader = try LayerReader(path: path)
        guard let target = reader.header.target, target.count == 4,
              target[2] > 0, target[3] > 0 else { throw Failure.job }
        layers = reader
        box = CGRect(x: target[0] * Double(reader.width), y: target[1] * Double(reader.height),
                     width: target[2] * Double(reader.width),
                     height: target[3] * Double(reader.height))
        place = reader.bounds
    }

    func run() throws -> Int {
        for index in 0..<layers.header.records {
            let loss = try autoreleasepool { () throws -> Loss? in
                let layer = try layers.next()
                do {
                    if index == 0 { try begin(layer) } else { try advance(layer) }
                    return nil
                } catch let loss as Loss {
                    return loss
                }
            }
            if let loss {
                try tell(Aim(i: index, lost: loss.rawValue))
                return index + 1
            }
            try tell(Aim(i: index, x: tidy(box.midX / layers.bounds.width),
                         y: tidy(box.midY / layers.bounds.height)))
        }
        try layers.finish()
        return layers.header.records
    }

    private func tell(_ aim: Aim) throws { try emit(try encoder.encode(aim) + Data("\n".utf8)) }

    private func tidy(_ value: CGFloat) -> Double { (Double(value) * 1_000_000).rounded() / 1_000_000 }

    private func begin(_ layer: Layer) throws {
        guard inside(layer), vivid(layer), seed(layer.picture) else { throw Loss.vague }
        place = layer.place
    }

    private func advance(_ layer: Layer) throws {
        // 확대와 이동은 이미 아는 값이다. 대상이 그림과 함께 움직였을 자리와 견준다.
        let expected = moved(from: place, to: layer.place)
        place = layer.place
        if layer.fresh {
            box = expected
            guard inside(layer) else { throw Loss.edge }
            guard seed(layer.picture) else { throw Loss.lost }
        } else {
            guard let found = track(layer.picture), near(found, expected) else { throw Loss.lost }
            box = found
            guard inside(layer) else { throw Loss.edge }
        }
        guard vivid(layer) else { throw Loss.lost }
    }

    private func moved(from: CGRect, to: CGRect) -> CGRect {
        let x = to.width / from.width, y = to.height / from.height
        return CGRect(x: to.minX + (box.minX - from.minX) * x,
                      y: to.minY + (box.minY - from.minY) * y,
                      width: box.width * x, height: box.height * y)
    }

    private func near(_ found: CGRect, _ expected: CGRect) -> Bool {
        guard min(found.width, found.height) >= Self.smallest else { return false }
        let gap = hypot(found.midX - expected.midX, found.midY - expected.midY)
        let wide = found.width / expected.width, tall = found.height / expected.height
        return gap <= Self.stride * max(expected.width, expected.height)
            && max(wide, 1 / wide, tall, 1 / tall) <= Self.growth
    }

    /// 중심이 그림 안에 있고 절반 이상 보이는지.
    private func inside(_ layer: Layer) -> Bool {
        let area = layer.place.intersection(layers.bounds), shown = box.intersection(area)
        return min(box.width, box.height) >= Self.smallest
            && area.contains(CGPoint(x: box.midX, y: box.midY)) && !shown.isNull
            && shown.width * shown.height >= box.width * box.height / 2
    }

    /// 검은 보호 면이나 민무늬 벽처럼 밝기의 차이가 없는 곳은 어디로 움직였는지 알 수 없다.
    private func vivid(_ layer: Layer) -> Bool {
        let area = box.intersection(layer.place).intersection(layers.bounds), side = 32
        guard !area.isNull, area.width >= 4, area.height >= 4 else { return false }
        var sum = 0.0, squares = 0.0
        for row in 0..<side {
            let y = Int(area.minY + area.height * (CGFloat(row) + 0.5) / CGFloat(side))
            for column in 0..<side {
                let x = Int(area.minX + area.width * (CGFloat(column) + 0.5) / CGFloat(side))
                let at = (y * layers.width + x) * 4
                func part(_ channel: Int) -> Double {
                    Double(layer.pixels.load(fromByteOffset: at + channel, as: UInt8.self))
                }
                let light = 0.0722 * part(0) + 0.7152 * part(1) + 0.2126 * part(2)
                sum += light
                squares += light * light
            }
        }
        let count = Double(side * side), mean = sum / count
        return squares / count - mean * mean >= 4
    }

    // MARK: Vision

    /// 지금 화면의 `box`에서 추적을 새로 시작한다.
    private func seed(_ picture: CVPixelBuffer) -> Bool {
        if let guide {
            guide.isLastFrame = true
            _ = try? sequence.perform([guide], on: picture)
        }
        guide = nil
        doubts = 0
        let w = layers.bounds.width, h = layers.bounds.height
        let unit = CGRect(x: box.minX / w, y: 1 - box.maxY / h, width: box.width / w,
                          height: box.height / h)
            .intersection(CGRect(x: 0, y: 0, width: 1, height: 1))
        guard !unit.isNull else { return false }
        let request = VNTrackObjectRequest(
            detectedObjectObservation: VNDetectedObjectObservation(boundingBox: unit))
        request.trackingLevel = .accurate
        guard (try? sequence.perform([request], on: picture)) != nil else { return false }
        if let seen = request.results?.first as? VNDetectedObjectObservation {
            request.inputObservation = seen
        }
        guide = request
        return true
    }

    private func track(_ picture: CVPixelBuffer) -> CGRect? {
        guard let guide, (try? sequence.perform([guide], on: picture)) != nil,
              let seen = guide.results?.first as? VNDetectedObjectObservation else { return nil }
        doubts = seen.confidence < Self.unsure ? doubts + 1 : 0
        guard seen.confidence >= Self.hopeless, doubts <= Self.patience else { return nil }
        guide.inputObservation = seen
        let unit = seen.boundingBox, w = layers.bounds.width, h = layers.bounds.height
        return CGRect(x: unit.minX * w, y: (1 - unit.maxY) * h, width: unit.width * w,
                      height: unit.height * h)
    }
}
