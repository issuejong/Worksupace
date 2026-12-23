import SwiftUI
import UniformTypeIdentifiers

struct TaskEditor: View {
    let store: ReminderStore
    let task: DaymarkTask?
    @Environment(\.dismiss) private var dismiss
    @Environment(\.colorScheme) private var scheme
    @State private var draft: TaskDraft
    @State private var date: Date
    @State private var hasDate: Bool
    @State private var confirmingDeletion = false

    init(store: ReminderStore, task: DaymarkTask?, date: Date, category: DaymarkCategory) {
        self.store = store
        self.task = task
        let initial = task?.draft ?? TaskDraft(date: date, categoryID: category.id)
        _draft = State(initialValue: initial)
        _date = State(initialValue: initial.date ?? date)
        _hasDate = State(initialValue: initial.date != nil)
    }

    private var palette: DeskPalette { DeskPalette(scheme: scheme) }

    var body: some View {
        EditorPanel(title: task == nil ? "할 일 추가" : "할 일 편집") {
            ScrollView {
                VStack(alignment: .leading, spacing: 18) {
                    TextField("할 일 제목", text: $draft.title, axis: .vertical)
                        .font(.title3.weight(.semibold))
                        .lineLimit(1...3)
                        .padding(.bottom, 10)
                        .overlay(alignment: .bottom) { Rectangle().fill(palette.rule).frame(height: 1) }
                    VStack(spacing: 0) {
                        editorRow("카테고리") {
                            Picker("카테고리", selection: $draft.categoryID) {
                                ForEach(store.categories) { category in
                                    Text(category.title).tag(category.id)
                                }
                            }
                            .labelsHidden()
                        }
                        editorRow("날짜") {
                            if hasDate {
                                DatePicker("날짜", selection: $date, displayedComponents: .date)
                                    .labelsHidden()
                                    .environment(\.locale, Locale(identifier: "ko_KR"))
                                Button { hasDate = false } label: {
                                    Image(systemName: "xmark.circle").frame(width: 36, height: 44)
                                }
                                .buttonStyle(.plain)
                                .accessibilityLabel("날짜 지우기")
                            } else {
                                Button("날짜 지정") { hasDate = true }
                                    .buttonStyle(.plain)
                            }
                        }
                        if hasDate {
                            editorRow("반복") {
                                Picker("반복", selection: $draft.repeats) {
                                    ForEach(DaymarkRepeat.allCases) {
                                        Text($0 == .never && task?.hasOtherRepeat == true ? "기존 반복 유지" : $0.title).tag($0)
                                    }
                                }
                                .labelsHidden()
                            }
                        }
                    }
                    .padding(.horizontal, 12)
                    .background(palette.field, in: RoundedRectangle(cornerRadius: 12))
                    VStack(alignment: .leading, spacing: 8) {
                        Text("메모").font(.subheadline.weight(.semibold))
                        TextField("메모 적기", text: $draft.notes, axis: .vertical)
                            .lineLimit(3...8)
                            .padding(12)
                            .background(palette.field, in: RoundedRectangle(cornerRadius: 12))
                    }
                    if task != nil {
                        Button("할 일 삭제", role: .destructive) { confirmingDeletion = true }
                            .disabled(store.isSaving)
                    }
                    if let error = store.errorMessage {
                        Text(error).font(.footnote).foregroundStyle(palette.soft)
                    }
                }
                .padding(18)
            }
        } actions: {
            Button("취소", role: .cancel) { dismiss() }
                .keyboardShortcut(.cancelAction)
                .disabled(store.isSaving)
            Button {
                draft.date = hasDate ? DaymarkDate.day(date) : nil
                Task { if await store.save(draft, editing: task) { dismiss() } }
            } label: {
                Text("저장")
                    .font(.body.weight(.semibold))
                    .foregroundStyle(palette.onTint)
                    .padding(.horizontal, 18)
                    .frame(minHeight: 44)
                    .background(palette.tint, in: RoundedRectangle(cornerRadius: 8))
            }
            .buttonStyle(.plain)
            .opacity(canSave ? 1 : 0.55)
            .disabled(!canSave)
            .keyboardShortcut(.defaultAction)
        }
        .foregroundStyle(palette.ink)
        .tint(palette.tint)
        .background(palette.paper)
        .interactiveDismissDisabled(store.isSaving)
        .alert("할 일을 삭제할까요?", isPresented: $confirmingDeletion, presenting: task) { task in
            Button("삭제", role: .destructive) {
                Task { if await store.delete(task) { dismiss() } }
            }
            Button("취소", role: .cancel) {}
        } message: { task in
            Text(task.title)
        }
    }

    private var canSave: Bool {
        !store.isSaving && !draft.title.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty
    }

    private func editorRow<Content: View>(_ label: String, @ViewBuilder content: () -> Content) -> some View {
        HStack(spacing: 8) {
            Text(label).font(.subheadline.weight(.medium))
            Spacer(minLength: 4)
            content()
        }
        .frame(minHeight: 48)
        .overlay(alignment: .bottom) { Rectangle().fill(palette.rule).frame(height: 1) }
    }
}

struct TaskDeleteConfirmation: View {
    let store: ReminderStore
    let task: DaymarkTask
    @Environment(\.dismiss) private var dismiss

    var body: some View {
        EditorPanel(title: "할 일을 삭제할까요?") {
            ScrollView {
                VStack(alignment: .leading, spacing: 12) {
                    Text(task.title)
                    if let error = store.errorMessage {
                        Text(error).font(.footnote).foregroundStyle(.secondary)
                    }
                }
                .frame(maxWidth: .infinity, alignment: .leading)
                .padding(18)
            }
        } actions: {
            Button("취소", role: .cancel) { dismiss() }
            Button("삭제", role: .destructive) {
                Task { if await store.delete(task) { dismiss() } }
            }
        }
        .disabled(store.isSaving)
        .interactiveDismissDisabled(store.isSaving)
        #if os(iOS)
        .presentationDetents([.medium])
        #endif
    }
}

struct TaskReschedule: View {
    let store: ReminderStore
    let task: DaymarkTask
    @State private var date: Date
    @Environment(\.dismiss) private var dismiss
    @State private var moving = false

    init(store: ReminderStore, task: DaymarkTask, date: Date) {
        self.store = store
        self.task = task
        _date = State(initialValue: date)
    }

