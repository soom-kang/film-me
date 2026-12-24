import Foundation

let arguments = CommandLine.arguments
let action = arguments.count > 1 ? arguments[1] : ""

do {
    switch action {
    case "version" where arguments.count == 2:
        print(toolVersion)
    case "detect" where arguments.count == 3:
        let frames = try Detector(path: arguments[2]).run()
        report(["frames": frames, "reads": frames])
    case "outline" where arguments.count == 3:
        let frames = try Outliner(path: arguments[2]).run()
        report(["frames": frames, "reads": frames])
    case "compose" where arguments.count == 3:
        let done = try Composer(path: arguments[2]).run()
        report(["frames": done.frames, "reads": done.reads])
    case "matte" where arguments.count == 3:
        let frames = try Silhouette(path: arguments[2]).run()
        report(["frames": frames, "reads": frames])
    case "follow" where arguments.count == 3:
        let frames = try Follower(path: arguments[2]).run()
        report(["frames": frames, "reads": frames])
    default:
        throw Failure.usage
    }
} catch let failure as Failure {
    report(["fault": failure.rawValue])
    exit(2)
} catch {
    report(["fault": Failure.vision.rawValue])
    exit(3)
}
