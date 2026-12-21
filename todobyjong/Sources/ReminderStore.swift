import CoreGraphics
@preconcurrency import EventKit
import Foundation
import Observation

struct ReminderAccount: Identifiable, Hashable {
    let id: String
    let title: String
    let local: Bool
}

@MainActor
@Observable
final class ReminderStore {
    static let defaultCategory = "할 일"

    let memo = PinnedMemoStore()

    private let eventStore = EKEventStore()
    private var fetchToken: Any?
    private var fetchGeneration = 0
    private let demo: Bool
    @ObservationIgnored private var changeObservation: Task<Void, Never>?
    @ObservationIgnored private var cloudClient: CloudTodoClient?
    @ObservationIgnored private var cloudRead: Task<Void, Never>?
    private(set) var access = EKAuthorizationStatus.notDetermined
    private(set) var accounts: [ReminderAccount] = []
    private(set) var activeAccount: ReminderAccount?
    private(set) var categories: [DaymarkCategory] = []
    private(set) var tasks: [DaymarkTask] = []
    private(set) var routines: [DaymarkRoutine] = []
    private var routineDays: [String: [String: RoutineStatus]] = [:]
    private(set) var plannerAvailable = false
    private(set) var taskLayoutAvailable = false
    private(set) var isLoading = false
    private(set) var isImporting = false
    private(set) var cloudSite: String?
    private(set) var cloudAccount: String?
    private(set) var isConnecting = false
    private(set) var isSaving = false
    private(set) var remindersImported = false
    var errorMessage: String?

    var ready: Bool { cloudSite == nil ? access == .fullAccess && activeAccount != nil : cloudAccount != nil }
    var socialClient: CloudTodoClient? { cloudAccount == nil ? nil : cloudClient }

    init(demo: Bool = false) {
        self.demo = demo
        if demo {
            access = .fullAccess
            activeAccount = ReminderAccount(id: "demo", title: "미리보기", local: true)
            categories = [
                DaymarkCategory(id: "study", title: "공부", color: .pine),
                DaymarkCategory(id: "personal", title: "개인", color: .clay)
            ]
            tasks = [
                Self.sample("노트 정리하고 요약 보내기", category: "study"),
                Self.sample("다음 주 과제 자료 찾기", category: "study", repeats: .weekly),
                Self.sample("도서관 책 반납", category: "study", complete: true),
                Self.sample("산책 20분", category: "personal"),
                Self.sample("주간 일정 확인", category: "personal", complete: true)
            ]
            var study = RoutineDraft(categoryID: "study", start: .now)
            study.title = "영어 단어 복습"
            study.frequency = .daily
            study.time = "19:00"
            routines = [DaymarkRoutine(id: "study-routine", draft: study)]
            plannerAvailable = true
        } else {
            cloudSite = UserDefaults.standard.string(forKey: "todoCloudSite")
            changeObservation = Task { [weak self] in
                for await _ in NotificationCenter.default.notifications(named: .EKEventStoreChanged) {
                    guard let self else { return }
                    self.reload()
                }
            }
        }
    }

    deinit {
        changeObservation?.cancel()
        cloudRead?.cancel()
    }

    private static func sample(
        _ title: String, category: String, complete: Bool = false, repeats: DaymarkRepeat = .never
    ) -> DaymarkTask {
        DaymarkTask(
            id: UUID().uuidString, categoryID: category, title: title, notes: "", date: DaymarkDate.day(.now),
            isComplete: complete, repeats: repeats, hasOtherRepeat: false, created: .now
        )
    }

    func requestAccess() async {
        do {
            _ = try await eventStore.requestFullAccessToReminders()
        } catch {
            errorMessage = error.localizedDescription
        }
        reload()
    }

    private func sources() -> [EKSource] {
        let reminderSources = eventStore.calendars(for: .reminder).compactMap(\.source)
        let available = eventStore.sources.filter {
            $0.sourceType == .local || $0.sourceType == .mobileMe ||
            ($0.sourceType == .calDAV && $0.title.localizedCaseInsensitiveContains("icloud"))
        }
        var seen = Set<String>()
        return (reminderSources + available).filter { seen.insert($0.sourceIdentifier).inserted }
    }

    func selectAccount(_ account: ReminderAccount) {
        UserDefaults.standard.set(account.id, forKey: "reminderAccount")
        reload()
    }