    var body: some View {
        EditorPanel(title: "다른 날짜로 옮기기") {
            Form {
                Text(task.title)
                DatePicker("옮길 날짜", selection: $date, displayedComponents: .date)
                    .datePickerStyle(.graphical)
                    .environment(\.locale, Locale(identifier: "ko_KR"))
                if let error = store.errorMessage {
                    Text(error).foregroundStyle(.secondary)
                }
            }
            .formStyle(.grouped)
            .disabled(moving)
        } actions: {
            Button("취소", role: .cancel) { dismiss() }.disabled(moving)
            Button("옮기기") {
                moving = true
                Task {
                    let moved = await store.move(task, to: DaymarkDate.day(date))
                    moving = false
                    if moved { dismiss() }
                }
            }
            .buttonStyle(.borderedProminent)
            .disabled(moving || task.date == DaymarkDate.day(date))
        }
        .interactiveDismissDisabled(moving)
    }
}

struct CategoryEditor: View {
    let store: ReminderStore
    let category: DaymarkCategory?
    @Environment(\.dismiss) private var dismiss
    @Environment(\.colorScheme) private var scheme
    @State private var title: String
    @State private var color: CategoryColor
    @State private var destination: DaymarkCategory?

    private var fallbackCategory: DaymarkCategory? {
        store.categories.first { $0.id != category?.id }
    }

    init(store: ReminderStore, category: DaymarkCategory? = nil) {
        self.store = store
        self.category = category
        _title = State(initialValue: category?.title ?? "")
        _color = State(initialValue: category?.color ?? .pine)
    }

    var body: some View {
        EditorPanel(title: category == nil ? "새 카테고리" : "카테고리 편집") {
            Form {
                TextField("이름", text: $title)
                Section("색상 선택") {
                    HStack(spacing: 3) {
                        ForEach(CategoryColor.allCases) { choice in
                            Button { color = choice } label: {
                                Circle().fill(DeskPalette(scheme: scheme).category(choice))
                                    .frame(width: 28, height: 28)
                                    .padding(4)
                                    .overlay { Circle().strokeBorder(color == choice ? Color.primary : .clear, lineWidth: 2) }
                                    .frame(maxWidth: .infinity, minHeight: 44)
                                    .contentShape(Rectangle())
                            }
                            .buttonStyle(.plain)
                            .accessibilityLabel(choice.title)
                            .accessibilityAddTraits(color == choice ? .isSelected : [])
                        }
                    }
                }
            }
            .formStyle(.grouped)
        } actions: {
            if category != nil {
                Button("삭제", role: .destructive) { destination = fallbackCategory }
                    .disabled(store.isSaving || fallbackCategory == nil)
            }
            Button("취소", role: .cancel) { dismiss() }
                .keyboardShortcut(.cancelAction)
            Button(category == nil ? "추가" : "저장") { Task { await save() } }
                .disabled(store.isSaving || title.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty || title.count > 80)
                .buttonStyle(.borderedProminent)
                .keyboardShortcut(.defaultAction)
        }
        .confirmationDialog("카테고리를 삭제할까요?", isPresented: Binding(
            get: { destination != nil },
            set: { if !$0 { destination = nil } }
        ), titleVisibility: .visible, presenting: destination) { target in
            Button("삭제", role: .destructive) {
                guard let category else { return }
                Task {
                    if await store.deleteCategory(category, movingTo: target) { dismiss() }
                }
            }
            Button("취소", role: .cancel) {}
        } message: { target in
            Text("‘\(category?.title ?? "")’의 할 일과 고정 일정을 ‘\(target.title)’으로 옮겨요.")
        }
    }

    private func save() async {
        let saved: Bool
        if let category { saved = await store.editCategory(category, name: title, color: color) }
        else { saved = await store.addCategory(title, color: color) }
        if saved { dismiss() }
    }
}

private struct CategorySelection: Identifiable {
    let category: DaymarkCategory?
    var id: String { category?.id ?? "new" }
}

struct CategoryManager: View {
    let store: ReminderStore
    @Environment(\.dismiss) private var dismiss
    @Environment(\.colorScheme) private var scheme
    @State private var editing: CategorySelection?
    @State private var targetID: String?
    @State private var draggedID: String?

    var body: some View {
        EditorPanel(title: "카테고리 관리") {
            List(Array(store.categories.enumerated()), id: \.element.id) { index, category in
                HStack {
                    let title = categoryTitle(category)
                    if store.plannerAvailable, store.categories.count > 1 {
                        title.onDrag {
                            draggedID = category.id
                            return NSItemProvider(object: "category:\(category.id)" as NSString)
                        } preview: {
                            Label(category.title, systemImage: "circle.fill")
                                .padding(12)
                                .background(.regularMaterial, in: RoundedRectangle(cornerRadius: 10))
                        }
                    } else { title }

                    if store.plannerAvailable {
                        positionButton(category, icon: "arrow.up", label: "위로", offset: -1, enabled: index > 0)
                        positionButton(category, icon: "arrow.down", label: "아래로", offset: 1, enabled: index + 1 < store.categories.count)
                    }
                }
                .contentShape(Rectangle())
                .background(targetID == category.id && draggedID != category.id
                            ? DeskPalette(scheme: scheme).field : .clear, in: RoundedRectangle(cornerRadius: 7))
                .dropDestination(for: String.self) { items, point in
                    defer { draggedID = nil; targetID = nil }
                    guard store.plannerAvailable, !store.isSaving, items.count == 1,
                          let source = store.categories.first(where: { "category:\($0.id)" == items.first }),
                          source.id != category.id else { return false }
                    Task { await store.moveCategory(source, relativeTo: category, before: point.y < 22) }
                    return true
                } isTargeted: { targeted in
                    if targeted { targetID = category.id }
                    else if targetID == category.id { targetID = nil }
                }
            }
        } actions: {
            Button("닫기") { dismiss() }
                .keyboardShortcut(.cancelAction)
            Button("카테고리 추가") { editing = CategorySelection(category: nil) }
                .buttonStyle(.borderedProminent)
        }
        .sheet(item: $editing) { CategoryEditor(store: store, category: $0.category) }
    }

    private func categoryTitle(_ category: DaymarkCategory) -> some View {
        Button { editing = CategorySelection(category: category) } label: {
            HStack(spacing: 8) {
                Circle().fill(DeskPalette(scheme: scheme).category(category.color)).frame(width: 8, height: 8)
                    .accessibilityHidden(true)
                Text(category.title)
            }
            .frame(maxWidth: .infinity, minHeight: 44, alignment: .leading)
            .contentShape(Rectangle())
        }
        .buttonStyle(.plain)
        .accessibilityHint("카테고리를 편집합니다")
    }

