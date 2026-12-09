import SwiftUI

#if os(macOS)
import AppKit

final class DaymarkMacDelegate: NSObject, NSApplicationDelegate {
    func applicationDidFinishLaunching(_ notification: Notification) {
        guard let url = Bundle.main.url(forResource: "AppIcon", withExtension: "icns"),
              let icon = NSImage(contentsOf: url) else { return }
        NSApplication.shared.applicationIconImage = icon
    }
}
#endif

@main
struct DaymarkApp: App {
    #if os(macOS)
    @NSApplicationDelegateAdaptor(DaymarkMacDelegate.self) private var macDelegate
    #endif
    @State private var store = ReminderStore(demo: ProcessInfo.processInfo.arguments.contains("--preview"))
    @AppStorage("plannerAppearance") private var appearance = PlannerAppearance.dark

    var body: some Scene {
        #if os(macOS)
        WindowGroup(TodoIdentity.name) {
            DaymarkView(store: store)
                .preferredColorScheme(appearance.scheme)
                .frame(minWidth: 440, minHeight: 420)
        }
        .defaultSize(width: 1050, height: 680)

        MenuBarExtra(TodoIdentity.name, systemImage: "checkmark.rectangle") {
            DaymarkView(store: store, compact: true)
                .preferredColorScheme(appearance.scheme)
                .frame(width: 396, height: 594)
        }
        .menuBarExtraStyle(.window)

        Settings {
            DeskSettings(store: store)
                .preferredColorScheme(appearance.scheme)
        }
        #else
        WindowGroup {
            DaymarkView(store: store)
                .preferredColorScheme(appearance.scheme)
        }
        #endif
    }
}

enum PlannerAppearance: String, CaseIterable, Identifiable {
    case light, dark, system

    var id: Self { self }

    var scheme: ColorScheme? {
        switch self {
        case .dark: .dark
        case .light: .light
        case .system: nil
        }
    }

    var title: String {
        switch self {
        case .dark: "다크 모드"
        case .light: "라이트 모드"
        case .system: "기기 설정"
        }
    }
}