    func reload() {
        guard !demo else { return }
        if cloudSite != nil {
            reloadCloud()
            return
        }
        fetchGeneration += 1
        let generation = fetchGeneration
        if let fetchToken { eventStore.cancelFetchRequest(fetchToken) }
        fetchToken = nil

        let currentAccess = EKEventStore.authorizationStatus(for: .reminder)
        if currentAccess != access { eventStore.reset() }
        access = currentAccess
        guard access == .fullAccess else {
            activeAccount = nil
            accounts = []
            categories = []
            tasks = []
            isLoading = false
            return
        }

        accounts = sources().map {
            ReminderAccount(id: $0.sourceIdentifier, title: $0.title, local: $0.sourceType == .local)
        }
        let saved = UserDefaults.standard.string(forKey: "reminderAccount")
        let account = accounts.first { $0.id == saved }
        if activeAccount?.id != account?.id { tasks = [] }
        activeAccount = account
        let calendars = account.map { managedCalendars(in: $0.id) } ?? []
        categories = calendars.compactMap(Self.category).sorted {
            if ($0.title == Self.defaultCategory) != ($1.title == Self.defaultCategory) {
                return $0.title == Self.defaultCategory
            }
            return $0.title.localizedStandardCompare($1.title) == .orderedAscending
        }
        guard !calendars.isEmpty else {
            tasks = []
            isLoading = false
            return
        }
        let predicate = eventStore.predicateForReminders(in: calendars)
        isLoading = true
        fetchToken = eventStore.fetchReminders(matching: predicate) { [weak self] reminders in
            let snapshots = reminders?.compactMap(Self.snapshot)
            Task { @MainActor [weak self] in
                guard let self, generation == fetchGeneration else { return }
                if let snapshots {
                    tasks = snapshots.sorted { $0.created < $1.created }
                } else {
                    errorMessage = "할 일을 다시 불러오지 못했어요. 잠시 후 새로고침해 주세요."
                }
                isLoading = false
                fetchToken = nil
            }
        }
    }

    func connectCloud(address: String, identifier: String, password: String) async throws {
        guard !isConnecting, !isSaving, !isImporting else { throw CloudTodoClient.CloudError.requestFailed }
        isConnecting = true
        defer { isConnecting = false }
        let client = try await CloudTodoClient.open(address)
        try await client.login(identifier: identifier.trimmingCharacters(in: .whitespacesAndNewlines), password: password)
        try await client.bootstrap()
        let snapshot = try await client.snapshot()
        cloudRead?.cancel()
        cloudRead = nil
        fetchGeneration += 1
        if let fetchToken { eventStore.cancelFetchRequest(fetchToken) }
        fetchToken = nil
        activeAccount = nil
        isLoading = false
        cloudSite = client.site.absoluteString
        UserDefaults.standard.set(cloudSite, forKey: "todoCloudSite")
        cloudClient = client
        cloudAccount = client.accountLabel
        memo.connect(client)
        apply(snapshot)
    }

    func disconnectCloud() async {
        guard !isSaving, !isImporting, !isConnecting, let site = cloudSite else { return }
        isConnecting = true
        defer { isConnecting = false }
        cloudRead?.cancel()
        cloudRead = nil
        if let client = cloudClient {
            await memo.flush()
            await client.logout()
        } else if let client = try? await CloudTodoClient.open(site) {
            await client.logout()
        }
        memo.disconnect()
        cloudClient = nil
        cloudAccount = nil
        cloudSite = nil
        remindersImported = false
        clearPlanner()
        UserDefaults.standard.removeObject(forKey: "todoCloudSite")
        categories = []
        tasks = []
        reload()
    }

    private func reloadCloud() {
        guard let site = cloudSite, cloudRead == nil, !isConnecting, !isSaving, !isImporting else { return }
        isLoading = true
        cloudRead = Task { [weak self] in
            guard let self else { return }
            defer {
                if !Task.isCancelled {
                    cloudRead = nil
                    isLoading = false
                }
            }
            do {
                let client: CloudTodoClient
                if let cloudClient { client = cloudClient }
                else { client = try await CloudTodoClient.open(site) }
                guard !Task.isCancelled, cloudSite == site else { return }
                cloudClient = client
                if client.accountLabel == nil { return }
                let snapshot = try await client.snapshot()
                guard !Task.isCancelled, cloudSite == site else { return }
                cloudAccount = client.accountLabel
                memo.connect(client)
                apply(snapshot)
                await memo.refresh()
            } catch {
                if !Task.isCancelled, cloudSite == site { reportCloud(error, silently: true) }
            }
        }
    }

    private func apply(_ snapshot: CloudSnapshot) {
        categories = snapshot.categories.compactMap(\.category)
        tasks = snapshot.tasks.compactMap(\.task)
        remindersImported = snapshot.reminders_imported
        plannerAvailable = snapshot.routines != nil
        taskLayoutAvailable = (snapshot.task_layout_version ?? 0) >= 1
        routines = snapshot.routines?.compactMap(\.routine) ?? []
        routineDays = (snapshot.routine_days ?? []).reduce(into: [:]) { days, entry in
            days[entry.scheduled_on, default: [:]][entry.routine_id] = entry.status
        }
    }

