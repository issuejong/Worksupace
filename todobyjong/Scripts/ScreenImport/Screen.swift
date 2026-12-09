import AppKit
import CoreML
import ImageIO
import Vision

struct TextLine: Encodable {
    let text: String
    let x: Double
    let y: Double
    let confidence: Float
}

enum ScreenError: LocalizedError {
    case noWindow, permission, notFrontmost, badImage, arguments

    var errorDescription: String? {
        switch self {
        case .noWindow: "열려 있는 가져오기 대상 창을 찾지 못했습니다."
        case .permission: "화면 기록 및 손쉬운 사용 권한을 확인하세요."
        case .notFrontmost: "가져오기 대상 앱이 앞에 있는 동안에만 조작합니다."
        case .badImage: "화면 이미지가 열리지 않습니다."
        case .arguments: "지원하지 않는 명령입니다."
        }
    }
}

let bundle = ProcessInfo.processInfo.environment["TODO_IMPORT_BUNDLE_ID"] ?? ""

func window() throws -> (id: Int, bounds: CGRect) {
    guard !bundle.isEmpty, CGPreflightScreenCaptureAccess(),
          let app = NSRunningApplication.runningApplications(withBundleIdentifier: bundle).first else {
        throw ScreenError.noWindow
    }
    let options: CGWindowListOption = [.optionOnScreenOnly, .excludeDesktopElements]
    for item in CGWindowListCopyWindowInfo(options, kCGNullWindowID) as? [[String: Any]] ?? [] {
        guard item[kCGWindowOwnerPID as String] as? Int32 == app.processIdentifier,
              item[kCGWindowLayer as String] as? Int == 0,
              let id = item[kCGWindowNumber as String] as? Int,
              let raw = item[kCGWindowBounds as String] as? [String: Double],
              let x = raw["X"], let y = raw["Y"], let w = raw["Width"], let h = raw["Height"],
              w > 700, h > 650 else { continue }
        return (id, CGRect(x: x, y: y, width: w, height: h))
    }
    throw ScreenError.noWindow
}

func perform(_ command: String, values: [Double]) throws {
    guard CGPreflightPostEventAccess() else { throw ScreenError.permission }
    guard NSWorkspace.shared.frontmostApplication?.bundleIdentifier == bundle else { throw ScreenError.notFrontmost }
    guard values.count == (command == "scroll" ? 3 : 2),
          (0...1).contains(values[0]), (0...1).contains(values[1]) else { throw ScreenError.arguments }
    let bounds = try window().bounds
    let point = CGPoint(x: bounds.minX + bounds.width * values[0], y: bounds.minY + bounds.height * values[1])
    let source = CGEventSource(stateID: .hidSystemState)

    if command == "scroll" {
        guard (-750...750).contains(values[2]) else { throw ScreenError.arguments }
        let scroll = CGEvent(scrollWheelEvent2Source: source, units: .pixel, wheelCount: 1, wheel1: Int32(values[2]), wheel2: 0, wheel3: 0)
        scroll?.location = point
        scroll?.post(tap: .cghidEventTap)
    } else {
        CGEvent(mouseEventSource: source, mouseType: .leftMouseDown, mouseCursorPosition: point, mouseButton: .left)?.post(tap: .cghidEventTap)
        CGEvent(mouseEventSource: source, mouseType: .leftMouseUp, mouseCursorPosition: point, mouseButton: .left)?.post(tap: .cghidEventTap)
    }
}

func recognize(_ path: String) throws -> [TextLine] {
    let url = URL(fileURLWithPath: path)
    guard let source = CGImageSourceCreateWithURL(url as CFURL, nil),
          let image = CGImageSourceCreateImageAtIndex(source, 0, nil) else { throw ScreenError.badImage }
    let request = VNRecognizeTextRequest()
    request.recognitionLanguages = ["ko-KR", "en-US"]
    request.usesLanguageCorrection = false
    if let devices = try? request.supportedComputeStageDevices,
       let cpu = devices[.main]?.first(where: {
           if case .cpu = $0 { return true }
           return false
       }) {
        request.setComputeDevice(cpu, for: .main)
    }
    try VNImageRequestHandler(cgImage: image).perform([request])
    return (request.results ?? []).compactMap { row in
        guard let candidate = row.topCandidates(1).first else { return nil }
        return TextLine(text: candidate.string, x: row.boundingBox.minX, y: 1 - row.boundingBox.midY, confidence: candidate.confidence)
    }
}

do {
    let args = Array(CommandLine.arguments.dropFirst())
    switch args.first {
    case "window":
        let current = try window()
        print(current.id, Int(current.bounds.width), Int(current.bounds.height))
    case "click", "scroll":
        try perform(args[0], values: args.dropFirst().compactMap(Double.init))
    case "recognize" where args.count == 2:
        let data = try JSONEncoder().encode(recognize(args[1]))
        FileHandle.standardOutput.write(data)
    case "recognize-stream":
        while let path = readLine() {
            let data = try JSONEncoder().encode(recognize(path))
            FileHandle.standardOutput.write(data + Data([10]))
        }
    default:
        throw ScreenError.arguments
    }
} catch {
    FileHandle.standardError.write(Data((error.localizedDescription + "\n").utf8))
    exit(1)
}
