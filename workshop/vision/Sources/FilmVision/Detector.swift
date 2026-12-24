import CoreGraphics
import CoreVideo
import Foundation
import ImageIO
import Vision

struct DetectJob: Decodable {
    let version: Int
    let format: String
    let input: [Int]
    let turn: Int
    let interval: Int
    let bridge: Int
    let tiles: Bool
}

/// 한 프레임에서 찾은 얼굴이나 머리. 좌표는 회전 전 저장 픽셀이고 왼쪽 위가 0이다.
struct Spot {
    var box: CGRect
    /// 찾은 물체 전체. 머리는 그 머리를 짐작한 상반신이다.
    var whole: CGRect
    var kind: String
    var confidence: Double
    var front: Bool
    var turn: Int
    /// 이 프레임에서 이 후보를 낸 Vision 호출. 조각과 방향마다 번호가 다르고, 합친 후보에는 모두 남는다.
    var calls: Set<Int>
    /// 조각의 안쪽 경계에 걸려 일부만 보인 후보.
    var cut = false
    /// 옆 후보와 같은 사람인지 가를 수 없는 후보.
    var doubt = false

    var center: CGPoint { CGPoint(x: box.midX, y: box.midY) }
    var radius: CGFloat { hypot(box.width, box.height) / 2 }

    func gap(to other: Spot) -> CGFloat {
        hypot(center.x - other.center.x, center.y - other.center.y)
    }
}

/// 이어진 한 사람의 자취. 끊기거나 다른 사람과 스치면 번호를 새로 받는다.
final class Trail {
    var id: Int
    var spot: Spot
    /// 이 프레임의 근거. face와 head는 찾은 것, follow는 추적만 한 것, lost는 놓친 것이다.
    var sign: String
    /// 찾기로 확인하지 못한 프레임 수와 자리도 모르는 프레임 수.
    var missed = 0, lost = 0
    var followed = false
    var doubt: Bool
    var broken = false
    /// 이 프레임을 마지막으로 거둔다.
    var over = false
    /// 0은 혼자, 1은 다른 사람과 스침, 2는 누구인지 가를 수 없음.
    var crowd = 0, calm = 0
    var guide: VNTrackObjectRequest?

    /// 덮을 원의 반지름. 놓친 동안 움직였을 수 있으므로 마지막 자리를 조금씩 넓힌다.
    var reach: CGFloat { spot.radius * (1 + min(CGFloat(lost) * 0.02, 0.6)) }

    init(id: Int, spot: Spot) {
        self.id = id
        self.spot = spot
        sign = spot.kind
        doubt = spot.doubt
    }
}

struct Sighting: Encodable {
    let id: Int
    let x: Double, y: Double, r: Double, p: Double
    let k: String
    let f: Bool
    /// 누구인지 가를 수 없는 프레임. 예외를 적용하지 않는다.
    let u: Bool
}

struct Sight: Encodable {
    let i: Int
    let seen: [Sighting]
}

func imageOrientation(_ turn: Int) -> CGImagePropertyOrientation {
    switch turn {
    case 90: return .right
    case 180: return .down
    case 270: return .left
    default: return .up
    }
}

/// 네 직각 방향으로 후보를 찾고 Vision 추적으로 사이를 잇는다. 누구인지는 판단하지 않는다.
///
/// 확실하지 않으면 번호를 나누고 그 상태를 함께 낸다. 놓친 사람도 지우지 않고 lost로 알린다.
final class Detector {
    private static let guides = 12
    private static let rivalry: CGFloat = 0.35
    private let job: DetectJob
    private let width: Int, height: Int
    private let frame: CGRect
    private let source: FrameSource
    private let memory: [UnsafeMutableRawPointer]
    private let sequence = VNSequenceRequestHandler()
    private let encoder = JSONEncoder()
    private var trails: [Trail] = []
    private var recent: [Int: Int] = [:]
    private var next = 1
    /// 이 프레임에서 Vision에 물은 횟수.
    private var asked = 0

    init(path: String) throws {
        let given = try LineSource(path: path).next(DetectJob.self)
        guard given.version == protocolVersion, given.format == seenFormat,
              given.input.count == 2, given.interval > 0,
              given.input.allSatisfy({ (2...16384).contains($0) }), given.bridge >= 0,
              [0, 90, 180, 270].contains(given.turn) else { throw Failure.job }
        let size = given.input[0] * given.input[1] * 4
        job = given
        width = given.input[0]
        height = given.input[1]
        frame = CGRect(x: 0, y: 0, width: given.input[0], height: given.input[1])
        source = FrameSource(size: size)
        // 추적기가 바로 앞 프레임을 아직 읽을 수 있으므로 세 장을 돌려 쓴다.
        memory = try (0..<3).map { _ in try allocate(size) }
    }