    private func clearPlanner() {
        plannerAvailable = false
        taskLayoutAvailable = false
        routines = []
        routineDays = [:]
    }

    private func reportCloud(_ error: Error, silently: Bool = false) {
        if case CloudTodoClient.CloudError.expired = error {
            memo.disconnect()
            cloudAccount = nil
            categories = []
            tasks = []
            clearPlanner()
        }
        if !silently { errorMessage = error.localizedDescription }
    }

    private func changeCloud<Payload: Encodable>(_ kind: String, _ payload: Payload, planner: Bool = false) async -> Bool {
        await updateCloud { try await $0.change(kind, payload, planner: planner) }
    }

    private func updateCloud(_ write: (CloudTodoClient) async throws -> Void) async -> Bool {
        guard let cloudClient, !isSaving, !isConnecting, !isImporting else { return false }
        isSaving = true
        cloudRead?.cancel()
        cloudRead = nil
        isLoading = false
        defer { isSaving = false }
        do {
            try await write(cloudClient)
        } catch {
            reportCloud(error)
            return false
        }
        do { apply(try await cloudClient.snapshot()) }
        catch { reportCloud(error) }
        return true
    }

    func reorderTask(_ task: DaymarkTask, relativeTo anchor: DaymarkTask, before: Bool) async {
        guard taskLayoutAvailable, let day = task.date, day == anchor.date, task.categoryID == anchor.categoryID else { return }
        _ = await updateCloud { try await $0.changeTaskLayout("reorder_task", [
            "id": task.id, "anchor_id": anchor.id, "source_day": CloudDate.key(day),
            "placement": before ? "before" : "after"
        ]) }
    }

    func moveTaskCategory(_ task: DaymarkTask, to category: DaymarkCategory, anchor: DaymarkTask? = nil, before: Bool = false) async {
        guard !isSaving, let day = task.date, task.categoryID != category.id else { return }
        if cloudSite != nil {
            _ = await updateCloud { try await $0.moveTaskCategory(task, on: day, to: category, anchor: anchor, before: before) }
            return
        }
        do {
            let account = try requireAccount()
            guard let calendar = managedCalendars(in: account.id).first(where: { $0.calendarIdentifier == category.id }) else {
                throw StoreError.missingCategory
            }
            let reminder = try editableReminder(task.id, accountID: account.id)
            guard reminder.calendar.calendarIdentifier == task.categoryID else { reload(); return }
            reminder.calendar = calendar
            try eventStore.save(reminder, commit: true)
            reload()
        } catch { errorMessage = error.localizedDescription }
    }

    func listAction(_ kind: String, tasks: [DaymarkTask], source: Date, target: Date? = nil,
                    category: DaymarkCategory? = nil) async -> Bool {
        guard !tasks.isEmpty else { return false }
        let payload = TaskListPayload(source_day: CloudDate.key(source), target_day: target.map(CloudDate.key),
                                      category_id: category?.id, ids: tasks.map(\.id))
        return await updateCloud { try await $0.listAction(kind, payload: payload) }
    }

    func moveAllTasks(from source: Date, to target: Date, includeCompleted: Bool) async -> Bool {
        guard taskLayoutAvailable, source != target else { return false }
        return await updateCloud { try await $0.changeTaskLayout("move_day", [
            "source_day": CloudDate.key(source), "target_day": CloudDate.key(target),
            "include_completed": includeCompleted ? "true" : "false"
        ]) }
    }

    func routineOccurrences(on date: Date, includingSuggestions: Bool = false) -> [RoutineOccurrence] {
        let states = routineDays[CloudDate.key(date)] ?? [:]
        return routines.compactMap { routine in
            let status = states[routine.id]
            guard status != nil || ((includingSuggestions || !routine.draft.manualAdd) && routine.occurs(on: date)) else { return nil }
            return RoutineOccurrence(routine: routine, date: date, status: status)
        }.sorted { ($0.routine.draft.time ?? "24:00") < ($1.routine.draft.time ?? "24:00") }
    }

    func saveRoutine(_ draft: RoutineDraft, editing routine: DaymarkRoutine?) async -> Bool {
        guard plannerAvailable, draft.isValid else { return false }
        let payload = CloudRoutine(id: routine?.id ?? UUID().uuidString, draft: draft)
        return await updateCloud {
            try await $0.saveRoutine(routine == nil ? "add_routine" : "edit_routine", payload: payload,
                                     usesManualMode: draft.manualAdd || routine?.draft.manualAdd == true)
        }
    }

    func deleteRoutine(_ routine: DaymarkRoutine) async -> Bool {
        await changeCloud("delete_routine", ["id": routine.id], planner: true)
    }

    func setRoutineStatus(_ status: RoutineStatus?, occurrence: RoutineOccurrence) async {
        var payload = ["id": occurrence.id, "scheduled_on": CloudDate.key(occurrence.date)]
        payload["status"] = status?.rawValue
        _ = await changeCloud("set_routine_day", payload, planner: true)
    }

