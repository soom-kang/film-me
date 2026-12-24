// swift-tools-version: 5.9
import PackageDescription

let package = Package(
    name: "FilmVision",
    platforms: [.macOS(.v13)],
    targets: [
        .executableTarget(name: "FilmVision", path: "Sources/FilmVision")
    ]
)