    private func positionButton(_ category: DaymarkCategory, icon: String, label: String, offset: Int, enabled: Bool) -> some View {
        Button {
            Task { await store.moveCategory(category, by: offset) }
        } label: {
            Image(systemName: icon).frame(width: 44, height: 44).contentShape(Rectangle())
        }
        .buttonStyle(.plain)
        .disabled(!enabled || store.isSaving)
        .accessibilityLabel("\(category.title) \(label) 옮기기")
    }
}

struct RoutineManager: View {
    let store: ReminderStore
    let date: Date
    @Environment(\.dismiss) private var dismiss
    @State private var editing: RoutineSelection?
    @State private var removing: DaymarkRoutine?

    var body: some View {
        EditorPanel(title: "고정 일정") {
            List {
                if store.routines.isEmpty {
                    Text("반복할 일정과 요일을 추가해 보세요.").foregroundStyle(.secondary)
                }
                ForEach(store.routines) { routine in
                    HStack {
                        Button { editing = RoutineSelection(routine: routine) } label: {
                            VStack(alignment: .leading, spacing: 4) {
                                Text(routine.draft.title)
                                Text([routine.scheduleLabel, routine.draft.time].compactMap { $0 }.joined(separator: " · "))
                                    .font(.caption).foregroundStyle(.secondary)
                            }
                            .frame(maxWidth: .infinity, minHeight: 44, alignment: .leading)
                            .contentShape(Rectangle())
                        }
                        .buttonStyle(.plain)
                        .accessibilityHint("일정 설정을 엽니다")
                        Button(role: .destructive) { removing = routine } label: {
                            Image(systemName: "trash").frame(width: 44, height: 44).contentShape(Rectangle())
                        }
                        .buttonStyle(.plain)
                        .accessibilityLabel("\(routine.draft.title) 삭제")
                        .disabled(store.isSaving)
                    }
                }
            }
        } actions: {
            Button("닫기") { dismiss() }.keyboardShortcut(.cancelAction)
            Button("고정 일정 추가") { editing = RoutineSelection(routine: nil) }
                .buttonStyle(.borderedProminent)
                .disabled(store.categories.isEmpty)
        }
        .sheet(item: $editing) { sheet in
            if let category = store.categories.first {
                RoutineEditor(store: store, routine: sheet.routine, date: date, category: category)
            }
        }
        .alert("고정 일정을 삭제할까요?", isPresented: Binding(
            get: { removing != nil }, set: { if !$0 { removing = nil } }
        ), presenting: removing) { routine in
            Button("삭제", role: .destructive) { Task { _ = await store.deleteRoutine(routine) } }
            Button("취소", role: .cancel) {}
        } message: { _ in
            Text("반복 일정과 날짜별 완료 기록이 삭제돼요.")
        }
    }
}

private struct RoutineSelection: Identifiable {
    let id = UUID()
    let routine: DaymarkRoutine?
}

struct RoutineEditor: View {
    let store: ReminderStore
    let routine: DaymarkRoutine?
    @Environment(\.dismiss) private var dismiss
    @State private var draft: RoutineDraft
    @State private var hasEnd: Bool
    @State private var end: Date
    @State private var hasTime: Bool
    @State private var time: Date

    init(store: ReminderStore, routine: DaymarkRoutine?, date: Date, category: DaymarkCategory) {
        self.store = store
        self.routine = routine
        let initial = routine?.draft ?? RoutineDraft(categoryID: category.id, start: date)
        _draft = State(initialValue: initial)
        _hasEnd = State(initialValue: initial.end != nil)
        _end = State(initialValue: initial.end ?? initial.start)
        _hasTime = State(initialValue: initial.time != nil)
        let parts = initial.time?.split(separator: ":").compactMap { Int($0) } ?? []
        let timeValue = DaymarkDate.calendar.date(bySettingHour: parts.first ?? 9,
            minute: parts.dropFirst().first ?? 0, second: 0, of: initial.start)
        _time = State(initialValue: timeValue ?? initial.start)
    }

    private var result: RoutineDraft {
        var value = draft
        value.end = hasEnd ? DaymarkDate.day(end) : nil
        let parts = DaymarkDate.calendar.dateComponents([.hour, .minute], from: time)
        value.time = hasTime ? String(format: "%02d:%02d", parts.hour ?? 0, parts.minute ?? 0) : nil
        return value
    }

    var body: some View {
        EditorPanel(title: routine == nil ? "고정 일정 추가" : "고정 일정 편집") {
            Form {
                Section {
                    TextField("이름", text: $draft.title)
                    Picker("카테고리", selection: $draft.categoryID) {
                        ForEach(store.categories) { Text($0.title).tag($0.id) }
                    }
                    TextField("메모", text: $draft.notes, axis: .vertical).lineLimit(1...3)
                }
                Picker("목록에 추가", selection: $draft.manualAdd) {
                    Text("자동 추가").tag(false)
                    Text("직접 추가 (+)").tag(true)
                }
                Section("반복") {
                    Picker("주기", selection: $draft.frequency) {
                        ForEach(RoutineFrequency.allCases) { Text($0.title).tag($0) }
                    }
                    Stepper("\(draft.every)\(draft.frequency.intervalUnit)마다", value: $draft.every, in: 1...52)
                    if draft.frequency == .weekly { weekdayPicker }
                    if draft.frequency == .monthly {
                        Picker("매월 날짜", selection: $draft.monthDay) {
                            ForEach(1...31, id: \.self) { Text("\($0)일").tag($0) }
                        }
                    }
                }
                Section("기간과 시간") {
                    DatePicker("시작일", selection: $draft.start, displayedComponents: .date)
                    Toggle("종료일 설정", isOn: $hasEnd)
                    if hasEnd { DatePicker("종료일", selection: $end, in: draft.start..., displayedComponents: .date) }
                    Toggle("시간 설정", isOn: $hasTime)
                    if hasTime { DatePicker("시간", selection: $time, displayedComponents: .hourAndMinute) }
                }
            }
            .formStyle(.grouped)
            .environment(\.locale, Locale(identifier: "ko_KR"))
            .onChange(of: draft.start) { _, start in if end < start { end = start } }
        } actions: {
            Button("취소", role: .cancel) { dismiss() }.keyboardShortcut(.cancelAction)
            Button("저장") { Task { if await store.saveRoutine(result, editing: routine) { dismiss() } } }
                .buttonStyle(.borderedProminent)
                .keyboardShortcut(.defaultAction)
                .disabled(!result.isValid || store.isSaving)
        }
    }