    func moveCategory(_ category: DaymarkCategory, by offset: Int) async {
        guard plannerAvailable, let index = categories.firstIndex(of: category),
              categories.indices.contains(index + offset) else { return }
        await moveCategory(category, relativeTo: categories[index + offset], before: offset < 0)
    }

    func moveCategory(_ category: DaymarkCategory, relativeTo anchor: DaymarkCategory, before: Bool) async {
        guard plannerAvailable, category.id != anchor.id, categories.contains(where: { $0.id == category.id }) else { return }
        var ids = categories.map(\.id)
        ids.removeAll { $0 == category.id }
        guard let index = ids.firstIndex(of: anchor.id) else { return }
        ids.insert(category.id, at: index + (before ? 0 : 1))
        _ = await changeCloud("reorder_categories", ["ids": ids], planner: true)
    }

    #if os(macOS)
    func copyRemindersToCloud() async -> CloudImportResult? {
        guard let cloudClient, !isSaving, !isConnecting, !isImporting, !remindersImported else { return nil }
        guard EKEventStore.authorizationStatus(for: .reminder) == .fullAccess,
              let accountID = UserDefaults.standard.string(forKey: "reminderAccount") else {
            errorMessage = "먼저 기존 미리 알림 저장 계정을 선택해 주세요."
            return nil
        }
        let calendars = managedCalendars(in: accountID)
        guard !calendars.isEmpty else {
            errorMessage = "복사할 기존 카테고리를 찾지 못했어요."
            return nil
        }
        isImporting = true
        cloudRead?.cancel()
        cloudRead = nil
        isLoading = false
        defer { isImporting = false }
        do {
            let legacyCategories = calendars.compactMap(Self.category)
            let categoryNames = Dictionary(uniqueKeysWithValues: legacyCategories.map { ($0.id, $0.title) })
            let predicate = eventStore.predicateForReminders(in: calendars)
            let legacyTasks: [DaymarkTask] = try await withCheckedThrowingContinuation { continuation in
                _ = eventStore.fetchReminders(matching: predicate) { reminders in
                    guard let reminders else { continuation.resume(throwing: StoreError.couldNotRead); return }
                    continuation.resume(returning: reminders.compactMap(Self.snapshot))
                }
            }
            let tasks = legacyTasks.compactMap { task -> CloudTask? in
                guard let category = categoryNames[task.categoryID] else { return nil }
                return CloudTask(category: category, title: task.title, notes: task.notes, due_date: task.date.map(CloudDate.key),
                                 is_complete: task.isComplete, repeat_rule: task.repeats.rawValue,
                                 created_at: task.created.formatted(.iso8601))
            }
            let payload = CloudImport(categories: legacyCategories.map { CloudCategory(title: $0.title, color: $0.color.rawValue) }, tasks: tasks)
            let result = try await cloudClient.importTasks(payload, source: "reminders")
            remindersImported = true
            do { apply(try await cloudClient.snapshot()) }
            catch { reportCloud(error) }
            return result
        } catch {
            reportCloud(error)
            return nil
        }
    }
    #endif

    @discardableResult
    func addCategory(_ text: String, color: CategoryColor) async -> Bool {
        if cloudSite != nil {
            let category = CloudCategory(id: UUID().uuidString, title: text, color: color.rawValue)
            return await changeCloud("add_category", category)
        }
        do {
            let account = try requireAccount()
            _ = try calendar(named: text, color: color, accountID: account.id)
            reload()
            return true
        } catch {
            errorMessage = error.localizedDescription
            return false
        }
    }

    func deleteCategory(_ category: DaymarkCategory, movingTo destination: DaymarkCategory) async -> Bool {
        if cloudSite != nil {
            return await updateCloud { try await $0.deleteCategory(category.id, movingTo: destination.id) }
        }
        guard !isSaving, category.id != destination.id else { return false }
        isSaving = true
        defer { isSaving = false }
        do {
            let account = try requireAccount()
            let calendars = managedCalendars(in: account.id)
            guard let source = calendars.first(where: { $0.calendarIdentifier == category.id }),
                  let target = calendars.first(where: { $0.calendarIdentifier == destination.id }) else {
                throw StoreError.missingCategory
            }
            let predicate = eventStore.predicateForReminders(in: [source])
            let reminders: [EKReminder] = try await withCheckedThrowingContinuation { continuation in
                _ = eventStore.fetchReminders(matching: predicate) { reminders in
                    guard let reminders else { continuation.resume(throwing: StoreError.couldNotRead); return }
                    continuation.resume(returning: reminders)
                }
            }
            for reminder in reminders {
                reminder.calendar = target
                try eventStore.save(reminder, commit: false)
            }
            try eventStore.removeCalendar(source, commit: false)
            try eventStore.commit()
            reload()
            return true
        } catch {
            eventStore.reset()
            reload()
            errorMessage = error.localizedDescription
            return false
        }
    }

