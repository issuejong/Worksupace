import SwiftUI

struct DeskPalette {
    let scheme: ColorScheme
    var paper: Color { scheme == .dark ? Color(red: 0.09, green: 0.13, blue: 0.115) : Color(red: 0.966, green: 0.95, blue: 0.908) }
    var ink: Color { scheme == .dark ? Color(red: 0.93, green: 0.94, blue: 0.88) : Color(red: 0.10, green: 0.19, blue: 0.15) }
    var soft: Color { scheme == .dark ? Color(red: 0.68, green: 0.76, blue: 0.69) : Color(red: 0.31, green: 0.38, blue: 0.32) }
    var rule: Color { ink.opacity(scheme == .dark ? 0.20 : 0.15) }
    var tint: Color { scheme == .dark ? Color(red: 0.62, green: 0.84, blue: 0.70) : Color(red: 0.12, green: 0.34, blue: 0.25) }
    var onTint: Color { scheme == .dark ? Color(red: 0.07, green: 0.17, blue: 0.11) : .white }
    var field: Color { ink.opacity(scheme == .dark ? 0.07 : 0.045) }

    func category(_ category: CategoryColor) -> Color {
        let rgb = category.rgb
        let lift = scheme == .dark ? 0.34 : 0
        return Color(red: rgb.0 + lift, green: rgb.1 + lift, blue: rgb.2 + lift)
    }
}

struct DaymarkView: View {
    let store: ReminderStore
    var compact = false
    @Environment(\.colorScheme) private var scheme
    @Environment(\.scenePhase) private var scenePhase
    @Environment(\.openURL) private var openURL
    #if os(macOS)
    @Environment(\.openSettings) private var openSettings
    #endif
    @State private var today = DaymarkDate.day(.now)
    @State private var selected = DaymarkDate.day(.now)
    @State private var quickTitle = ""
    @State private var quickCategoryID: String?
    @State private var activeSheet: DeskSheet?
    @State private var taskToDelete: DaymarkTask?
    @FocusState private var isQuickFocused: Bool

    private var palette: DeskPalette { DeskPalette(scheme: scheme) }
    private var dateTasks: [DaymarkTask] { store.tasks.filter { $0.date == selected } }
    private var done: Int { dateTasks.filter(\.isComplete).count }
    private var quickCategory: DaymarkCategory? {
        store.categories.first { $0.id == quickCategoryID } ?? store.categories.first
    }
    private var canAdd: Bool {
        !store.isSaving && quickCategory != nil && !quickTitle.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty
    }

    private var previousTasks: [DaymarkTask] {
        guard selected == today else { return [] }
        return store.tasks.filter { !$0.isComplete && ($0.date.map { $0 < today } ?? false) }
    }

    private var unscheduledTasks: [DaymarkTask] {
        guard selected == today else { return [] }
        return store.tasks.filter { $0.date == nil }
    }

    var body: some View {
        VStack(spacing: 0) {
            top
            if store.ready {
                planner
            } else {
                setup
            }
        }
        .background(palette.paper)
        .foregroundStyle(palette.ink)
        .tint(palette.tint)
        .onAppear { updateToday(); store.reload() }
        .onChange(of: scenePhase) { _, phase in
            if phase == .active { updateToday(); store.reload() }
        }
        .onChange(of: store.activeAccount?.id) { _, _ in
            quickTitle = ""
            quickCategoryID = nil
        }
        .onChange(of: store.cloudSite) { _, _ in
            quickTitle = ""
            quickCategoryID = nil
        }
        .task(id: scenePhase) {
            guard scenePhase == .active else { return }
            while !Task.isCancelled {
                do { try await Task.sleep(for: .seconds(30)) } catch { return }
                if store.cloudSite != nil { store.reload() }
            }
        }
        .onReceive(NotificationCenter.default.publisher(for: .NSCalendarDayChanged)) { _ in updateToday() }
        .sheet(item: $activeSheet) { sheet in
            switch sheet {
            case let .task(task):
                if let category = quickCategory {
                    TaskEditor(store: store, task: task, date: selected, category: category)
                }
            case .calendar:
                calendarSheet
            #if os(iOS)
            case .settings:
                DeskSettings(store: store)
            #endif
            case .category:
                CategoryEditor(store: store)
            }
        }
        .alert("할 일을 삭제할까요?", isPresented: Binding(
            get: { taskToDelete != nil }, set: { if !$0 { taskToDelete = nil } }
        ), presenting: taskToDelete) { task in
            Button("삭제", role: .destructive) { Task { await store.delete(task) } }
            Button("취소", role: .cancel) {}
        } message: { task in
            Text(task.title)
        }
        .alert("작업을 마치지 못했어요", isPresented: Binding(
            get: { store.errorMessage != nil }, set: { if !$0 { store.errorMessage = nil } }
        )) {
            Button("확인") { store.errorMessage = nil }
        } message: {
            Text(store.errorMessage ?? "")
        }
    }