    private var weekdayPicker: some View {
        HStack(spacing: 0) {
            ForEach(Array(["월", "화", "수", "목", "금", "토", "일"].enumerated()), id: \.offset) { index, label in
                let bit = 1 << index
                let selected = draft.weekdays & bit != 0
                Button { draft.weekdays ^= bit } label: {
                    Text(label).font(.subheadline.weight(selected ? .semibold : .regular))
                        .frame(maxWidth: .infinity, minHeight: 44)
                        .foregroundStyle(selected ? Color.accentColor : .primary)
                        .background(selected ? Color.accentColor.opacity(0.15) : .clear, in: RoundedRectangle(cornerRadius: 6))
                        .contentShape(Rectangle())
                }
                .buttonStyle(.plain)
                .accessibilityLabel("\(label)요일")
                .accessibilityAddTraits(selected ? .isSelected : [])
            }
        }
    }
}

struct DeskSettings: View {
    let store: ReminderStore
    @Environment(\.dismiss) private var dismiss
    @AppStorage("plannerAppearance") private var appearance = PlannerAppearance.dark
    @State private var categoryEditor: CategorySelection?
    @State private var showImport = false
    @State private var address = ""
    @State private var identifier = ""
    @State private var password = ""
    @State private var cloudError: String?
    #if os(macOS)
    @State private var confirmCopy = false
    @State private var copyMessage: String?
    #endif

    var body: some View {
        #if os(macOS)
        settingsForm
            .frame(width: 440, height: 470)
            .onAppear { store.reload() }
        #else
        EditorPanel(title: "설정") {
            settingsForm
        } actions: {
            Button("닫기") { dismiss() }
                .keyboardShortcut(.cancelAction)
        }
        #endif
    }

    private var settingsForm: some View {
        Form {
            Section("화면 테마") {
                Picker("화면 테마", selection: $appearance) {
                    ForEach(PlannerAppearance.allCases) { Text($0.title).tag($0) }
                }
                .labelsHidden()
                .pickerStyle(.segmented)
            }
            cloudSettings
            if store.cloudSite == nil {
                Section("미리 알림 저장 계정") {
                    if let active = store.activeAccount {
                        Text(active.local ? "\(active.title) · 이 기기에 저장" : active.title)
                    }
                    if !store.accounts.isEmpty {
                        Menu("저장 계정 선택") {
                            ForEach(store.accounts) { account in
                                Button(account.local ? "\(account.title) (이 기기)" : account.title) {
                                    store.selectAccount(account)
                                }
                            }
                        }
                    }
                    if store.access == .notDetermined {
                        Button("미리 알림 연결") { Task { await store.requestAccess() } }
                    } else if store.access == .fullAccess {
                        Button("새로고침") { store.reload() }
                    }
                }
            }
            if store.ready {
                Section("할 일 관리") {
                    Button("카테고리 만들기") { categoryEditor = CategorySelection(category: nil) }
                    if !store.categories.isEmpty {
                        Menu("카테고리 편집") {
                            ForEach(store.categories) { category in
                                Button(category.title) { categoryEditor = CategorySelection(category: category) }
                            }
                        }
                    }
                    Button("기존 할 일 가져오기") { showImport = true }
                }
            }
        }
        .formStyle(.grouped)
        .onAppear { if address.isEmpty { address = store.cloudSite ?? "" } }
        .sheet(item: $categoryEditor) { selection in
            CategoryEditor(store: store, category: selection.category)
        }
        .sheet(isPresented: $showImport) { ImportView(store: store) }
    }

    private var cloudSettings: some View {
        Section("웹 동기화") {
            if let cloudAccount = store.cloudAccount {
                Text(cloudAccount).textSelection(.enabled)
                if let site = store.cloudSite, let url = URL(string: site) { Link("todobyjong 웹 열기", destination: url) }
                Button("할 일 새로고침") { store.reload() }
                #if os(macOS)
                if store.remindersImported {
                    Text("기존 미리 알림을 복사했어요.").font(.footnote).foregroundStyle(.secondary)
                } else {
                    Button("기존 미리 알림을 웹으로 복사") { confirmCopy = true }
                        .disabled(store.isImporting || store.isSaving || store.isConnecting)
                        .confirmationDialog("기존 할 일을 웹 저장소에 복사할까요?", isPresented: $confirmCopy, titleVisibility: .visible) {
                            Button("복사") {
                                Task {
                                    if let result = await store.copyRemindersToCloud() {
                                        copyMessage = "\(result.added)개 복사 · 이미 있는 항목 \(result.skipped)개"
                                    }
                                }
                            }
                        } message: {
                            Text("선택했던 저장 계정의 todobyjong 목록을 복사해요. 원본은 미리 알림에 남아요. 복잡한 반복 규칙은 복사할 수 없어요.")
                        }
                }
                if let copyMessage { Text(copyMessage).font(.footnote).foregroundStyle(.secondary) }
                #endif
            } else {
                Text("윈도우 웹, 맥, 아이폰에서 같은 계정으로 로그인하세요.")
                    .font(.footnote).foregroundStyle(.secondary)
                TextField("todobyjong 웹 주소", text: $address)
                    .autocorrectionDisabled()
                TextField("아이디 또는 이메일", text: $identifier)
                    .autocorrectionDisabled()
                    .textContentType(.username)
                SecureField("비밀번호", text: $password)
                    .textContentType(.password)
                if let cloudError { Text(cloudError).foregroundStyle(.red) }
                Button(store.isConnecting ? "로그인 중…" : "로그인") {
                    Task {
                        cloudError = nil
                        do {
                            try await store.connectCloud(address: address, identifier: identifier, password: password)
                            password = ""
                        } catch { cloudError = error.localizedDescription }
                    }
                }
                .disabled(store.isConnecting || store.isSaving || store.isImporting || address.isEmpty || identifier.isEmpty || password.isEmpty)
                Link("회원가입", destination: URL(string: "https://todobyjong.vercel.app/?signup=1")!)
            }
            if store.cloudSite != nil {
                Button("웹 연결 해제") { Task { await store.disconnectCloud() } }
                    .disabled(store.isConnecting || store.isSaving || store.isImporting)
            }
        }
    }
}

struct SocialView: View {
    let client: CloudTodoClient
    @Environment(\.dismiss) private var dismiss
    @State private var snapshot: Snapshot?
    @State private var conversation: Person?
    @State private var messages: [Message] = []
    @State private var handle = ""
    @State private var displayName = ""
    @State private var friendHandle = ""
    @State private var post = ""
    @State private var reply = ""
    @State private var notice: String?
    @State private var busy = false

    private struct Person: Decodable, Identifiable {
        let owner_id: String
        let handle: String
        let display_name: String
        var id: String { owner_id }
        var label: String { "\(display_name) (@\(handle))" }
    }