    @discardableResult
    func editCategory(_ category: DaymarkCategory, name text: String, color: CategoryColor) async -> Bool {
        if cloudSite != nil {
            return await changeCloud("edit_category", CloudCategory(id: category.id, title: text, color: color.rawValue))
        }
        do {
            let account = try requireAccount()
            let name = try validatedCategoryName(text)
            let calendars = managedCalendars(in: account.id)
            guard let calendar = calendars.first(where: { $0.calendarIdentifier == category.id }) else {
                throw StoreError.missingCategory
            }
            if name != category.title {
                guard !calendars.contains(where: {
                    $0.calendarIdentifier != category.id && Self.hasCategoryName(name, in: $0)
                }) else { throw StoreError.duplicateCategory }
                calendar.title = TodoIdentity.listName(for: name)
            }
            calendar.cgColor = Self.calendarColor(color)
            do {
                try eventStore.saveCalendar(calendar, commit: true)
            } catch {
                calendar.reset()
                throw error
            }
            reload()
            return true
        } catch {
            errorMessage = error.localizedDescription
            return false
        }
    }

    @discardableResult
    func save(_ draft: TaskDraft, editing task: DaymarkTask? = nil) async -> Bool {
        if cloudSite != nil {
            let payload = CloudTask(id: task?.id ?? UUID().uuidString, category_id: draft.categoryID,
                                    title: draft.title, notes: draft.notes, due_date: draft.date.map(CloudDate.key),
                                    repeat_rule: draft.repeats.rawValue)
            return await changeCloud(task == nil ? "add_task" : "edit_task", payload)
        }
        do {
            let account = try requireAccount()
            let title = draft.title.trimmingCharacters(in: .whitespacesAndNewlines)
            guard !title.isEmpty else { throw StoreError.emptyTitle }
            guard let calendar = managedCalendars(in: account.id).first(where: { $0.calendarIdentifier == draft.categoryID }) else {
                throw StoreError.missingCategory
            }
            let reminder = try task.map { try editableReminder($0.id, accountID: account.id) } ?? EKReminder(eventStore: eventStore)
            reminder.calendar = calendar
            reminder.title = title
            reminder.notes = draft.notes.isEmpty ? nil : draft.notes
            if task == nil || task?.date != draft.date {
                let components = draft.date.map { DaymarkDate.calendar.dateComponents([.calendar, .year, .month, .day], from: $0) }
                reminder.startDateComponents = components
                reminder.dueDateComponents = components
            }
            if task == nil || task?.repeats != draft.repeats {
                reminder.recurrenceRules = draft.date == nil ? nil : draft.repeats.rule.map { [$0] }
            } else if draft.date == nil {
                reminder.recurrenceRules = nil
            }
            try eventStore.save(reminder, commit: true)
            reload()
            return true
        } catch {
            errorMessage = error.localizedDescription
            return false
        }
    }

    func setComplete(_ complete: Bool, task: DaymarkTask) async {
        if cloudSite != nil {
            _ = await changeCloud("complete_task", CloudTask(id: task.id, is_complete: complete))
            return
        }
        do {
            let account = try requireAccount()
            let reminder = try editableReminder(task.id, accountID: account.id)
            guard reminder.isCompleted != complete else { reload(); return }
            reminder.isCompleted = complete
            try eventStore.save(reminder, commit: true)
            replaceTask(with: Self.snapshot(reminder))
            reload()
        } catch {
            errorMessage = error.localizedDescription
        }
    }

    @discardableResult
    func move(_ task: DaymarkTask, to date: Date) async -> Bool {
        if cloudSite != nil {
            return await changeCloud("move_task", CloudTask(id: task.id, due_date: CloudDate.key(date)))
        }
        do {
            let account = try requireAccount()
            let reminder = try editableReminder(task.id, accountID: account.id)
            let calendar = DaymarkDate.calendar
            let day = calendar.dateComponents([.calendar, .year, .month, .day], from: date)
            if let previous = reminder.dueDateComponents,
               let scheduled = Self.day(from: previous),
               let shift = calendar.dateComponents([.day], from: scheduled, to: date).day {
                if let start = reminder.startDateComponents {
                    reminder.startDateComponents = Self.shiftDateComponents(start, by: shift, calendar: calendar) ?? day
                } else {
                    reminder.startDateComponents = day
                }
                reminder.dueDateComponents = Self.shiftDateComponents(previous, by: shift, calendar: calendar) ?? day
            } else {
                reminder.startDateComponents = day
                reminder.dueDateComponents = day
            }
            try eventStore.save(reminder, commit: true)
            replaceTask(with: Self.snapshot(reminder))
            reload()
            return true
        } catch {
            errorMessage = error.localizedDescription
            return false
        }
    }