    private var top: some View {
        HStack(spacing: 9) {
            Image(systemName: "checkmark.rectangle")
                .font(.title3.weight(.semibold))
                .foregroundStyle(palette.tint)
                .accessibilityHidden(true)
            Text(TodoIdentity.name)
                .font(.headline.weight(.semibold))
                .accessibilityAddTraits(.isHeader)
            Spacer()
            Button(action: showSettings) {
                HStack(spacing: 6) {
                    Image(systemName: "gearshape")
                        .font(.body.weight(.semibold))
                    #if os(macOS)
                    if !compact {
                        Text("설정").font(.subheadline.weight(.medium))
                    }
                    #endif
                }
                .frame(minWidth: 44, minHeight: 44)
                .contentShape(Rectangle())
            }
            .buttonStyle(.plain)
            .accessibilityLabel("설정")
            .help("설정")
        }
        .padding(.leading, 20)
        .padding(.trailing, 10)
        .padding(.top, 5)
        .overlay(alignment: .bottom) { Rectangle().fill(palette.rule).frame(height: 1) }
    }

    private var planner: some View {
        VStack(spacing: 0) {
            calendarHeader
                .padding(.horizontal, 20)
                .padding(.top, 16)
                .padding(.bottom, 12)
            ScrollView {
                VStack(alignment: .leading, spacing: 18) {
                    taskHeader
                    if store.isLoading && store.tasks.isEmpty && !store.categories.isEmpty {
                        ProgressView().frame(maxWidth: .infinity).padding(.vertical, 18)
                            .accessibilityLabel("할 일 불러오는 중")
                    } else if dateTasks.isEmpty {
                        emptyTasks
                    } else {
                        taskGroups(dateTasks)
                    }

                    if !previousTasks.isEmpty {
                        extraSection("밀린 할 일", tasks: previousTasks)
                    }
                    if !unscheduledTasks.isEmpty {
                        extraSection("날짜 미정", tasks: unscheduledTasks)
                    }
                }
                .padding(.horizontal, 20)
                .padding(.top, 16)
                .padding(.bottom, 16)
                .frame(maxWidth: 620)
                .frame(maxWidth: .infinity)
            }
            #if os(iOS)
            .scrollDismissesKeyboard(.interactively)
            #endif

            if quickCategory != nil { quickEntry }
        }
    }

    private var calendarHeader: some View {
        VStack(spacing: 11) {
            HStack(spacing: 4) {
                Button {
                    activeSheet = .calendar
                } label: {
                    HStack(spacing: 7) {
                        Text(DaymarkDate.label(selected, format: "yyyy년 M월"))
                            .font(.title3.weight(.semibold))
                            .lineLimit(1)
                            .minimumScaleFactor(0.75)
                        Image(systemName: "chevron.down").font(.caption2.weight(.semibold))
                            .foregroundStyle(palette.soft)
                    }
                    .frame(minHeight: 44)
                    .contentShape(Rectangle())
                }
                .buttonStyle(.plain)
                .accessibilityHint("월간 달력에서 날짜를 선택합니다")
                Spacer(minLength: 4)
                if selected != today {
                    Button("오늘") { selected = today }
                        .font(.subheadline.weight(.semibold))
                        .foregroundStyle(palette.tint)
                        .frame(minHeight: 44)
                        .buttonStyle(.plain)
                }
                weekButton("chevron.left", label: "이전 주", offset: -7)
                weekButton("chevron.right", label: "다음 주", offset: 7)
            }
            .padding(.trailing, -7)
            HStack(spacing: 4) {
                ForEach(DaymarkDate.week(containing: selected), id: \.self) { date in dayCell(date) }
            }
        }
        .frame(maxWidth: 580)
        .frame(maxWidth: .infinity)
    }