    private struct Post: Decodable, Identifiable {
        let id: String
        let author_id: String
        let body: String
    }

    private struct Friendship: Decodable, Identifiable {
        let requester: String
        let recipient: String
        let accepted: Bool
        var id: String { "\(requester)/\(recipient)" }
        var filters: [String: String] { ["requester": "eq.\(requester)", "recipient": "eq.\(recipient)"] }

        func other(than account: String) -> String { requester == account ? recipient : requester }
    }

    private struct Message: Decodable, Identifiable {
        let id: String
        let sender: String
        let body: String
    }

    private struct Snapshot {
        let account: String
        let people: [String: Person]
        let friends: [Friendship]
        let posts: [Post]
    }

    var body: some View {
        EditorPanel(title: "친구와 공개 피드") {
            Form {
                if let notice { Text(notice).foregroundStyle(.secondary) }
                if let snapshot {
                    if let conversation {
                        conversationForm(conversation, account: snapshot.account)
                    } else {
                        if snapshot.people[snapshot.account] == nil {
                            profileForm(account: snapshot.account)
                        } else {
                            friendForm(snapshot)
                        }
                        feed(snapshot)
                    }
                } else if busy {
                    ProgressView("불러오는 중…")
                }
            }
            .formStyle(.grouped)
            .disabled(busy)
        } actions: {
            Button("새로고침") { perform { try await load() } }.disabled(busy)
            Button("닫기") { dismiss() }.keyboardShortcut(.cancelAction)
        }
        .task { await run { try await load() } }
    }

    private func profileForm(account: String) -> some View {
        Section("내 프로필") {
            Text("친구가 볼 이름과 아이디를 정하세요. 기존 할 일은 비공개예요.")
                .font(.footnote)
                .foregroundStyle(.secondary)
            TextField("아이디 (영문 소문자·숫자·밑줄)", text: $handle)
            TextField("표시 이름", text: $displayName)
            Button("프로필 만들기") {
                perform {
                    try await client.changeSocial("todo_profiles", body: [
                        "owner_id": account, "handle": handle, "display_name": cleaned(displayName)
                    ])
                    try await load()
                }
            }
            .disabled(!validHandle(handle) || !valid(displayName, limit: 40))
        }
    }

    private func friendForm(_ snapshot: Snapshot) -> some View {
        Section("친구") {
            TextField("친구 아이디", text: $friendHandle)
            Button("친구 요청 보내기") {
                perform {
                    let people: [Person] = try await client.socialRows("todo_profiles", filters: ["handle": "eq.\(friendHandle)", "limit": "1"])
                    guard let person = people.first, person.id != snapshot.account else {
                        notice = "다른 회원의 아이디를 확인해 주세요."
                        return
                    }
                    try await client.changeSocial("todo_friendships", body: ["requester": snapshot.account, "recipient": person.id])
                    friendHandle = ""
                    try await load()
                }
            }
            .disabled(!validHandle(friendHandle))
            ForEach(snapshot.friends) { item in
                if let person = snapshot.people[item.other(than: snapshot.account)] {
                    VStack(alignment: .leading, spacing: 6) {
                        Text(person.label)
                        HStack {
                            if item.accepted {
                                Button("메시지 보기") {
                                    perform {
                                        messages = try await readMessages(account: snapshot.account, other: person.id)
                                        conversation = person
                                        reply = ""
                                    }
                                }
                            } else if item.recipient == snapshot.account {
                                Button("수락") {
                                    perform {
                                        try await client.changeSocial("todo_friendships", method: "PATCH", filters: item.filters, body: ["accepted": true])
                                        try await load()
                                    }
                                }
                            } else {
                                Text("수락 대기 중").foregroundStyle(.secondary)
                            }
                            Button(item.accepted ? "친구 삭제" : item.recipient == snapshot.account ? "거절" : "요청 취소", role: .destructive) {
                                perform {
                                    try await client.deleteSocial("todo_friendships", filters: item.filters)
                                    try await load()
                                }
                            }
                        }
                        .buttonStyle(.borderless)
                    }
                }
            }
        }
    }

    private func feed(_ snapshot: Snapshot) -> some View {
        Section("공개 피드") {
            if snapshot.people[snapshot.account] != nil {
                TextField("회원에게 공개할 글", text: $post, axis: .vertical).lineLimit(2...4)
                Button("공개하기") {
                    perform {
                        try await client.changeSocial("todo_posts", body: ["author_id": snapshot.account, "body": cleaned(post)])
                        post = ""
                        try await load()
                    }
                }
                .disabled(!valid(post, limit: 1000))
            }
            ForEach(snapshot.posts) { item in
                VStack(alignment: .leading, spacing: 6) {
                    Text(snapshot.people[item.author_id]?.label ?? "회원").font(.caption).foregroundStyle(.secondary)
                    Text(item.body)
                    if item.author_id == snapshot.account {
                        Button("글 삭제", role: .destructive) {
                            perform {
                                try await client.deleteSocial("todo_posts", filters: ["id": "eq.\(item.id)"])
                                try await load()
                            }
                        }
                        .buttonStyle(.borderless)
                    }
                }
            }
        }
    }

    private func conversationForm(_ person: Person, account: String) -> some View {
        Section(person.label) {
            Button("공개 피드로") {
                conversation = nil
                messages = []
            }
            ForEach(messages) { item in
                VStack(alignment: .leading, spacing: 4) {
                    Text(item.sender == account ? "나" : person.display_name).font(.caption).foregroundStyle(.secondary)
                    Text(item.body)
                }
            }
            TextField("메시지", text: $reply, axis: .vertical).lineLimit(2...4)
            Button("보내기") {
                perform {
                    try await client.changeSocial("todo_messages", body: ["sender": account, "recipient": person.id, "body": cleaned(reply)])
                    reply = ""
                    messages = try await readMessages(account: account, other: person.id)
                }
            }
            .disabled(!valid(reply, limit: 1000))
        }
    }

    private func load() async throws {
        let account = try await client.socialAccountID()
        async let friendRows: [Friendship] = client.socialRows("todo_friendships")
        async let postRows: [Post] = client.socialRows("todo_posts", filters: ["order": "created_at.desc,id.desc", "limit": "30"])
        let (friends, posts) = try await (friendRows, postRows)
        let ids = Array(Set([account] + friends.map { $0.other(than: account) } + posts.map(\.author_id)))
        var people: [Person] = []
        for start in stride(from: 0, to: ids.count, by: 40) {
            let values = ids[start..<min(start + 40, ids.count)].joined(separator: ",")
            let rows: [Person] = try await client.socialRows("todo_profiles", filters: ["owner_id": "in.(\(values))"])
            people.append(contentsOf: rows)
        }
        snapshot = Snapshot(account: account, people: Dictionary(uniqueKeysWithValues: people.map { ($0.id, $0) }), friends: friends, posts: posts)
        if let conversation {
            if friends.contains(where: { $0.accepted && $0.other(than: account) == conversation.id }) {
                messages = try await readMessages(account: account, other: conversation.id)
            } else {
                self.conversation = nil
                messages = []
            }
        }
    }