    private static func shiftDateComponents(_ components: DateComponents, by days: Int, calendar: Calendar) -> DateComponents? {
        var dayCalendar = calendar
        if let timeZone = components.timeZone { dayCalendar.timeZone = timeZone }
        guard let date = dayCalendar.date(from: components),
              let moved = dayCalendar.date(byAdding: .day, value: days, to: date) else { return nil }
        let day = dayCalendar.dateComponents([.year, .month, .day], from: moved)
        var movedComponents = components
        movedComponents.year = day.year
        movedComponents.month = day.month
        movedComponents.day = day.day
        return movedComponents
    }

    func delete(_ task: DaymarkTask) async -> Bool {
        if cloudSite != nil {
            guard await changeCloud("delete_task", CloudTask(id: task.id)) else { return false }
            tasks.removeAll { $0.id == task.id }
            return true
        }
        do {
            let account = try requireAccount()
            let reminder = try editableReminder(task.id, accountID: account.id)
            try eventStore.remove(reminder, commit: true)
            tasks.removeAll { $0.id == task.id }
            reload()
            return true
        } catch {
            errorMessage = error.localizedDescription
            return false
        }
    }

    func importTasks(_ incoming: [ImportTask]) async throws -> (added: Int, skipped: Int) {
        guard !isImporting else { throw StoreError.importInProgress }
        isImporting = true
        defer { isImporting = false }
        if cloudSite != nil {
            guard let cloudClient, !isSaving, !isConnecting else { throw StoreError.importInProgress }
            cloudRead?.cancel()
            cloudRead = nil
            isLoading = false
            let tasks = incoming.map { task in
                CloudTask(category: task.category, title: task.title, notes: task.notes,
                          due_date: task.date.map(CloudDate.key), is_complete: task.isComplete)
            }
            let result = try await cloudClient.importTasks(CloudImport(tasks: tasks), source: "file")
            do { apply(try await cloudClient.snapshot()) }
            catch { reportCloud(error) }
            return (result.added, result.skipped)
        }
        let account = try requireAccount()
        var calendarsByName: [String: EKCalendar] = [:]
        let calendars = managedCalendars(in: account.id)
        for calendar in calendars {
            if let name = TodoIdentity.categoryName(from: calendar.title)?.lowercased(), calendarsByName[name] == nil {
                calendarsByName[name] = calendar
            }
        }
        var existing = try await fetchImportSignatures(calendars)
        guard activeAccount?.id == account.id else { throw StoreError.missingAccount }
        var added = 0
        var skipped = 0
        do {
            for task in incoming {
                let key = task.category.lowercased()
                let signature = Self.importSignature(task)
                if let count = existing[signature], count > 0 {
                    existing[signature] = count - 1
                    skipped += 1
                    continue
                }
                let category = try calendarsByName[key] ?? calendar(
                    named: task.category, color: CategoryColor.allCases[calendarsByName.count % CategoryColor.allCases.count],
                    accountID: account.id, commit: false
                )
                calendarsByName[key] = category
                let reminder = EKReminder(eventStore: eventStore)
                reminder.calendar = category
                reminder.title = task.title
                reminder.notes = task.notes.isEmpty ? nil : task.notes
                let components = task.date.map { DaymarkDate.calendar.dateComponents([.calendar, .year, .month, .day], from: $0) }
                reminder.startDateComponents = components
                reminder.dueDateComponents = components
                if task.isComplete { reminder.completionDate = task.date ?? .now }
                try eventStore.save(reminder, commit: false)
                added += 1
            }
            if added > 0 { try eventStore.commit() }
        } catch {
            eventStore.reset()
            reload()
            throw error
        }
        reload()
        return (added, skipped)
    }

    private func fetchImportSignatures(_ calendars: [EKCalendar]) async throws -> [String: Int] {
        guard !calendars.isEmpty else { return [:] }
        let predicate = eventStore.predicateForReminders(in: calendars)
        return try await withCheckedThrowingContinuation { continuation in
            _ = eventStore.fetchReminders(matching: predicate) { reminders in
                guard let reminders else {
                    continuation.resume(throwing: StoreError.couldNotRead)
                    return
                }
                let signatures = reminders.compactMap { reminder -> String? in
                    guard let task = Self.snapshot(reminder), let calendar = reminder.calendar,
                          let name = TodoIdentity.categoryName(from: calendar.title) else { return nil }
                    return Self.importSignature(ImportTask(
                        title: task.title, category: name, notes: task.notes,
                        date: task.date, isComplete: task.isComplete
                    ))
                }
                continuation.resume(returning: signatures.reduce(into: [:]) { $0[$1, default: 0] += 1 })
            }
        }
    }