    private func weekButton(_ systemImage: String, label: String, offset: Int) -> some View {
        Button {
            selected = DaymarkDate.offset(selected, by: offset)
        } label: {
            Image(systemName: systemImage)
                .font(.subheadline.weight(.semibold))
                .frame(width: 38, height: 44)
                .contentShape(Rectangle())
        }
        .buttonStyle(.plain)
        .accessibilityLabel(label)
        .help(label)
    }

    private func dayCell(_ date: Date) -> some View {
        let current = selected == date
        let dayTasks = store.tasks.filter { $0.date == date }
        let indicator = !dayTasks.isEmpty
        return Button {
            selected = date
        } label: {
            VStack(spacing: 4) {
                Text(DaymarkDate.label(date, format: "E"))
                    .font(.caption.weight(date == today ? .bold : .medium))
                    .foregroundStyle(current ? palette.onTint : palette.soft)
                Text(DaymarkDate.label(date, format: "d"))
                    .font(.subheadline.weight(.semibold))
                    .monospacedDigit()
                    .foregroundStyle(current ? palette.onTint : palette.ink)
                Capsule()
                    .fill(indicator ? (current ? palette.onTint : palette.tint) : .clear)
                    .frame(width: 12, height: 2)
            }
            .frame(maxWidth: .infinity, minHeight: 54)
            .padding(.vertical, 5)
            .background(current ? palette.tint : (date == today ? palette.field : .clear), in: RoundedRectangle(cornerRadius: 9))
            .contentShape(Rectangle())
        }
        .buttonStyle(.plain)
        .accessibilityLabel(DaymarkDate.label(date, format: "M월 d일 EEEE"))
        .accessibilityValue(indicator ? "할 일 \(dayTasks.count)개" : "")
        .accessibilityAddTraits(current ? .isSelected : [])
    }

    private var taskHeader: some View {
        HStack(alignment: .firstTextBaseline, spacing: 10) {
            Text(selected == today ? "오늘 할 일" : DaymarkDate.label(selected, format: "M월 d일 EEEE"))
                .font(.title2.weight(.bold))
                .accessibilityAddTraits(.isHeader)
            Spacer(minLength: 4)
            if !dateTasks.isEmpty {
                Text("\(done) / \(dateTasks.count) 완료")
                    .font(.caption.weight(.semibold))
                    .monospacedDigit()
                    .foregroundStyle(palette.soft)
                    .accessibilityLabel("전체 \(dateTasks.count)개 중 \(done)개 완료")
            }
        }
        .padding(.top, 1)
    }

    @ViewBuilder
    private var emptyTasks: some View {
        VStack(alignment: .leading, spacing: 10) {
            if store.categories.isEmpty {
                Text("카테고리를 만들면 할 일을 추가할 수 있어요.")
                    .foregroundStyle(palette.soft)
                HStack(spacing: 10) {
                    Button("기본 카테고리 만들기") {
                        Task { _ = await store.addCategory(ReminderStore.defaultCategory, color: .pine) }
                    }
                    .buttonStyle(.borderedProminent)
                    Button("가져오기", action: showSettings)
                        .buttonStyle(.bordered)
                }
            } else {
                Text("이날에 등록된 할 일이 없어요.")
                    .foregroundStyle(palette.soft)
            }
        }
        .font(.subheadline)
        .frame(maxWidth: .infinity, alignment: .leading)
        .padding(.vertical, 13)
        .padding(.horizontal, 12)
        .background(palette.field, in: RoundedRectangle(cornerRadius: 9))
    }

    private func taskGroups(_ tasks: [DaymarkTask]) -> some View {
        VStack(alignment: .leading, spacing: 15) {
            ForEach(store.categories) { category in
                let rows = tasks.filter { $0.categoryID == category.id }
                if !rows.isEmpty {
                    VStack(alignment: .leading, spacing: 1) {
                        HStack(spacing: 7) {
                            Circle().fill(palette.category(category.color)).frame(width: 7, height: 7)
                                .accessibilityHidden(true)
                            Text(category.title)
                                .font(.subheadline.weight(.semibold))
                                .accessibilityAddTraits(.isHeader)
                            Spacer(minLength: 0)
                        }
                        .padding(.bottom, 3)
                        ForEach(rows.filter { !$0.isComplete } + rows.filter(\.isComplete)) { task in
                            taskRow(task, category: category)
                        }
                    }
                }
            }
        }
    }