    deinit { memory.forEach { free($0) } }

    func run() throws -> Int {
        var index = 0
        while try source.fill(memory[index % memory.count]) {
            try autoreleasepool { try step(index) }
            index += 1
        }
        guard index > 0 else { throw Failure.input }
        return index
    }

    private func step(_ index: Int) throws {
        let base = memory[index % memory.count]
        let picture = try window(base, row: width * 4, frame)
        for trail in trails {
            let box = follow(trail, picture)
            trail.followed = box != nil
            if let box { trail.spot.box = box }
        }
        let spots = merge(try look(index, base, picture))
        let left = pair(spots, picture)
        for trail in trails where finished(trail) {
            release(trail, picture)
            trail.over = true
            trail.sign = "lost"
            trail.lost = max(trail.lost, 1)
        }
        for place in left {
            let trail = Trail(id: issue(), spot: spots[place])
            seed(trail, picture)
            trails.append(trail)
        }
        separate()
        // 거두는 자취도 원이 화면에 걸려 있으면 놓친 사람으로 한 번 더 알린다. 말없이 사라지면 가림도
        // 보류도 남지 않는다.
        let seen = trails.filter { !$0.over || !gone($0) }.map(sighting)
        try emit(try encoder.encode(Sight(i: index, seen: seen)) + Data("\n".utf8))
        trails.removeAll { $0.over }
    }

    private func sighting(_ trail: Trail) -> Sighting {
        let doubt = trail.crowd == 2
        return Sighting(
            id: trail.id, x: tidy(Double(trail.spot.center.x) / Double(width)),
            y: tidy(Double(trail.spot.center.y) / Double(height)),
            r: tidy(Double(trail.reach) / Double(width)),
            p: tidy(trail.spot.confidence), k: trail.sign,
            f: trail.sign == "face" && trail.spot.front && !doubt, u: doubt)
    }

    private func issue() -> Int {
        defer { next += 1 }
        return next
    }

    private func tidy(_ value: Double) -> Double { (value * 100000).rounded() / 100000 }

    // MARK: 찾기

    private func look(_ index: Int, _ base: UnsafeMutableRawPointer,
                      _ picture: CVPixelBuffer) throws -> [Spot] {
        let wide = index % job.interval == 0
        recent = recent.filter { index - $0.value <= 2 * job.interval }
        let likely = Set(recent.keys).union([job.turn])
        var found: [Spot] = []
        asked = 0
        for turn in wide ? [0, 90, 180, 270] : likely.sorted() {
            found += try detect(picture, frame, turn, people: wide && likely.contains(turn))
        }
        if wide && job.tiles {
            for area in tiles() {
                let part = try window(base, row: width * 4, area)
                for turn in likely.sorted() { found += try detect(part, area, turn, people: true) }
            }
        }
        for spot in found where spot.kind == "face" { recent[spot.turn] = index }
        return found
    }

    /// 작은 얼굴을 위해 화면을 서로 겹치는 네 조각으로도 본다.
    private func tiles() -> [CGRect] {
        let w = (Double(width) * 0.6).rounded(.down), h = (Double(height) * 0.6).rounded(.down)
        guard w >= 64, h >= 64 else { return [] }
        return [(0.0, 0.0), (Double(width) - w, 0.0), (0.0, Double(height) - h),
                (Double(width) - w, Double(height) - h)]
            .map { CGRect(x: $0.0, y: $0.1, width: w, height: h) }
    }