    private func readMessages(account: String, other: String) async throws -> [Message] {
        let rows: [Message] = try await client.socialRows("todo_messages", filters: [
            "or": "(and(sender.eq.\(account),recipient.eq.\(other)),and(sender.eq.\(other),recipient.eq.\(account)))",
            "order": "created_at.desc,id.desc", "limit": "50"
        ])
        return Array(rows.reversed())
    }

    private func perform(_ action: @escaping @MainActor () async throws -> Void) {
        Task { await run(action) }
    }

    private func run(_ action: @MainActor () async throws -> Void) async {
        guard !busy else { return }
        busy = true
        notice = nil
        defer { busy = false }
        do { try await action() }
        catch let error as LocalizedError {
            notice = error.errorDescription ?? "작업을 마치지 못했어요. 새로고침 후 다시 시도해 주세요."
        } catch {
            notice = "작업을 마치지 못했어요. 새로고침 후 다시 시도해 주세요."
        }
    }

    private func cleaned(_ text: String) -> String { text.trimmingCharacters(in: .whitespacesAndNewlines) }
    private func valid(_ text: String, limit: Int) -> Bool { (1...limit).contains(cleaned(text).count) }
    private func validHandle(_ text: String) -> Bool {
        text.range(of: #"\A[a-z0-9_]{3,24}\z"#, options: .regularExpression) != nil
    }
}

struct PlannerHistory: View {
    let store: ReminderStore
    let date: Date
    @Environment(\.dismiss) private var dismiss
    @State private var query = ""
    @State private var showStats = false
    @State private var selectedItem: ResultItem?

    private enum ResultItem: Identifiable {
        case task(DaymarkTask, DaymarkCategory)
        case routine(DaymarkRoutine, DaymarkCategory)

        var id: String {
            switch self {
            case let .task(task, _): "task-\(task.id)"
            case let .routine(routine, _): "routine-\(routine.id)"
            }
        }
    }

    private var results: [ResultItem] {
        let term = query.trimmingCharacters(in: .whitespacesAndNewlines)
        guard !term.isEmpty else { return [] }
        let categories = Dictionary(uniqueKeysWithValues: store.categories.map { ($0.id, $0) })
        let tasks: [ResultItem] = store.tasks.compactMap { task in
            guard let category = categories[task.categoryID],
                  [task.title, task.notes, category.title].contains(where: { $0.localizedStandardContains(term) }) else { return nil }
            return .task(task, category)
        }
        let routines: [ResultItem] = store.routines.compactMap { routine in
            guard let category = categories[routine.draft.categoryID],
                  [routine.draft.title, routine.draft.notes, category.title].contains(where: { $0.localizedStandardContains(term) }) else { return nil }
            return .routine(routine, category)
        }
        return tasks + routines
    }

    private var monthEntries: [(category: String, done: Bool)] {
        guard let month = DaymarkDate.calendar.dateInterval(of: .month, for: date) else { return [] }
        let tasks = store.tasks.filter { task in
            guard let day = task.date else { return false }
            return day >= month.start && day < month.end
        }.map { (category: $0.categoryID, done: $0.isComplete) }
        let days = DaymarkDate.monthGrid(containing: date).filter { $0 >= month.start && $0 < month.end }
        let routines = days.flatMap { store.routineOccurrences(on: $0) }.filter { $0.status != .skipped }
        return tasks + routines.map { (category: $0.routine.draft.categoryID, done: $0.status == .completed) }
    }

    var body: some View {
        EditorPanel(title: "검색 및 완료 현황") {
            VStack(spacing: 12) {
                Picker("보기", selection: $showStats) {
                    Text("검색").tag(false)
                    Text("월간 완료").tag(true)
                }
                .pickerStyle(.segmented)
                if !showStats {
                    TextField("제목, 메모, 카테고리 검색", text: $query)
                        .textFieldStyle(.roundedBorder)
                }
                ScrollView {
                    VStack(alignment: .leading, spacing: 12) {
                        if showStats { statistics } else { searchResults }
                    }
                    .frame(maxWidth: .infinity, alignment: .leading)
                }
            }
            .padding(16)
        } actions: {
            Button("닫기") { dismiss() }.keyboardShortcut(.cancelAction)
        }
        .sheet(item: $selectedItem) { item in
            switch item {
            case let .task(task, category): TaskEditor(store: store, task: task, date: date, category: category)
            case let .routine(routine, category): RoutineEditor(store: store, routine: routine, date: date, category: category)
            }
        }
    }

    @ViewBuilder private var searchResults: some View {
        let matches = results
        if matches.isEmpty && !query.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty {
            Text("검색 결과가 없어요.").foregroundStyle(.secondary)
        }
        ForEach(matches) { item in
            Button { selectedItem = item } label: {
                switch item {
                case let .task(task, category):
                    resultLabel(task.title, "\(category.title) · \(task.date.map { DaymarkDate.label($0, format: "yyyy. M. d.") } ?? "날짜 미정")")
                case let .routine(routine, category):
                    resultLabel(routine.draft.title, "\(category.title) · 고정 일정")
                }
            }
            .buttonStyle(.plain)
        }
    }

    private func resultLabel(_ title: String, _ detail: String) -> some View {
        VStack(alignment: .leading, spacing: 4) {
            Text(title).font(.body.weight(.medium))
            Text(detail).font(.caption).foregroundStyle(.secondary)
        }
        .frame(maxWidth: .infinity, alignment: .leading)
        .padding(.vertical, 4)
        .contentShape(Rectangle())
    }

    @ViewBuilder private var statistics: some View {
        let entries = monthEntries
        Text(DaymarkDate.label(date, format: "yyyy년 M월")).font(.headline)
        if entries.isEmpty {
            Text("이번 달에 등록된 일정이 없어요.").foregroundStyle(.secondary)
        } else {
            progress("전체", done: entries.filter(\.done).count, total: entries.count)
            ForEach(store.categories) { category in
                let counts = entries.filter { $0.category == category.id }
                if !counts.isEmpty { progress(category.title, done: counts.filter(\.done).count, total: counts.count) }
            }
        }
    }

