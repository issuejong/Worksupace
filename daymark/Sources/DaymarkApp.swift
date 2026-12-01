import SwiftUI

@main
struct DaymarkApp: App {
    @State private var store = ReminderStore(demo: ProcessInfo.processInfo.arguments.contains("--preview"))

    var body: some Scene {
        #if os(macOS)
        MenuBarExtra("하루칸", systemImage: "checkmark.rectangle") {
            dashboard
        }
        .menuBarExtraStyle(.window)
        #else
        WindowGroup {
            dashboard
        }
        #endif
    }

    private var dashboard: some View {
        DaymarkView(store: store)
            .task { await store.watchChanges() }
    }
}