    private func detect(_ picture: CVPixelBuffer, _ area: CGRect, _ turn: Int,
                        people: Bool) throws -> [Spot] {
        let faces = VNDetectFaceRectanglesRequest()
        let bodies = VNDetectHumanRectanglesRequest()
        bodies.upperBodyOnly = true
        asked += 1
        let call = asked
        let handler = VNImageRequestHandler(
            cvPixelBuffer: picture, orientation: imageOrientation(turn), options: [:])
        try handler.perform(people ? [faces, bodies] : [faces])
        // 결과가 없는 것과 찾지 못한 것은 다르다. 실패를 빈 화면으로 넘기지 않는다.
        guard let seen = faces.results else { throw Failure.vision }
        var found = seen.map { face in
            let box = restore(face.boundingBox, area, turn)
            return Spot(box: box, whole: box, kind: "face", confidence: Double(face.confidence),
                        front: abs(face.yaw?.doubleValue ?? 1) < 0.6 && face.confidence >= 0.6,
                        turn: turn, calls: [call], cut: crossed(box, area))
        }
        guard people else { return found }
        guard let upper = bodies.results else { throw Failure.vision }
        for body in upper where body.confidence >= 0.4 {
            // 뒷모습처럼 얼굴이 없는 사람은 상반신의 윗부분을 머리로 본다.
            let box = body.boundingBox
            let head = CGRect(x: box.midX - box.width * 0.3, y: box.maxY - box.height * 0.5,
                              width: box.width * 0.6, height: box.height * 0.5)
            let whole = restore(box, area, turn)
            found.append(Spot(box: restore(head, area, turn), whole: whole, kind: "head",
                              confidence: Double(body.confidence), front: false, turn: turn,
                              calls: [call], cut: crossed(whole, area)))
        }
        return found
    }

    /// 화면의 끝이 아니라 조각의 안쪽 경계에 걸렸는지 본다.
    private func crossed(_ box: CGRect, _ area: CGRect) -> Bool {
        let x = area.width * 0.02, y = area.height * 0.02
        return (area.minX > frame.minX && box.minX < area.minX + x)
            || (area.maxX < frame.maxX && box.maxX > area.maxX - x)
            || (area.minY > frame.minY && box.minY < area.minY + y)
            || (area.maxY < frame.maxY && box.maxY > area.maxY - y)
    }

    /// Vision의 바른 화면 비율(왼쪽 아래가 0)을 저장 픽셀로 되돌린다.
    private func restore(_ box: CGRect, _ area: CGRect, _ turn: Int) -> CGRect {
        let left = box.minX, right = box.maxX, top = 1 - box.maxY, bottom = 1 - box.minY
        let unit: CGRect
        switch turn {
        case 90:
            unit = CGRect(x: top, y: 1 - right, width: bottom - top, height: right - left)
        case 180:
            unit = CGRect(x: 1 - right, y: 1 - bottom, width: right - left, height: bottom - top)
        case 270:
            unit = CGRect(x: 1 - bottom, y: left, width: bottom - top, height: right - left)
        default:
            unit = CGRect(x: left, y: top, width: right - left, height: bottom - top)
        }
        return CGRect(x: area.minX + unit.minX * area.width, y: area.minY + unit.minY * area.height,
                      width: unit.width * area.width, height: unit.height * area.height)
    }

    // MARK: 같은 후보 가리기

    /// 자리와 크기가 거의 같아 한 사람을 두 번 찾은 것으로 볼 수 있는지.
    private static func twins(_ one: Spot, _ two: Spot) -> Bool {
        let small = min(one.radius, two.radius), large = max(one.radius, two.radius)
        return one.kind == two.kind && large < 1.6 * small && one.gap(to: two) < 0.45 * small
    }

    /// 조각에 잘린 후보가 같은 방향에서 온전히 찾은 후보의 일부인지.
    private static func piece(_ spot: Spot, of other: Spot) -> Bool {
        guard spot.cut, !other.cut, spot.kind == other.kind, spot.turn == other.turn else {
            return false
        }
        let shared = spot.whole.intersection(other.whole), size = spot.whole.width * spot.whole.height
        return !shared.isNull && size > 0 && shared.width * shared.height >= 0.85 * size
    }

    /// 상반신에서 짐작한 머리가 이 얼굴의 것인지.
    private static func wears(_ face: Spot, _ head: Spot) -> Bool {
        face.gap(to: head) < 0.4 * head.radius && face.radius > 0.35 * head.radius
            && face.radius < 1.3 * head.radius
    }

    /// 같은 사람일 수 있는 두 후보의 거리를 큰 쪽 반지름으로 나눈 값. 그럴 수 없으면 nil이다.
    private static func kinship(_ one: Spot, _ two: Spot) -> CGFloat? {
        let small = min(one.radius, two.radius), large = max(one.radius, two.radius)
        let mixed = one.kind != two.kind, gap = one.gap(to: two)
        guard small > 0, large < (mixed ? 3 : 2) * small,
              gap < (mixed ? 0.5 : 0.8) * large else { return nil }
        return gap / large
    }