    private func progress(_ title: String, done: Int, total: Int) -> some View {
        ProgressView(value: Double(done), total: Double(total)) {
            Text(title)
        } currentValueLabel: {
            Text("\(done) / \(total) 완료")
        }
    }
}

struct EditorPanel<Content: View, Actions: View>: View {
    let title: String
    @ViewBuilder let content: Content
    @ViewBuilder let actions: Actions

    var body: some View {
        VStack(spacing: 0) {
            Text(title)
                .font(.title2.bold())
                .accessibilityAddTraits(.isHeader)
                .frame(maxWidth: .infinity, alignment: .leading)
                .padding(18)
            Divider()
            content
            Divider()
            HStack {
                Spacer()
                actions
            }
            .padding(14)
        }
        #if os(macOS)
        .frame(width: 374, height: 420)
        #endif
    }
}

private struct ImportView: View {
    let store: ReminderStore
    @Environment(\.dismiss) private var dismiss
    @State private var showingImporter = false
    @State private var clipboardText = ""
    @State private var batch: ImportBatch?
    @State private var message: String?
    @State private var busy = false
    @State private var didImport = false

    var body: some View {
        EditorPanel(title: "기존 할 일 가져오기") {
            ScrollView {
                VStack(alignment: .leading, spacing: 14) {
                    Button("엑셀 또는 CSV 선택") { showingImporter = true }
                        .buttonStyle(.borderedProminent)
                    Text("제목, 날짜, 카테고리, 완료 상태, 메모를 읽을 수 있어요. 파일이 없으면 복사한 표나 할 일 목록을 붙여넣으세요.")
                        .font(.footnote)
                        .foregroundStyle(.secondary)
                    TextEditor(text: $clipboardText)
                        .font(.body)
                        .frame(minHeight: 78)
                        .border(.secondary.opacity(0.25))
                        .accessibilityLabel("복사한 할 일")
                    HStack {
                        Button("표 읽기") { preview { try ImportBatch.fromText(clipboardText) } }
                        Button("한 줄씩 읽기") { preview { try ImportBatch.fromLines(clipboardText) } }
                    }
                    .disabled(clipboardText.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty)

                    if let batch { batchPreview(batch) }
                    if let message { Text(message).font(.footnote).foregroundStyle(.secondary) }
                }
                .padding(16)
                .frame(maxWidth: .infinity, alignment: .leading)
            }
            .disabled(busy)
            .interactiveDismissDisabled(busy)
        } actions: {
            Button("닫기") { dismiss() }
                .disabled(busy)
            if let batch, !didImport {
                Button(busy ? "가져오는 중…" : "\(batch.tasks.count)개 가져오기") { importBatch(batch) }
                    .buttonStyle(.borderedProminent)
                    .disabled(busy || store.isImporting)
            }
        }
        .interactiveDismissDisabled(busy)
        .fileImporter(isPresented: $showingImporter, allowedContentTypes: [
            UTType(filenameExtension: "xlsx") ?? .spreadsheet, .commaSeparatedText, .tabSeparatedText, .plainText
        ]) { result in
            switch result {
            case let .success(url):
                busy = true
                Task {
                    let parsed = await Task.detached(priority: .userInitiated) { Result { try ImportBatch.fromFile(url) } }.value
                    busy = false
                    preview { try parsed.get() }
                }
            case let .failure(error):
                message = error.localizedDescription
            }
        }
    }

    private func batchPreview(_ batch: ImportBatch) -> some View {
        VStack(alignment: .leading, spacing: 8) {
            let completed = batch.tasks.filter(\.isComplete).count
            let undated = batch.tasks.filter { $0.date == nil }.count
            Text("읽은 할 일 \(batch.tasks.count)개 · 완료 \(completed)개 · 날짜 미정 \(undated)개")
                .font(.subheadline.weight(.semibold))
            if let dates = batch.dateRange {
                let first = DaymarkDate.label(dates.lowerBound, format: "yyyy.M.d")
                let last = DaymarkDate.label(dates.upperBound, format: "yyyy.M.d")
                Text(first == last ? first : "\(first) ~ \(last)")
                    .font(.footnote)
                    .foregroundStyle(.secondary)
            }
            if batch.rejectedRows > 0 {
                Text("읽지 못한 행 \(batch.rejectedRows)개는 건너뜁니다.")
                    .font(.footnote)
            }
            ForEach(Array(batch.tasks.prefix(4).enumerated()), id: \.offset) { _, task in
                VStack(alignment: .leading, spacing: 2) {
                    Text(task.title).lineLimit(1)
                    let date = task.date.map { DaymarkDate.label($0, format: "yyyy.M.d") } ?? "날짜 미정"
                    Text("\(task.category) · \(date) · \(task.isComplete ? "완료" : "미완료")")
                        .font(.caption)
                        .foregroundStyle(.secondary)
                }
            }
        }
        .frame(maxWidth: .infinity, alignment: .leading)
    }

    private func preview(_ operation: () throws -> ImportBatch) {
        message = nil
        didImport = false
        batch = nil
        do { batch = try operation() }
        catch { message = error.localizedDescription }
    }

    private func importBatch(_ batch: ImportBatch) {
        busy = true
        message = nil
        Task {
            defer { busy = false }
            do {
                let result = try await store.importTasks(batch.tasks)
                didImport = true
                message = "\(result.added)개를 추가했어요. 이미 있는 할 일 \(result.skipped)개는 건너뛰었어요."
            } catch {
                message = error.localizedDescription
            }
        }
    }
}

struct OverdueTasks: View {
    let store: ReminderStore
    let today: Date
    @Environment(\.dismiss) private var dismiss
    @State private var editing: DaymarkTask?

    var body: some View {
        let overdue = store.tasks.filter { !$0.isComplete && ($0.date.map { $0 < today } ?? false) }
        EditorPanel(title: "밀린 할 일") {
            ScrollView {
                VStack(alignment: .leading, spacing: 10) {
                    if overdue.isEmpty { Text("밀린 할 일이 없어요.").foregroundStyle(.secondary) }
                    ForEach(overdue) { task in
                        HStack {
                            Button { editing = task } label: {
                                VStack(alignment: .leading) {
                                    Text(task.title)
                                    if let date = task.date {
                                        Text(DaymarkDate.label(date, format: "M월 d일")).font(.caption).foregroundStyle(.secondary)
                                    }
                                }
                                .frame(maxWidth: .infinity, minHeight: 44, alignment: .leading)
                                .contentShape(Rectangle())
                            }
                            .buttonStyle(.plain)
                            Button("오늘로") { Task { await store.move(task, to: today) } }.disabled(store.isSaving)
                        }
                        Divider()
                    }
                }
                .padding(16)
            }
        } actions: {
            Button("닫기") { dismiss() }
        }
        .sheet(item: $editing) { task in
            if let category = store.categories.first(where: { $0.id == task.categoryID }) {
                TaskEditor(store: store, task: task, date: today, category: category)
            }
        }
    }
}

struct DayListActions: View {
    let store: ReminderStore
    let source: Date
    let today: Date
    @Environment(\.dismiss) private var dismiss
    @State private var option: Action?
    @State private var selectedIDs: Set<String> = []
    @State private var selecting = false
    @State private var destinationAction: Action?
    @State private var target: Date = .now
    @State private var confirmingDeletion = false
    @State private var showingOverdue = false