    private nonisolated static func importSignature(_ task: ImportTask) -> String {
        let day = task.date.map { DaymarkDate.label($0, format: "yyyy-MM-dd") } ?? ""
        return [task.category.lowercased(), day, task.title, task.notes]
            .map { "\($0.utf8.count):\($0)" }
            .joined()
    }

    private func replaceTask(with task: DaymarkTask?) {
        guard let task, let index = tasks.firstIndex(where: { $0.id == task.id }) else { return }
        tasks[index] = task
    }

    private func requireAccount() throws -> ReminderAccount {
        guard !demo, access == .fullAccess, let activeAccount else { throw StoreError.missingAccount }
        return activeAccount
    }

    private func editableReminder(_ id: String, accountID: String) throws -> EKReminder {
        guard let reminder = eventStore.calendarItem(withIdentifier: id) as? EKReminder,
              let list = reminder.calendar,
              list.source?.sourceIdentifier == accountID,
              TodoIdentity.categoryName(from: list.title) != nil, list.allowsContentModifications else {
            reload()
            throw StoreError.missingTask
        }
        return reminder
    }

    private func managedCalendars(in accountID: String) -> [EKCalendar] {
        eventStore.calendars(for: .reminder).filter {
            $0.source?.sourceIdentifier == accountID && $0.allowsContentModifications &&
                TodoIdentity.categoryName(from: $0.title) != nil
        }
    }

    private func calendar(
        named text: String, color: CategoryColor, accountID: String, commit: Bool = true
    ) throws -> EKCalendar {
        let name = try validatedCategoryName(text)
        if let existing = managedCalendars(in: accountID).first(where: { Self.hasCategoryName(name, in: $0) }) {
            return existing
        }
        guard let source = eventStore.source(withIdentifier: accountID) else { throw StoreError.missingAccount }
        let calendar = EKCalendar(for: .reminder, eventStore: eventStore)
        calendar.title = TodoIdentity.listName(for: name)
        calendar.source = source
        calendar.cgColor = Self.calendarColor(color)
        try eventStore.saveCalendar(calendar, commit: commit)
        return calendar
    }

    private func validatedCategoryName(_ text: String) throws -> String {
        let name = text.trimmingCharacters(in: .whitespacesAndNewlines)
        guard !name.isEmpty && name.count <= 80 else { throw StoreError.invalidCategory }
        return name
    }

    private static func hasCategoryName(_ name: String, in calendar: EKCalendar) -> Bool {
        TodoIdentity.categoryName(from: calendar.title)?.localizedCaseInsensitiveCompare(name) == .orderedSame
    }

    private static func calendarColor(_ color: CategoryColor) -> CGColor {
        let value = color.rgb
        return CGColor(red: value.0, green: value.1, blue: value.2, alpha: 1)
    }

    private nonisolated static func category(_ calendar: EKCalendar) -> DaymarkCategory? {
        guard let name = TodoIdentity.categoryName(from: calendar.title) else { return nil }
        let rgbSpace = CGColorSpace(name: CGColorSpace.sRGB)!
        let components = calendar.cgColor?.converted(to: rgbSpace, intent: .defaultIntent, options: nil)?.components
        let color = components.flatMap { values in
            values.count >= 3 ? CategoryColor.nearest(red: values[0], green: values[1], blue: values[2]) : nil
        } ?? .pine
        return DaymarkCategory(id: calendar.calendarIdentifier, title: name, color: color)
    }

    private nonisolated static func snapshot(_ reminder: EKReminder) -> DaymarkTask? {
        guard let calendar = reminder.calendar, let title = reminder.title else { return nil }
        let date = reminder.dueDateComponents.flatMap(Self.day(from:))
        let rules = reminder.recurrenceRules ?? []
        let repeats = rules.count == 1 ? DaymarkRepeat(rule: rules[0]) : .never
        return DaymarkTask(
            id: reminder.calendarItemIdentifier, categoryID: calendar.calendarIdentifier, title: title,
            notes: reminder.notes ?? "", date: date, isComplete: reminder.isCompleted, repeats: repeats,
            hasOtherRepeat: !rules.isEmpty && repeats == .never, created: reminder.creationDate ?? .distantPast
        )
    }

    private nonisolated static func day(from components: DateComponents) -> Date? {
        guard let year = components.year, let month = components.month, let day = components.day else { return nil }
        return DaymarkDate.calendar.date(from: DateComponents(year: year, month: month, day: day))
    }
}

private extension DaymarkRepeat {
    var rule: EKRecurrenceRule? {
        let frequency: EKRecurrenceFrequency
        switch self {
        case .never: return nil
        case .daily: frequency = .daily
        case .weekly: frequency = .weekly
        case .monthly: frequency = .monthly
        case .yearly: frequency = .yearly
        }
        return EKRecurrenceRule(recurrenceWith: frequency, interval: 1, end: nil)
    }