    private func extraSection(_ title: String, tasks: [DaymarkTask]) -> some View {
        DisclosureGroup {
            taskGroups(tasks).padding(.top, 10)
        } label: {
            Text("\(title)  \(tasks.count)")
                .font(.subheadline.weight(.semibold))
        }
        .padding(.top, 8)
    }

    private func taskRow(_ task: DaymarkTask, category: DaymarkCategory) -> some View {
        HStack(spacing: 3) {
            Button {
                Task { await store.setComplete(!task.isComplete, task: task) }
            } label: {
                Image(systemName: task.isComplete ? "checkmark.circle.fill" : "circle")
                    .font(.body.weight(.medium))
                    .foregroundStyle(palette.category(category.color))
                    .frame(width: 44, height: 44)
                    .contentShape(Rectangle())
            }
            .buttonStyle(.plain)
            .disabled(store.isSaving)
            .accessibilityLabel(task.isComplete ? "\(task.title) 완료 취소" : "\(task.title) 완료")

            Button { activeSheet = .task(task) } label: {
                VStack(alignment: .leading, spacing: 4) {
                    Text(task.title)
                        .strikethrough(task.isComplete)
                        .foregroundStyle(task.isComplete ? palette.soft : palette.ink)
                        .multilineTextAlignment(.leading)
                    if task.date != nil && task.date != selected, let date = task.date {
                        Text(DaymarkDate.label(date, format: "M월 d일"))
                            .font(.caption2)
                            .foregroundStyle(palette.soft)
                    }
                }
                .frame(maxWidth: .infinity, minHeight: 44, alignment: .leading)
                .contentShape(Rectangle())
            }
            .buttonStyle(.plain)
            .accessibilityHint("할 일을 편집합니다")
            if task.repeats != .never || task.hasOtherRepeat {
                Image(systemName: "repeat").font(.caption)
                    .foregroundStyle(palette.soft)
                    .accessibilityLabel(task.hasOtherRepeat ? "사용자 설정 반복" : task.repeats.title)
            }
            Menu {
                Button("편집") { activeSheet = .task(task) }
                if !task.isComplete && task.date != today {
                    Button("오늘로 옮기기") { Task { await store.move(task, to: today) } }
                }
                Button("삭제", role: .destructive) { taskToDelete = task }
            } label: {
                Image(systemName: "ellipsis")
                    .font(.caption.weight(.semibold))
                    .foregroundStyle(palette.soft)
                    .frame(width: 44, height: 44)
                    .contentShape(Rectangle())
            }
            .menuStyle(.borderlessButton)
            #if os(macOS)
            .menuIndicator(.hidden)
            .fixedSize()
            #endif
            .accessibilityLabel("\(task.title) 옵션")
        }
        .font(.body)
        .padding(.leading, -11)
        .padding(.trailing, -10)
        .overlay(alignment: .bottom) {
            Rectangle().fill(palette.rule).frame(height: 1).padding(.leading, 11).padding(.trailing, 10)
        }
    }

    private var quickEntry: some View {
        HStack(spacing: 7) {
            Menu {
                ForEach(store.categories) { category in
                    Button(category.title) { quickCategoryID = category.id }
                }
                Divider()
                Button("카테고리 만들기") { activeSheet = .category }
            } label: {
                Image(systemName: "circle.grid.2x2.fill")
                    .foregroundStyle(quickCategory.map { palette.category($0.color) } ?? palette.tint)
                    .frame(width: 44, height: 44)
            }
            .menuStyle(.borderlessButton)
            #if os(macOS)
            .menuIndicator(.hidden)
            .fixedSize()
            #endif
            .accessibilityLabel("카테고리: \(quickCategory?.title ?? "")")
            .help(quickCategory?.title ?? "카테고리")

            TextField("할 일 추가", text: $quickTitle)
                .textFieldStyle(.plain)
                .focused($isQuickFocused)
                .submitLabel(.done)
                .onSubmit(addQuickTask)
                .accessibilityHint("선택한 날짜에 추가합니다")

            Button {
                if canAdd { addQuickTask() }
                else { activeSheet = .task(nil) }
            } label: {
                Image(systemName: "plus")
                    .font(.body.weight(.semibold))
                    .frame(width: 44, height: 44)
                    .foregroundStyle(palette.onTint)
                    .background(palette.tint, in: RoundedRectangle(cornerRadius: 8))
                    .contentShape(Rectangle())
            }
            .buttonStyle(.plain)
            .accessibilityLabel("할 일 추가")
            .help("할 일 추가")
        }
        .font(.subheadline)
        .padding(.horizontal, 16)
        .padding(.vertical, 9)
        .frame(maxWidth: 620)
        .frame(maxWidth: .infinity)
        .overlay(alignment: .top) { Rectangle().fill(palette.rule).frame(height: 1) }
        .background(palette.paper)
    }