    private enum Action: String, CaseIterable, Identifiable {
        case today, tomorrow, move, select, copy, delete
        var id: Self { self }
        var title: String {
            switch self {
            case .today: "미완료 할 일 오늘로 옮기기"
            case .tomorrow: "미완료 할 일 내일 하기"
            case .move: "미완료 할 일 다른 날 하기"
            case .select: "할 일 선택"
            case .copy: "모든 할 일 복사"
            case .delete: "모든 할 일 삭제"
            }
        }
        var icon: String {
            switch self {
            case .today: "arrow.turn.down.left"
            case .tomorrow: "arrow.right"
            case .move: "calendar"
            case .select: "checklist"
            case .copy: "plus.square.on.square"
            case .delete: "trash"
            }
        }
    }

    private var tasks: [DaymarkTask] { store.tasks.filter { $0.date == source } }
    private var remaining: [DaymarkTask] { tasks.filter { !$0.isComplete } }
    private var chosen: [DaymarkTask] { selecting ? tasks.filter { selectedIDs.contains($0.id) } : tasks }

    var body: some View {
        EditorPanel(title: destinationAction == .copy ? "복사할 날짜" : destinationAction == .move ? "옮길 날짜" : "목록 메뉴") {
            ScrollView {
                VStack(alignment: .leading, spacing: 4) {
                    if destinationAction != nil {
                        DatePicker("날짜 선택", selection: $target, displayedComponents: .date)
                            .datePickerStyle(.graphical)
                            .environment(\.locale, Locale(identifier: "ko_KR"))
                    } else if selecting {
                        Button("전체 선택") { selectedIDs = Set(tasks.map(\.id)) }
                        ForEach(tasks) { task in
                            Button {
                                if !selectedIDs.insert(task.id).inserted { selectedIDs.remove(task.id) }
                            } label: {
                                Label(task.title, systemImage: selectedIDs.contains(task.id) ? "checkmark.circle.fill" : "circle")
                                    .padding(.horizontal, 8)
                                    .frame(maxWidth: .infinity, minHeight: 44, alignment: .leading)
                                    .contentShape(Rectangle())
                            }
                            .buttonStyle(.plain)
                            .modifier(DeskActionFeedback(selected: selectedIDs.contains(task.id)))
                            .accessibilityAddTraits(selectedIDs.contains(task.id) ? .isSelected : [])
                        }
                    } else {
                        ForEach(Action.allCases) { action in
                            Button { option = action } label: {
                                HStack(spacing: 12) {
                                    Image(systemName: action.icon).frame(width: 30)
                                    Text(action.title)
                                    Spacer()
                                    Image(systemName: option == action ? "largecircle.fill.circle" : "circle")
                                }
                                .padding(.horizontal, 8)
                                .frame(minHeight: 44)
                                .contentShape(Rectangle())
                                .foregroundStyle(action == .delete ? Color.red : Color.primary)
                            }
                            .buttonStyle(.plain)
                            .modifier(DeskActionFeedback(selected: option == action))
                            .disabled(!store.taskLayoutAvailable || tasks.isEmpty ||
                                      (action == .today && source == DaymarkDate.day(.now)) ||
                                      ([.today, .tomorrow, .move].contains(action) && remaining.isEmpty))
                            .accessibilityAddTraits(option == action ? .isSelected : [])
                        }
                        Button("밀린 할 일") { showingOverdue = true }
                            .padding(.top, 6)
                    }
                    if let error = store.errorMessage { Text(error).foregroundStyle(.secondary) }
                }
                .padding(14)
            }
            .disabled(store.isSaving)
        } actions: {
            Button("취소", role: .cancel) { dismiss() }.disabled(store.isSaving)
            if let action = destinationAction {
                Button("확인") {
                    let rows = action == .move && !selecting ? remaining : chosen
                    submit(action == .copy ? "copy" : "move", tasks: rows, date: DaymarkDate.day(target))
                }
                .buttonStyle(.borderedProminent)
                .disabled(store.isSaving || source == DaymarkDate.day(target))
            } else if selecting {
                Button("옮기기") { chooseDate(.move) }.disabled(chosen.isEmpty)
                Button("복사") { chooseDate(.copy) }.disabled(chosen.isEmpty)
                Button("삭제", role: .destructive) { confirmingDeletion = true }.disabled(chosen.isEmpty)
            } else {
                Button("확인") { runOption() }
                    .buttonStyle(.borderedProminent)
                    .disabled(option == nil || store.isSaving)
            }
        }
        .interactiveDismissDisabled(store.isSaving)
        .sheet(isPresented: $showingOverdue) { OverdueTasks(store: store, today: today) }
        .confirmationDialog("할 일 \(chosen.count)개를 삭제할까요?", isPresented: $confirmingDeletion, titleVisibility: .visible) {
            Button("삭제", role: .destructive) { submit("delete", tasks: chosen) }
            Button("취소", role: .cancel) {}
        }
    }

    private func chooseDate(_ action: Action) {
        target = DaymarkDate.offset(source, by: 1)
        destinationAction = action
    }

    private func runOption() {
        switch option {
        case .today:
            let today = DaymarkDate.day(.now)
            if today != source, !remaining.isEmpty { submit("move", tasks: remaining, date: today) }
        case .tomorrow:
            let tomorrow = DaymarkDate.offset(DaymarkDate.day(.now), by: 1)
            if tomorrow == source { chooseDate(.move) }
            else { submit("move", tasks: remaining, date: tomorrow) }
        case .move: chooseDate(.move)
        case .select: selecting = true
        case .copy: chooseDate(.copy)
        case .delete: confirmingDeletion = true
        case nil: break
        }
    }

    private func submit(_ kind: String, tasks: [DaymarkTask], date: Date? = nil) {
        Task { if await store.listAction(kind, tasks: tasks, source: source, target: date) { dismiss() } }
    }
}