    init(rule: EKRecurrenceRule) {
        guard rule.interval == 1, rule.recurrenceEnd == nil,
              rule.daysOfTheWeek == nil, rule.daysOfTheMonth == nil, rule.monthsOfTheYear == nil,
              rule.weeksOfTheYear == nil, rule.daysOfTheYear == nil, rule.setPositions == nil else {
            self = .never
            return
        }
        switch rule.frequency {
        case .daily: self = .daily
        case .weekly: self = .weekly
        case .monthly: self = .monthly
        case .yearly: self = .yearly
        @unknown default: self = .never
        }
    }
}

private enum StoreError: LocalizedError {
    case missingAccount, missingCategory, missingTask, emptyTitle, invalidCategory, duplicateCategory, couldNotRead, importInProgress

    var errorDescription: String? {
        switch self {
        case .missingAccount: "먼저 할 일을 저장할 계정을 선택해 주세요."
        case .missingCategory: "선택한 카테고리가 사라졌어요. 다시 선택해 주세요."
        case .missingTask: "기기에서 할 일의 위치가 바뀌었어요. 목록에서 다시 열어 주세요."
        case .emptyTitle: "할 일 이름을 입력해 주세요."
        case .invalidCategory: "카테고리 이름을 1~80자로 입력해 주세요."
        case .duplicateCategory: "같은 이름의 카테고리가 이미 있어요."
        case .couldNotRead: "기존 할 일을 확인하지 못했어요. 잠시 후 다시 시도해 주세요."
        case .importInProgress: "다른 창에서 기존 할 일을 가져오고 있어요. 끝난 뒤 다시 시도해 주세요."
        }
    }
}


@MainActor
@Observable
final class PinnedMemoStore {
    private(set) var text = ""
    private(set) var status = ""
    private(set) var retryLabel: String?
    private var revision: Int?
    private var draft: String?
    private var conflict = false
    @ObservationIgnored private var client: CloudTodoClient?
    @ObservationIgnored private var pending: Task<Void, Never>?
    private var saving = false
    private var loading = false
    var ready: Bool { revision != nil }

    func connect(_ client: CloudTodoClient) {
        guard self.client !== client else { return }
        disconnect()
        self.client = client
        status = "불러오는 중…"
        Task { await refresh() }
    }

    func disconnect() {
        pending?.cancel()
        pending = nil
        client = nil
        revision = nil
        draft = nil
        conflict = false
        loading = false
        saving = false
        text = ""
        status = ""
        retryLabel = nil
    }

    func refresh() async {
        guard let client, !loading, !saving, draft == nil else { return }
        loading = true
        defer { if self.client === client { loading = false } }
        do {
            let memo = try await client.pinnedMemo()
            guard self.client === client, !saving, draft == nil, memo.revision >= (revision ?? 0) else { return }
            if revision != memo.revision { text = memo.body }
            revision = memo.revision
            if retryLabel == "다시 불러오기" || status == "불러오는 중…" {
                status = ""
                retryLabel = nil
            }
        } catch {
            guard self.client === client, revision == nil else { return }
            status = "메모를 불러오지 못했어요."
            retryLabel = "다시 불러오기"
        }
    }

    func edit(_ text: String) {
        guard ready, text.count <= 10000 else { return }
        self.text = text
        draft = text
        if !conflict {
            retryLabel = nil
            if !saving { status = "저장 중…" }
            schedule()
        }
    }

    private func schedule() {
        pending?.cancel()
        pending = Task { [weak self] in
            do { try await Task.sleep(for: .milliseconds(700)) } catch { return }
            self?.pending = nil
            await self?.flush()
        }
    }

    func flush() async {
        guard let client, let body = draft, let revision, !saving, !conflict else { return }
        pending?.cancel()
        pending = nil
        saving = true
        status = "저장 중…"
        var saveAgain = false
        defer {
            if self.client === client {
                saving = false
                if saveAgain { schedule() }
            }
        }
        do {
            let memo = try await client.pinnedMemo(body: body, revision: revision)
            guard self.client === client else { return }
            self.revision = memo.revision
            if memo.saved == false && memo.body != body {
                conflict = true
                status = "다른 기기에서 메모를 수정했어요."
                retryLabel = "내 메모 저장"
            } else if draft == body {
                draft = nil
                status = "저장됨"
                retryLabel = nil
            } else {
                saveAgain = true
            }
        } catch {
            guard self.client === client else { return }
            status = "메모를 저장하지 못했어요."
            retryLabel = "다시 저장"
        }
    }

    func retry() async {
        if !ready { await refresh() }
        else {
            conflict = false
            retryLabel = nil
            await flush()
        }
    }
}
