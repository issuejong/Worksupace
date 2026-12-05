import SwiftUI

@main
struct DaymarkApp: App {
    @State private var store = ReminderStore(demo: ProcessInfo.processInfo.arguments.contains("--preview"))

    var body: some Scene {
        #if os(macOS)
        WindowGroup(TodoIdentity.name) {
            DaymarkView(store: store)
                .frame(minWidth: 440, minHeight: 420)
        }
        .defaultSize(width: 890, height: 680)

        MenuBarExtra(TodoIdentity.name, systemImage: "checkmark.rectangle") {
            DaymarkView(store: store, compact: true)
                .frame(width: 396, height: 594)
        }
        .menuBarExtraStyle(.window)

        Settings {
            DeskSettings(store: store)
        }
        #else
        WindowGroup {
            DaymarkView(store: store)
        }
        #endif
    }
}