    /// 서로 다른 호출이 같은 사람을 한 번씩 찾은 것만 하나로 합친다.
    ///
    /// 한 호출이 따로 낸 둘은 다른 사람이다. 그런 둘이 섞였거나 서로 맞지 않는 쌍이 있으면 합치지 않고
    /// 전부 남겨 표시한다. 가까운 다른 사람을 지우면 가림이 사라진다.
    private func united(_ spots: [Spot]) -> [Spot] {
        func rank(_ spot: Spot) -> Double { (spot.cut ? 0 : 2) + spot.confidence }
        let ranked = spots.sorted { rank($0) > rank($1) }
        func alike(_ a: Int, _ b: Int) -> Bool {
            let one = ranked[a], two = ranked[b]
            return Self.twins(one, two) || Self.piece(one, of: two) || Self.piece(two, of: one)
        }
        var left = Array(ranked.indices), kept: [Spot] = []
        while let first = left.first {
            left.removeFirst()
            var group = [first], at = 0
            while at < group.count {
                let near = left.filter { alike(group[at], $0) }
                left.removeAll { near.contains($0) }
                group += near
                at += 1
            }
            let calls = group.reduce(into: Set<Int>()) { $0.formUnion(ranked[$1].calls) }
            let count = group.reduce(0) { $0 + ranked[$1].calls.count }
            // 잘린 조각 하나가 서로 다른 두 얼굴에 모두 들어가도 둘을 한 사람으로 보지 않는다.
            let pairwise = group.indices.allSatisfy { index in
                group.dropFirst(index + 1).allSatisfy { alike(group[index], $0) }
            }
            if calls.count == count && pairwise {
                var whole = ranked[first]
                for other in group { whole.box = whole.box.union(ranked[other].box) }
                whole.calls = calls
                kept.append(whole)
            } else {
                kept += group.map { member -> Spot in
                    var spot = ranked[member]
                    spot.doubt = true
                    return spot
                }
            }
        }
        return kept
    }

    /// 한 프레임의 후보를 사람마다 하나로 정리한다. 애매하면 합치지 않고 모두 남겨 표시한다.
    private func merge(_ spots: [Spot]) -> [Spot] {
        let faces = united(spots.filter { $0.kind == "face" })
        let heads = united(spots.filter { $0.kind == "head" })
        // 얼굴 하나와 머리 하나가 서로에게만 맞을 때 그 머리를 거둔다. 나머지 머리는 따로 지킨다.
        let fits = heads.map { head in faces.indices.filter { Self.wears(faces[$0], head) } }
        let bare = heads.indices.filter { h in
            guard !heads[h].doubt, let face = fits[h].first, fits[h].count == 1 else { return true }
            return fits.filter { $0.contains(face) }.count > 1
        }
        var kept = faces + bare.map { heads[$0] }
        for one in kept.indices {
            for two in kept.indices where two > one && Self.kinship(kept[one], kept[two]) != nil {
                kept[one].doubt = true
                kept[two].doubt = true
            }
        }
        return kept
    }

    // MARK: 잇기

    /// 추적만으로 같은 사람이라고 볼 수 있는 가장 긴 프레임 수.
    private var patience: Int { max(2 * job.interval, 10) }

    /// 가까운 것부터 짝을 짓고, 짝이 없는 후보의 자리를 돌려준다.
    private func pair(_ spots: [Spot], _ picture: CVPixelBuffer) -> [Int] {
        var options: [(gap: CGFloat, trail: Int, spot: Int)] = []
        for (t, trail) in trails.enumerated() {
            for (s, spot) in spots.enumerated() {
                if let gap = Self.kinship(trail.spot, spot) { options.append((gap, t, s)) }
            }
        }
        options.sort { $0.gap < $1.gap }
        var free = Set(spots.indices), taken = Set<Int>()
        for option in options where free.contains(option.spot) && !taken.contains(option.trail) {
            free.remove(option.spot)
            taken.insert(option.trail)
            let trail = trails[option.trail], spot = spots[option.spot]
            // 비슷한 거리에 다른 짝이 있으면 누구의 자취인지 정하지 않는다.
            let rival = options.contains {
                ($0.trail == option.trail) != ($0.spot == option.spot)
                    && $0.gap < option.gap + Self.rivalry
            }
            let shared = trail.spot.box.intersection(spot.box)
            let area = shared.isNull ? 0 : shared.width * shared.height
            let whole = trail.spot.box.width * trail.spot.box.height
                + spot.box.width * spot.box.height - area
            // 놓쳤다가 다시 찾았거나 자리가 튀었으면 닮은 자리라도 번호를 잇지 않는다.
            if trail.lost > 0 || trail.missed > patience || option.gap > 0.5 { trail.broken = true }
            trail.doubt = rival || spot.doubt
            trail.spot = spot
            trail.sign = spot.kind
            trail.missed = 0
            trail.lost = 0
            if trail.guide == nil || area < whole / 2 { seed(trail, picture) }
        }
        for (t, trail) in trails.enumerated() where !taken.contains(t) {
            trail.missed += 1
            trail.doubt = options.contains { $0.trail == t }
            if trail.followed && trail.missed <= patience {
                trail.sign = "follow"
            } else {
                trail.sign = "lost"
                trail.lost += 1
            }
        }
        return free.sorted()
    }