    private var setup: some View {
        VStack(alignment: .leading, spacing: 12) {
            Spacer(minLength: 0)
            Image(systemName: "checkmark.rectangle.stack")
                .font(.largeTitle.weight(.medium))
                .foregroundStyle(palette.tint)
                .accessibilityHidden(true)
            if store.cloudSite != nil {
                Text(store.isLoading ? "할 일을 불러오는 중…" : "웹 동기화에 로그인")
                    .font(.title2.bold())
                Button("설정 열기") { showSettings() }.buttonStyle(.borderedProminent)
            } else if store.access == .fullAccess {
                Text("할 일을 어디에 저장할까요?")
                    .font(.title2.bold())
                Text("맥과 아이폰에서 같이 쓰려면 두 기기에서 같은 Apple 계정의 iCloud를 선택하세요.")
                    .foregroundStyle(palette.soft)
                if !store.accounts.isEmpty {
                    chooseAccount
                        .buttonStyle(.borderedProminent)
                }
                Button("계정 새로고침") { store.reload() }
                Button("웹 동기화 설정") { showSettings() }
            } else {
                Text("미리 알림에 연결")
                    .font(.title2.bold())
                Text("\(TodoIdentity.name)에서 만드는 할 일은 Apple 미리 알림에 저장돼요. iCloud 목록을 쓰면 아이폰과 동기화할 수 있어요.")
                    .foregroundStyle(palette.soft)
                if store.access == .denied || store.access == .restricted {
                    Button("미리 알림 권한 설정") { openPermissionSettings() }
                        .buttonStyle(.borderedProminent)
                } else {
                    Button("미리 알림 연결") { Task { await store.requestAccess() } }
                        .buttonStyle(.borderedProminent)
                }
                Button("웹 동기화 설정") { showSettings() }
            }
            Spacer(minLength: 0)
        }
        .frame(maxWidth: 360, maxHeight: .infinity, alignment: .leading)
        .padding(20)
        .frame(maxWidth: .infinity, maxHeight: .infinity)
    }

    private var chooseAccount: some View {
        Menu("저장 계정 선택") {
            ForEach(store.accounts) { account in
                Button(account.local ? "\(account.title) (이 기기)" : account.title) {
                    store.selectAccount(account)
                }
            }
        }
    }

    private var calendarSheet: some View {
        VStack(spacing: 12) {
            DatePicker("날짜 선택", selection: Binding(
                get: { selected }, set: { selected = DaymarkDate.day($0) }
            ), displayedComponents: .date)
                .datePickerStyle(.graphical)
                .labelsHidden()
                .environment(\.calendar, DaymarkDate.calendar)
                .environment(\.locale, Locale(identifier: "ko_KR"))
            Button("확인") { activeSheet = nil }
                .keyboardShortcut(.defaultAction)
                .buttonStyle(.borderedProminent)
        }
        .padding(20)
        #if os(macOS)
        .frame(width: 325)
        #endif
    }

    private func addQuickTask() {
        guard canAdd, let quickCategory else { return }
        let draft = TaskDraft(title: quickTitle, date: selected, categoryID: quickCategory.id)
        Task {
            if await store.save(draft), quickTitle == draft.title { quickTitle = "" }
        }
    }

    private func updateToday() {
        let day = DaymarkDate.day(.now)
        if selected == today { selected = day }
        today = day
    }

    private func showSettings() {
        #if os(macOS)
        openSettings()
        #else
        activeSheet = .settings
        #endif
    }

    private func openPermissionSettings() {
        #if os(macOS)
        let address = "x-apple.systempreferences:com.apple.preference.security?Privacy_Reminders"
        #else
        let address = UIApplication.openSettingsURLString
        #endif
        if let url = URL(string: address) { openURL(url) }
    }
}

private enum DeskSheet: Identifiable {
    case task(DaymarkTask?)
    case category, calendar
    #if os(iOS)
    case settings
    #endif

    var id: String {
        switch self {
        case let .task(task): "task-\(task?.id ?? "new")"
        case .category: "category"
        case .calendar: "calendar"
        #if os(iOS)
        case .settings: "settings"
        #endif
        }
    }
}