    /// 두 사람이 스치거나 가를 수 없게 되는 때와 거기서 벗어나는 때에 새 번호를 준다.
    private func separate() {
        let now = trails.map { trail -> Int in
            if trail.doubt { return 2 }
            return trails.contains {
                $0 !== trail && $0.spot.gap(to: trail.spot)
                    < 0.6 * ($0.spot.radius + trail.spot.radius)
            } ? 1 : 0
        }
        for (trail, state) in zip(trails, now) where !trail.over {
            var changed = trail.broken
            if state < trail.crowd {
                // 경계에서 번호가 잘게 갈리지 않도록 잠시 더 엄격한 쪽에 둔다.
                trail.calm += 1
                if trail.calm > job.interval {
                    trail.crowd = state
                    trail.calm = 0
                    changed = true
                }
            } else {
                trail.calm = 0
                if state > trail.crowd {
                    trail.crowd = state
                    changed = true
                }
            }
            if changed { trail.id = issue() }
            trail.broken = false
        }
    }

    /// 화면 끝에서 놓쳤다는 이유만으로는 거두지 않는다. 원이 걸려 있는 동안은 놓친 사람으로 계속 덮는다.
    private func finished(_ trail: Trail) -> Bool {
        if trail.missed > job.bridge || gone(trail) { return true }
        // 같은 자리를 방금 찾은 자취가 덮고 있으면 겹친 자취 하나를 거둔다.
        return trail.missed > job.interval + 2 && trails.contains {
            $0 !== trail && !$0.over && $0.missed == 0 && Self.twins($0.spot, trail.spot)
        }
    }

    /// 놓쳤을 때 그릴 가장 큰 원까지 화면에서 벗어났는지. 조금이라도 걸려 있으면 나간 것이 아니다.
    private func gone(_ trail: Trail) -> Bool {
        let center = trail.spot.center
        let x = min(max(center.x, frame.minX), frame.maxX)
        let y = min(max(center.y, frame.minY), frame.maxY)
        return hypot(center.x - x, center.y - y) >= trail.reach * 1.5
    }

    private func follow(_ trail: Trail, _ picture: CVPixelBuffer) -> CGRect? {
        guard let guide = trail.guide else { return nil }
        guard (try? sequence.perform([guide], on: picture)) != nil else {
            trail.guide = nil
            return nil
        }
        guard let seen = guide.results?.first as? VNDetectedObjectObservation,
              seen.confidence > 0.35, seen.boundingBox.width > 0,
              seen.boundingBox.height > 0 else {
            release(trail, picture)
            return nil
        }
        guide.inputObservation = seen
        let box = seen.boundingBox, w = CGFloat(width), h = CGFloat(height)
        return CGRect(x: box.minX * w, y: (1 - box.maxY) * h, width: box.width * w,
                      height: box.height * h)
    }

    private func seed(_ trail: Trail, _ picture: CVPixelBuffer) {
        release(trail, picture)
        guard trails.filter({ $0.guide != nil }).count < Self.guides else { return }
        let w = CGFloat(width), h = CGFloat(height), box = trail.spot.box
        let unit = CGRect(x: box.minX / w, y: 1 - box.maxY / h, width: box.width / w,
                          height: box.height / h)
            .intersection(CGRect(x: 0, y: 0, width: 1, height: 1))
        guard !unit.isNull, unit.width > 0.002, unit.height > 0.002 else { return }
        let guide = VNTrackObjectRequest(
            detectedObjectObservation: VNDetectedObjectObservation(boundingBox: unit))
        guide.trackingLevel = .fast
        guard (try? sequence.perform([guide], on: picture)) != nil else { return }
        if let seen = guide.results?.first as? VNDetectedObjectObservation {
            guide.inputObservation = seen
        }
        trail.guide = guide
    }

    private func release(_ trail: Trail, _ picture: CVPixelBuffer) {
        guard let guide = trail.guide else { return }
        guide.isLastFrame = true
        _ = try? sequence.perform([guide], on: picture)
        trail.guide = nil
    }
}
