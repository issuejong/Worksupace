import SwiftUI
#if os(macOS)
import AppKit
#endif

struct DeskPalette {
    let scheme: ColorScheme
    var holiday: Color { color(0xff7777, 0xce172b) }
    var selectedHoliday: Color { color(0xba1024, 0xff8585) }
    var paper: Color { color(0x000000, 0xffffff) }
    var indexPage: Color { color(0x101010, 0xf5f5f5) }
    var cover: Color { indexPage }
    var onCover: Color { ink }
    var ink: Color { color(0xf5f5f5, 0x171717) }
    var soft: Color { color(0xb8b8b8, 0x565656) }
    var rule: Color { color(0x383838, 0xdedede) }
    var tint: Color { color(0xededed, 0x171717) }
    var onTint: Color { color(0x111111, 0xffffff) }
    var field: Color { color(0x292929, 0xe8e8e8) }

    private func color(_ dark: UInt32, _ light: UInt32) -> Color {
        let rgb = scheme == .dark ? dark : light
        return Color(red: Double(rgb >> 16) / 255,
                     green: Double((rgb >> 8) & 255) / 255,
                     blue: Double(rgb & 255) / 255)
    }

    func category(_ category: CategoryColor) -> Color {
        switch category {
        case .pine: color(0xa8caa4, 0x4b704f)
        case .clay: color(0xe49a85, 0x9c4f3a)
        case .ink: color(0x96b8d1, 0x465d74)
        case .gold: color(0xdebb7d, 0x845817)
        case .plum: color(0xc7a6ca, 0x79516d)
        }
    }
}

struct DeskActionFeedback: ViewModifier {
    let selected: Bool
    @Environment(\.colorScheme) private var scheme
    @FocusState private var focused: Bool
    @State private var hovered = false

    func body(content: Content) -> some View {
        let palette = DeskPalette(scheme: scheme)
        let shape = RoundedRectangle(cornerRadius: 8)
        content
            .background(selected ? palette.field : hovered ? palette.field.opacity(0.65) : .clear, in: shape)
            .overlay { shape.strokeBorder(focused ? palette.tint : .clear, lineWidth: 1.5).allowsHitTesting(false) }
            .focusEffectDisabled()
            .focused($focused)
            .onHover { hovered = $0 }
    }
}

struct DaymarkView: View {
    let store: ReminderStore
    var compact = false
    @State private var useFallback = false
    @State private var plannerReady = false
    @Environment(\.colorScheme) private var scheme
    @Environment(\.scenePhase) private var scenePhase
    @Environment(\.openURL) private var openURL
    #if os(macOS)
    @Environment(\.openSettings) private var openSettings
    #endif
    @AppStorage("plannerMemoHeight") private var preferredMemoHeight = 166.0
    @GestureState private var memoTranslation: CGFloat = 0
    @State private var sidebarMenuHeight: CGFloat = 0
    @State private var hoveringMemoDivider = false
    @AppStorage("plannerSidebarWidth") private var preferredSidebarWidth = 166.0
    @GestureState private var sidebarTranslation: CGFloat = 0
    @State private var hoveringSidebarDivider = false
    @State private var today = DaymarkDate.day(.now)
    @State private var selected = DaymarkDate.day(.now)
    @State private var showingAll = false
    @State private var inlineCategoryID: String?
    @State private var inlineTitle = ""
    @State private var inlineFrame: CGRect = .null
    @State private var taskOptionsID: String?
    @State private var hoveredTaskID: String?
    @FocusState private var focusedTaskActionID: String?
    @State private var dropTargetID: String?
    @GestureState private var heldTaskID: String?
    @State private var draggedTaskID: String?
    @State private var taskRowHeights: [String: CGFloat] = [:]
    @Environment(\.accessibilityReduceMotion) private var reduceMotion
    @FocusState private var inlineFocused: Bool
    @State private var categoryFilter: String?
    @State private var collapsedCategories: Set<String> = []
    @AppStorage("plannerAppearance") private var appearance = PlannerAppearance.dark
    @State private var sortingCategoryID: String?
    @State private var holidays = KoreanHolidays.saved()
    @AppStorage("plannerCalendarDisplay") private var calendarDisplay = CalendarDisplay.month
    @State private var activeSheet: DeskSheet?

    private let rowControlSize: CGFloat = 44
    private let rowColumnSpacing: CGFloat = 6

    private var palette: DeskPalette { DeskPalette(scheme: scheme) }
    private var dateTasks: [DaymarkTask] {
        store.tasks.filter { $0.date == selected && showsCategory($0.categoryID) }
    }
    private var dateRoutines: [RoutineOccurrence] {
        store.routineOccurrences(on: selected).filter { showsCategory($0.routine.draft.categoryID) }
    }
    private var scheduledCount: Int { dateTasks.count + dateRoutines.filter { $0.status != .skipped }.count }
    private var done: Int { dateTasks.filter(\.isComplete).count + dateRoutines.filter { $0.status == .completed }.count }

    private var filteredCategory: DaymarkCategory? {
        guard let categoryFilter else { return nil }
        return store.categories.first { $0.id == categoryFilter }
    }

    private func showsCategory(_ id: String) -> Bool {
        guard let categoryFilter else { return true }
        return categoryFilter == id || filteredCategory == nil
    }

    private var defaultCategory: DaymarkCategory? {
        filteredCategory ?? store.categories.first
    }

    private var unscheduledTasks: [DaymarkTask] {
        guard selected == today else { return [] }
        return store.tasks.filter { $0.date == nil && showsCategory($0.categoryID) }
    }

    var body: some View {
        VStack(spacing: 0) {
            if store.ready {
                Group {
                    if !compact, !useFallback, let client = store.socialClient {
                        SharedPlanner(store: store, client: client, settings: showSettings,
                                      fallback: { useFallback = true }, ready: { plannerReady = true })
                            .id(ObjectIdentifier(client))
                            .overlay {
                                if !plannerReady { ZStack { palette.paper; ProgressView() } }
                            }
                            .task {
                                try? await Task.sleep(for: .seconds(18))
                                if !Task.isCancelled && !plannerReady { useFallback = true }
                            }
                    } else {
                        planner
                    }
                }
                .modifier(ReleaseNotice(enabled: !compact && activeSheet == nil && store.errorMessage == nil
                    && (plannerReady || useFallback || store.cloudAccount == nil)))
            } else {
                top
                setup
            }
        }
        .background(palette.paper)
        .coordinateSpace(name: "planner")
        .simultaneousGesture(SpatialTapGesture(coordinateSpace: .named("planner")).onEnded { tap in
            if inlineFocused, !inlineFrame.contains(tap.location) { clearInlineEntry() }
        })
        .foregroundStyle(palette.ink)
        .tint(palette.tint)
        .onAppear { updateToday(); store.reload() }
        .onChange(of: selected) { _, _ in clearInlineEntry() }
        .onChange(of: showingAll) { _, _ in clearInlineEntry() }
        .onChange(of: categoryFilter) { _, _ in clearInlineEntry() }
        .onChange(of: store.categories.map(\.id)) { _, ids in
            if let categoryFilter, !ids.contains(categoryFilter) {
                self.categoryFilter = nil
            }
        }
        .onChange(of: scenePhase) { _, phase in
            if phase == .active { updateToday(); store.reload() }
            else { Task { await store.memo.flush() } }
        }
        .onChange(of: store.activeAccount?.id) { _, _ in
            categoryFilter = nil
            clearInlineEntry()
        }
        .onChange(of: store.cloudAccount) { _, _ in
            useFallback = false
            plannerReady = false
        }
        .onChange(of: store.cloudSite) { _, _ in
            categoryFilter = nil
            clearInlineEntry()
        }
        .task(id: today) {
            if let refreshed = await KoreanHolidays.refresh() { holidays = refreshed }
        }
        .task(id: scenePhase) {
            guard scenePhase == .active else { return }
            while !Task.isCancelled {
                do { try await Task.sleep(for: .seconds(30)) } catch { return }
                if store.cloudSite != nil && (compact || !plannerReady || useFallback) { store.reload() }
            }
        }
        .onReceive(NotificationCenter.default.publisher(for: .NSCalendarDayChanged)) { _ in updateToday() }
        .sheet(item: $activeSheet) { sheet in
            switch sheet {
            case let .task(task):
                if let category = defaultCategory {
                    TaskEditor(store: store, task: task, date: selected, category: category)
                }
            case let .deleteTask(task):
                TaskDeleteConfirmation(store: store, task: task)
            case let .reschedule(task):
                TaskReschedule(store: store, task: task, date: task.date ?? selected)
            case .calendar:
                calendarSheet
            case .calendarPanel:
                EditorPanel(title: "달력·카테고리") {
                    ScrollView { calendarPanel }
                } actions: {
                    Button("닫기") { activeSheet = nil }
                }
                .foregroundStyle(palette.ink)
                .background(palette.paper)
            #if os(iOS)
            case .settings:
                DeskSettings(store: store)
            #endif
            case .category:
                CategoryEditor(store: store)
            case .memo:
                expandedMemo
                    .onDisappear { Task { await store.memo.flush() } }
            case .categories:
                CategoryManager(store: store)
            case .routines:
                RoutineManager(store: store, date: selected)
            case .history:
                PlannerHistory(store: store, date: selected)
            case .overdue:
                OverdueTasks(store: store, today: today)
            case let .moveDay(day):
                DayListActions(store: store, source: day, today: today)
            case .social:
                if let client = store.socialClient { SocialView(client: client) }
            case let .routine(routine):
                if let category = defaultCategory {
                    RoutineEditor(store: store, routine: routine, date: selected, category: category)
                }
            }
        }
        .alert("작업을 마치지 못했어요", isPresented: Binding(
            get: { store.errorMessage != nil }, set: { if !$0 { store.errorMessage = nil } }
        )) {
            Button("확인") { store.errorMessage = nil }
        } message: {
            Text(store.errorMessage ?? "")
        }
    }

    private var brand: some View {
        Label {
            Text(TodoIdentity.name).font(.system(.headline, design: .serif, weight: .bold))
        } icon: {
            Image(systemName: "checkmark")
                .font(.system(size: 10, weight: .bold))
                .foregroundStyle(.black)
                .frame(width: 17, height: 17)
                .background(.white, in: RoundedRectangle(cornerRadius: 4))
                .overlay { RoundedRectangle(cornerRadius: 4).strokeBorder(.black.opacity(0.18)) }
        }
        .accessibilityAddTraits(.isHeader)
    }

    private var top: some View {
        HStack(spacing: 8) {
            brand
            Spacer(minLength: 0)
            if store.ready {
                if store.cloudAccount != nil {
                    Button { activeSheet = .memo } label: {
                        Image(systemName: "note.text")
                            .frame(width: 44, height: 44).contentShape(Rectangle())
                    }
                    .buttonStyle(.plain)
                    .accessibilityLabel("고정 메모")
                }
                Button { activeSheet = .calendarPanel } label: {
                    Image(systemName: "calendar")
                        .frame(width: 44, height: 44).contentShape(Rectangle())
                }
                .buttonStyle(.plain)
                .accessibilityLabel("달력과 카테고리")
                Menu {
                    navigationActions
                } label: {
                    Image(systemName: "line.3.horizontal")
                        .frame(width: 44, height: 44).contentShape(Rectangle())
                }
                .menuStyle(.borderlessButton)
                #if os(macOS)
                .menuIndicator(.hidden).fixedSize()
                #endif
                .accessibilityLabel("주 메뉴")
            } else {
                themeButton
                Button(action: showSettings) {
                    Image(systemName: "gearshape")
                        .frame(width: 44, height: 44).contentShape(Rectangle())
                }
                .buttonStyle(.plain)
                .accessibilityLabel("설정")
            }
        }
        .frame(minHeight: 48)
        .padding(.horizontal, 16)
        .background(palette.cover)
        .overlay(alignment: .bottom) { Rectangle().fill(palette.rule).frame(height: 1) }
    }

    @ViewBuilder private var navigationActions: some View {
        navigationButton("오늘", icon: "house", selected: !showingAll) {
            showingAll = false
            selected = today
            categoryFilter = nil
        }
        navigationButton("전체 할 일", icon: "checklist", selected: showingAll) {
            showingAll = true
            categoryFilter = nil
        }
        if store.plannerAvailable {
            navigationButton("고정 일정", icon: "calendar.badge.clock") { activeSheet = .routines }
        }
        navigationButton("검색·기록", icon: "magnifyingglass") { activeSheet = .history }
        if store.socialClient != nil {
            navigationButton("친구", icon: "person.2") { activeSheet = .social }
        }
        navigationButton("설정", icon: "gearshape", action: showSettings)
    }

    private func navigationButton(_ title: String, icon: String, selected: Bool = false,
                                  action: @escaping () -> Void) -> some View {
        Button(action: action) {
            Label(title, systemImage: icon)
                .frame(maxWidth: .infinity, minHeight: 44, alignment: .leading)
                .padding(.horizontal, 10)
                .contentShape(Rectangle())
        }
        .buttonStyle(.plain)
        .modifier(DeskActionFeedback(selected: selected))
        .accessibilityAddTraits(selected ? .isSelected : [])
    }

    private var planner: some View {
        GeometryReader { geometry in
            if !compact && geometry.size.width >= 720 {
                let calendarWidth = min(geometry.size.width * 0.34, 350)
                let maxSidebarWidth = min(480, geometry.size.width - calendarWidth - 330)
                VStack(spacing: 0) {
                    if geometry.size.width < 960 { top }
                    HStack(spacing: 0) {
                        if geometry.size.width >= 960 {
                            VStack(spacing: 12) {
                                ScrollView {
                                    VStack(alignment: .leading, spacing: 8) {
                                        brand.padding(.bottom, 18)
                                        navigationActions
                                    }
                                    .padding(16)
                                    .onGeometryChange(for: CGFloat.self) { $0.size.height } action: {
                                        sidebarMenuHeight = $0
                                    }
                                }
                                if store.cloudAccount != nil {
                                    let maxMemoHeight = max(112, geometry.size.height - sidebarMenuHeight - 24)
                                    memoEditor(expanded: false)
                                        .frame(height: memoHeight(maximum: maxMemoHeight, offset: -memoTranslation))
                                        .overlay(alignment: .top) { memoResizeHandle(maximum: maxMemoHeight) }
                                        .padding(.horizontal, 10)
                                        .padding(.bottom, 12)
                                }
                            }
                            .frame(width: sidebarWidth(maximum: maxSidebarWidth, offset: sidebarTranslation))
                            .background(palette.indexPage)
                            sidebarDivider(maximum: maxSidebarWidth)
                        }
                        taskPage
                        Divider().overlay(palette.rule)
                        ScrollView { calendarPanel }
                            .frame(width: calendarWidth)
                            .background(palette.indexPage)
                    }
                }
            } else {
                VStack(spacing: 0) {
                    top
                    taskPage
                }
            }
        }
    }

    private func sidebarWidth(maximum: CGFloat, offset: CGFloat = 0) -> CGFloat {
        let start = min(maximum, max(166, CGFloat(preferredSidebarWidth)))
        return min(maximum, max(166, start + offset))
    }

    private func sidebarDivider(maximum: CGFloat) -> some View {
        Rectangle()
            .fill(hoveringSidebarDivider ? palette.soft : palette.rule)
            .frame(width: 1)
            .frame(width: 9)
            .contentShape(Rectangle())
            .gesture(DragGesture(minimumDistance: 1, coordinateSpace: .global)
                .updating($sidebarTranslation) { value, translation, _ in
                    translation = value.translation.width
                }
                .onEnded { value in
                    preferredSidebarWidth = Double(sidebarWidth(maximum: maximum, offset: value.translation.width))
                })
            .onHover { hovering in
                hoveringSidebarDivider = hovering
                #if os(macOS)
                if hovering { NSCursor.resizeLeftRight.set() }
                else { NSCursor.arrow.set() }
                #endif
            }
            .accessibilityLabel("왼쪽 패널 너비")
            .accessibilityValue("\(Int(sidebarWidth(maximum: maximum)))")
            .accessibilityAdjustableAction { direction in
                switch direction {
                case .increment:
                    preferredSidebarWidth = Double(sidebarWidth(maximum: maximum, offset: 16))
                case .decrement:
                    preferredSidebarWidth = Double(sidebarWidth(maximum: maximum, offset: -16))
                @unknown default: break
                }
            }
    }

    private var expandedMemo: some View {
        VStack(spacing: 0) {
            HStack {
                Text("메모").font(.title2.bold()).accessibilityAddTraits(.isHeader)
                Spacer()
                Button("닫기") { activeSheet = nil }
            }
            .padding(18)
            Divider()
            memoEditor(expanded: true)
                .padding(16)
        }
        #if os(macOS)
        .frame(width: 640, height: 520)
        #endif
    }

    private func memoHeight(maximum: CGFloat, offset: CGFloat = 0) -> CGFloat {
        let start = min(maximum, max(112, CGFloat(preferredMemoHeight)))
        return min(maximum, max(112, start + offset))
    }

    private func memoResizeHandle(maximum: CGFloat) -> some View {
        Capsule()
            .fill(hoveringMemoDivider ? palette.soft : palette.rule)
            .frame(width: 30, height: 3)
            .frame(maxWidth: .infinity)
            .frame(height: 10)
            .contentShape(Rectangle())
            .offset(y: -5)
            .gesture(DragGesture(minimumDistance: 1, coordinateSpace: .global)
                .updating($memoTranslation) { value, translation, _ in
                    translation = value.translation.height
                }
                .onEnded { value in
                    preferredMemoHeight = Double(memoHeight(maximum: maximum, offset: -value.translation.height))
                })
            .onHover { hovering in
                hoveringMemoDivider = hovering
                #if os(macOS)
                if hovering { NSCursor.resizeUpDown.set() }
                else { NSCursor.arrow.set() }
                #endif
            }
            .accessibilityLabel("메모 높이")
            .accessibilityValue("\(Int(memoHeight(maximum: maximum)))")
            .accessibilityAdjustableAction { direction in
                switch direction {
                case .increment:
                    preferredMemoHeight = Double(memoHeight(maximum: maximum, offset: 16))
                case .decrement:
                    preferredMemoHeight = Double(memoHeight(maximum: maximum, offset: -16))
                @unknown default: break
                }
            }
    }

    private func memoEditor(expanded: Bool) -> some View {
        VStack(alignment: .leading, spacing: 6) {
            if !expanded {
                HStack {
                    Text("메모").font(.subheadline.weight(.semibold))
                    Spacer(minLength: 0)
                    Button { activeSheet = .memo } label: {
                        Image(systemName: "arrow.up.left.and.arrow.down.right")
                            .frame(width: 26, height: 24)
                    }
                    .buttonStyle(.plain)
                    .modifier(DeskActionFeedback(selected: false))
                    .help("메모 크게 보기")
                    .accessibilityLabel("메모 크게 보기")
                }
            }
            TextEditor(text: Binding(get: { store.memo.text }, set: { store.memo.edit($0) }))
                .scrollContentBackground(.hidden)
                .frame(minHeight: expanded ? 180 : 28, maxHeight: .infinity)
                .disabled(!store.memo.ready)
                .accessibilityLabel("고정 메모")
                .overlay(alignment: .topLeading) {
                    if store.memo.text.isEmpty && store.memo.ready {
                        Text("메모 입력")
                            .foregroundStyle(palette.soft)
                            .padding(.leading, 5)
                            #if os(iOS)
                            .padding(.top, 8)
                            #endif
                            .allowsHitTesting(false)
                            .accessibilityHidden(true)
                    }
                }
                .font(.body)
            if !store.memo.status.isEmpty {
                Text(store.memo.status).font(.caption).foregroundStyle(palette.soft)
            }
            if let label = store.memo.retryLabel {
                Button(label) { Task { await store.memo.retry() } }
                    .controlSize(.small)
            }
        }
        .padding(8)
        .background(palette.paper, in: RoundedRectangle(cornerRadius: 8))
        .overlay { RoundedRectangle(cornerRadius: 8).strokeBorder(palette.rule).allowsHitTesting(false) }
    }

    private var calendarPanel: some View {
        VStack(spacing: 16) {
            calendarHeader
            Divider()
            VStack(alignment: .leading, spacing: 4) {
                HStack {
                    Text("카테고리").font(.subheadline.weight(.semibold))
                    Spacer(minLength: 0)
                    Button { activeSheet = .categories } label: {
                        Image(systemName: "slider.horizontal.3").frame(width: 44, height: 44)
                            .contentShape(Rectangle())
                    }
                    .buttonStyle(.plain)
                    .accessibilityLabel("카테고리 관리")
                }
                categoryChip(nil)
                ForEach(store.categories) { category in categoryChip(category) }
            }
            .frame(maxWidth: .infinity, alignment: .leading)
        }
        .padding(16)
    }

    private var taskPage: some View {
        ScrollView {
            VStack(alignment: .leading, spacing: 16) {
                taskHeader
                if let category = filteredCategory {
                    Button {
                        categoryFilter = nil
                    } label: {
                        Label(category.title, systemImage: "xmark.circle")
                            .font(.subheadline)
                            .lineLimit(1)
                            .padding(.horizontal, 10)
                            .frame(minHeight: 44)
                            .background(palette.field, in: RoundedRectangle(cornerRadius: 8))
                    }
                    .buttonStyle(.plain)
                    .accessibilityLabel("\(category.title) 카테고리 필터 해제")
                }
                if showingAll {
                    let tasks = store.tasks.filter { showsCategory($0.categoryID) }
                        .sorted { ($0.date ?? .distantPast) > ($1.date ?? .distantPast) }
                    Text("할 일 \(tasks.count)개").foregroundStyle(palette.soft)
                    if tasks.isEmpty { emptyTasks } else { taskGroups(tasks) }
                } else {
                    daySummary
                    if store.categories.isEmpty {
                        if store.isLoading {
                            ProgressView().frame(maxWidth: .infinity).padding(.vertical, 18)
                                .accessibilityLabel("할 일 불러오는 중")
                        } else {
                            emptyTasks
                        }
                    } else {
                        taskGroups(dateTasks, dayList: true)
                    }
                    if !unscheduledTasks.isEmpty { extraSection("날짜 미정", tasks: unscheduledTasks) }
                }
            }
            .padding(20)
            .frame(maxWidth: 770)
            .frame(maxWidth: .infinity)
        }
        #if os(iOS)
        .scrollDismissesKeyboard(.interactively)
        #endif
        .background(palette.paper)
    }

    private var daySummary: some View {
        VStack(alignment: .leading, spacing: 8) {
            HStack(spacing: 10) {
                Text(scheduledCount > 0 && done == scheduledCount ? "모두 완료" : "남은 할 일 \(scheduledCount - done)개")
                    .font(.subheadline.weight(.semibold))
                if scheduledCount > 0 {
                    Text("\(done) / \(scheduledCount) 완료").font(.caption).foregroundStyle(palette.soft)
                }
            }
            if scheduledCount > 0 {
                HStack(spacing: 10) {
                    GeometryReader { geometry in
                        Capsule().fill(palette.rule)
                            .overlay(alignment: .leading) {
                                Capsule().fill(palette.tint)
                                    .frame(width: geometry.size.width * Double(done) / Double(scheduledCount))
                            }
                    }
                    .frame(height: 7)
                    .accessibilityElement(children: .ignore)
                        .accessibilityLabel("선택일 완료율")
                        .accessibilityValue(Text(Double(done) / Double(scheduledCount), format: .percent.precision(.fractionLength(0))))
                    Text(Double(done) / Double(scheduledCount), format: .percent.precision(.fractionLength(0)))
                        .font(.caption).foregroundStyle(palette.soft)
                        .accessibilityHidden(true)
                }
            }
        }
        .monospacedDigit()
        .frame(maxWidth: .infinity, alignment: .leading)
    }

    private var calendarHeader: some View {
        VStack(spacing: 11) {
            HStack(spacing: 4) {
                Button {
                    if case .calendarPanel = activeSheet {
                        calendarDisplay = .month
                    } else {
                        activeSheet = .calendar
                    }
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
                periodButton("chevron.left", direction: -1)
                periodButton("chevron.right", direction: 1)
            }
            .padding(.trailing, -7)
            Picker("달력 보기", selection: $calendarDisplay) {
                Text("주간").tag(CalendarDisplay.week)
                Text("월간").tag(CalendarDisplay.month)
            }
            .pickerStyle(.segmented)
            .labelsHidden()
            if calendarDisplay == .week {
                HStack(spacing: 4) {
                    ForEach(DaymarkDate.week(containing: selected), id: \.self) { date in dayCell(date) }
                }
            } else {
                LazyVGrid(columns: Array(repeating: GridItem(.flexible(), spacing: 4), count: 7), spacing: 3) {
                    ForEach(["월", "화", "수", "목", "금", "토", "일"], id: \.self) {
                        Text($0).font(.caption).foregroundStyle(palette.soft).accessibilityHidden(true)
                    }
                    ForEach(DaymarkDate.monthGrid(containing: selected), id: \.self) { date in
                        dayCell(date, monthly: true)
                    }
                }
            }
        }
        .frame(maxWidth: 580)
        .frame(maxWidth: .infinity)
    }

    private func periodButton(_ systemImage: String, direction: Int) -> some View {
        let period = calendarDisplay == .week ? "주" : "달"
        let label = direction < 0 ? "이전 \(period)" : "다음 \(period)"
        return Button {
            if calendarDisplay == .week {
                selected = DaymarkDate.offset(selected, by: direction * 7)
            } else if let date = DaymarkDate.calendar.date(byAdding: .month, value: direction, to: selected) {
                selected = DaymarkDate.day(date)
            }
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

    private func holidayName(_ date: Date) -> String? {
        holidays[DaymarkDate.label(date, format: "yyyy-MM-dd")]
    }

    private func dayCell(_ date: Date, monthly: Bool = false) -> some View {
        let holiday = holidayName(date)
        let current = selected == date
        let dayTasks = store.tasks.filter { $0.date == date && showsCategory($0.categoryID) }
        let dayRoutines = store.routineOccurrences(on: date).filter {
            $0.status != .skipped && showsCategory($0.routine.draft.categoryID)
        }
        let remaining = dayTasks.filter { !$0.isComplete }.count + dayRoutines.filter { $0.status != .completed }.count
        let categoryIDs = Set(dayTasks.map(\.categoryID) + dayRoutines.map { $0.routine.draft.categoryID })
        let markers = store.categories.filter { categoryIDs.contains($0.id) }.prefix(3)
        let outside = monthly && !DaymarkDate.calendar.isDate(date, equalTo: selected, toGranularity: .month)
        return Button {
            selected = date
            showingAll = false
            if case .calendarPanel = activeSheet { activeSheet = nil }
        } label: {
            VStack(spacing: monthly ? 3 : 4) {
                if !monthly {
                    Text(DaymarkDate.label(date, format: "E"))
                        .font(.caption.weight(date == today ? .bold : .medium))
                        .foregroundStyle(current ? palette.onTint : palette.soft)
                }
                Text(DaymarkDate.label(date, format: "d"))
                    .font(.subheadline.weight(holiday == nil ? .semibold : .bold))
                    .monospacedDigit()
                    .foregroundStyle(holiday != nil ? (current ? palette.selectedHoliday : palette.holiday)
                        : (current ? palette.onTint : (outside ? palette.soft : palette.ink)))
                Group {
                    if remaining > 0 {
                        Text(remaining, format: .number).monospacedDigit()
                    } else if !categoryIDs.isEmpty {
                        Image(systemName: "checkmark")
                    } else {
                        Text(" ").accessibilityHidden(true)
                    }
                }
                .font(.caption2.weight(.semibold))
                .foregroundStyle(current ? palette.onTint : palette.soft)
                HStack(spacing: 3) {
                    ForEach(markers) { category in
                        Circle().fill(current ? palette.onTint : palette.category(category.color)).frame(width: 4, height: 4)
                    }
                }
                .frame(height: 4)
            }
            .frame(maxWidth: .infinity, minHeight: monthly ? 49 : 58)
            .background(current ? palette.tint : (date == today ? palette.field : .clear), in: RoundedRectangle(cornerRadius: 9))
            .contentShape(Rectangle())
        }
        .buttonStyle(.plain)
        .help(holiday ?? DaymarkDate.label(date, format: "M월 d일 EEEE"))
        .accessibilityLabel(DaymarkDate.label(date, format: "M월 d일 EEEE") + (holiday.map { ", " + $0 } ?? ""))
        .accessibilityValue("할 일 \(dayTasks.count)개, 고정 일정 \(dayRoutines.count)개, 남은 할 일 \(remaining)개")
        .accessibilityAddTraits(current ? .isSelected : [])
    }

    private func categoryChip(_ category: DaymarkCategory?) -> some View {
        let isSelected = categoryFilter == category?.id
        let id = category?.id
        let count = store.tasks.filter { (showingAll || $0.date == selected) && (id == nil || $0.categoryID == id) }.count
        let routines = showingAll ? 0 : store.routineOccurrences(on: selected).filter {
            $0.status != .skipped && (id == nil || $0.routine.draft.categoryID == id)
        }.count
        return Button {
            categoryFilter = category?.id
            if case .calendarPanel = activeSheet { activeSheet = nil }
        } label: {
            HStack(spacing: 6) {
                if let category {
                    Circle().fill(palette.category(category.color)).frame(width: 7, height: 7)
                        .accessibilityHidden(true)
                }
                Text(category?.title ?? "전체 할 일").lineLimit(1)
                Spacer(minLength: 4)
                Text(count + routines, format: .number)
                    .monospacedDigit()
                    .foregroundStyle(palette.soft)
            }
            .font(.subheadline.weight(isSelected ? .semibold : .regular))
            .padding(.horizontal, 10)
            .frame(minHeight: 44)
            .background(isSelected ? palette.field : .clear, in: RoundedRectangle(cornerRadius: 6))
            .contentShape(Rectangle())
        }
        .buttonStyle(.plain)
        .accessibilityAddTraits(isSelected ? .isSelected : [])
    }

    private var taskHeader: some View {
        let name = showingAll ? nil : holidayName(selected)
        let title = showingAll ? "전체 할 일" : DaymarkDate.label(selected, format: "M월 d일 EEEE")
        let heading = Text(title).font(.largeTitle.bold())
        let actions = HStack(spacing: 6) {
            themeButton
            if !showingAll { taskListMenu }
        }
        let year = Text(DaymarkDate.label(selected, format: "yyyy년"))
            .font(.subheadline).foregroundStyle(palette.soft)
        return ViewThatFits(in: .horizontal) {
            HStack(spacing: 10) {
                VStack(alignment: .leading, spacing: 4) {
                    if !showingAll { year }
                    HStack(alignment: .firstTextBaseline, spacing: 10) {
                        heading
                        if let name { Text(name).font(.title2.bold()).foregroundStyle(palette.holiday) }
                    }
                    .fixedSize(horizontal: true, vertical: false)
                    .accessibilityAddTraits(.isHeader)
                }
                Spacer(minLength: 0)
                actions
            }
            VStack(alignment: .leading, spacing: 4) {
                HStack { if !showingAll { year }; Spacer(); actions }
                if let name {
                    ViewThatFits(in: .horizontal) {
                        HStack(alignment: .firstTextBaseline, spacing: 8) {
                            Text(title).font(.title.bold())
                            Text(name).font(.title3.bold()).foregroundStyle(palette.holiday)
                        }.fixedSize(horizontal: true, vertical: false)
                        VStack(alignment: .leading, spacing: 4) {
                            Text(title).font(.title.bold())
                            Text(name).font(.title3.bold()).foregroundStyle(palette.holiday)
                        }
                    }.accessibilityAddTraits(.isHeader)
                } else { heading.accessibilityAddTraits(.isHeader) }
            }
        }
    }

    private var themeButton: some View {
        let dark = scheme == .dark
        let label = dark ? "라이트 모드로 전환" : "다크 모드로 전환"
        return Button { appearance = dark ? .light : .dark } label: {
            Image(systemName: dark ? "sun.max" : "moon")
                .frame(width: rowControlSize, height: rowControlSize)
                .contentShape(Rectangle())
        }
        .buttonStyle(.plain)
        .accessibilityLabel(label)
        .help(label)
    }

    private var taskListMenu: some View {
        Button { activeSheet = .moveDay(selected) } label: {
            Image(systemName: "list.bullet")
                .frame(minWidth: 44, minHeight: 44)
                .contentShape(Rectangle())
        }
        .buttonStyle(.plain)
        .accessibilityLabel("목록 메뉴")
    }

    private func routineRow(_ occurrence: RoutineOccurrence) -> some View {
        let plan = occurrence.routine.draft
        let category = store.categories.first { $0.id == plan.categoryID }
        let suggestion = plan.manualAdd && occurrence.status == nil
        let completed = occurrence.status == .completed
        let skipped = occurrence.status == .skipped
        return HStack(spacing: rowColumnSpacing) {
            if suggestion {
                RoundedRectangle(cornerRadius: 5).fill(palette.rule).frame(width: 18, height: 18)
                    .frame(width: rowControlSize, height: rowControlSize).accessibilityHidden(true)
            } else {
                Button {
                    Task { await store.setRoutineStatus(completed ? (plan.manualAdd ? .added : nil) : .completed, occurrence: occurrence) }
                } label: {
                    Image(systemName: completed ? "checkmark.circle.fill" : "circle")
                        .foregroundStyle(category.map { palette.category($0.color) } ?? palette.tint)
                        .frame(width: rowControlSize, height: rowControlSize).contentShape(Rectangle())
                }
                .buttonStyle(.plain)
                .disabled(skipped || store.isSaving)
                .accessibilityLabel(completed ? "\(plan.title) 완료 취소" : "\(plan.title) 완료")
            }
            Button { activeSheet = .routine(occurrence.routine) } label: {
                VStack(alignment: .leading, spacing: 4) {
                    Text(suggestion ? [plan.title, plan.time].compactMap { $0 }.joined(separator: " ") : plan.title)
                        .strikethrough(completed || skipped)
                    if !suggestion, let detail = skipped ? "건너뜀" : plan.time {
                        Text(detail).font(.caption).foregroundStyle(palette.soft)
                    }
                }
                .frame(maxWidth: .infinity, minHeight: 44, alignment: .leading).contentShape(Rectangle())
            }
            .buttonStyle(.plain)
            if suggestion {
                Button {
                    Task { await store.setRoutineStatus(.added, occurrence: occurrence) }
                } label: {
                    Image(systemName: "plus").frame(width: rowControlSize, height: rowControlSize).contentShape(Rectangle())
                }
                .buttonStyle(.plain)
                .disabled(store.isSaving)
                .accessibilityLabel("\(plan.title) 추가")
            } else if occurrence.routine.occurs(on: occurrence.date) || skipped {
                Menu {
                    Button(skipped ? "이날 다시 표시" : plan.manualAdd ? "추가 취소" : "이날 건너뛰기") {
                        Task { await store.setRoutineStatus(skipped || plan.manualAdd ? nil : .skipped, occurrence: occurrence) }
                    }
                } label: {
                    Image(systemName: "ellipsis").frame(width: rowControlSize, height: rowControlSize).contentShape(Rectangle())
                }
                .menuStyle(.borderlessButton)
                #if os(macOS)
                .menuIndicator(.hidden).fixedSize()
                #endif
                .disabled(store.isSaving)
                .accessibilityLabel("\(plan.title) 일정 옵션")
            }
        }
        .foregroundStyle(suggestion ? palette.soft : palette.ink)
        .overlay(alignment: .bottom) { rowDivider }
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

    private func taskGroups(_ tasks: [DaymarkTask], dayList: Bool = false) -> some View {
        let routineEntries = dayList ? store.routineOccurrences(on: selected, includingSuggestions: true) : []
        return VStack(alignment: .leading, spacing: 15) {
            ForEach(store.categories) { category in
                let rows = tasks.filter { $0.categoryID == category.id }
                let routines = routineEntries.filter { $0.routine.draft.categoryID == category.id }
                let count = rows.count + routines.count {
                    $0.status != .skipped && (!$0.routine.draft.manualAdd || $0.status != nil)
                }
                if dayList ? showsCategory(category.id) : !rows.isEmpty {
                    VStack(alignment: .leading, spacing: 1) {
                        if dayList, store.categories.count > 1 {
                            categoryHeading(category, count: count, canAdd: true)
                                .dropDestination(for: String.self) { items, point in
                                    draggedTaskID = nil
                                    let source = dateTasks.first { "task:\($0.id)" == items.first }
                                    let anchor = rows.first { $0.isComplete == source?.isComplete }
                                    return drop(items, category: category, anchor: anchor, before: point.y < 22)
                                } isTargeted: { highlight(category.id, $0) }
                                .background(dropTargetID == category.id ? palette.field : .clear,
                                            in: RoundedRectangle(cornerRadius: 7))
                                .padding(.bottom, 3)
                        } else {
                            categoryHeading(category, count: count, canAdd: dayList)
                                .padding(.bottom, 3)
                        }
                        if !collapsedCategories.contains(category.id) {
                            taskRows(rows.filter { !$0.isComplete }, category: category, dayList: dayList)
                            if dayList && inlineCategoryID == category.id { inlineEntry(category) }
                            ForEach(routines.filter { $0.status != .completed }) { routineRow($0) }
                            taskRows(rows.filter(\.isComplete), category: category, dayList: dayList)
                            ForEach(routines.filter { $0.status == .completed }) { routineRow($0) }
                        }
                    }
                }
            }
        }
    }

    @ViewBuilder
    private func taskRows(_ rows: [DaymarkTask], category: DaymarkCategory, dayList: Bool) -> some View {
        ForEach(rows) { task in
            if dayList && (store.taskLayoutAvailable && rows.count > 1 || store.categories.count > 1) {
                reorderableTaskRow(task, category: category, rows: rows)
            } else {
                taskRow(task, category: category)
            }
        }
        if let target = dropTargetID, let dragged = draggedTaskID,
           rows.contains(where: { $0.id == target }),
           dateTasks.contains(where: { $0.id == dragged && $0.categoryID != category.id }) {
            Color.clear.frame(height: taskRowHeights[dragged] ?? 44).accessibilityHidden(true)
        }
    }

    private func categoryHeading(_ category: DaymarkCategory, count: Int, canAdd: Bool) -> some View {
        let collapsed = collapsedCategories.contains(category.id)
        let heading = Button {
                if collapsed { collapsedCategories.remove(category.id) }
                else { collapsedCategories.insert(category.id) }
            } label: {
                HStack(spacing: 7) {
                    Circle().fill(palette.category(category.color)).frame(width: 7, height: 7)
                        .accessibilityHidden(true)
                    Text(category.title).font(.subheadline.weight(.semibold))
                    Text("\(count)").font(.caption).foregroundStyle(palette.soft)
                    Image(systemName: collapsed ? "chevron.right" : "chevron.down")
                        .font(.caption2.weight(.semibold)).foregroundStyle(palette.soft)
                    Spacer(minLength: 0)
                }
                .frame(minHeight: 44).contentShape(Rectangle())
            }
            .buttonStyle(.plain)
            .accessibilityValue(collapsed ? "접힘" : "펼침")
        return HStack(spacing: 0) {
            heading
            if canAdd, store.taskLayoutAvailable, count > 1 {
                Button { sortingCategoryID = category.id } label: {
                    Image(systemName: "arrow.up.arrow.down")
                        .frame(width: rowControlSize, height: rowControlSize)
                        .contentShape(Rectangle())
                }
                .buttonStyle(.plain)
                .accessibilityLabel("\(category.title) 정렬")
                .popover(isPresented: Binding(
                    get: { sortingCategoryID == category.id },
                    set: { if !$0 && sortingCategoryID == category.id { sortingCategoryID = nil } }
                )) {
                    VStack(alignment: .leading, spacing: 6) {
                        Button("이름순") { sortingCategoryID = nil; sortTasks(in: category, byName: true) }
                        Button("미완료 우선") { sortingCategoryID = nil; sortTasks(in: category, byName: false) }
                    }
                    .padding(14)
                }
            }
            if canAdd {
                Button {
                    inlineFocused = false
                    if inlineCategoryID != category.id { inlineTitle = "" }
                    collapsedCategories.remove(category.id)
                    inlineCategoryID = category.id
                    Task { @MainActor in
                        await Task.yield()
                        inlineFocused = true
                    }
                } label: {
                    Image(systemName: "plus").frame(width: 44, height: 44).contentShape(Rectangle())
                }
                .buttonStyle(.plain)
                .accessibilityLabel("\(category.title)에 할 일 추가")
            }
        }
    }

    private func sortTasks(in category: DaymarkCategory, byName: Bool) {
        let rows = dateTasks.filter { $0.categoryID == category.id }
        let ordered = byName ? rows.sorted { $0.title.localizedStandardCompare($1.title) == .orderedAscending }
            : rows.filter { !$0.isComplete } + rows.filter(\.isComplete)
        let day = selected
        Task { _ = await store.listAction("sort", tasks: ordered, source: day, category: category) }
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

    private func clearInlineEntry() {
        inlineFocused = false
        inlineCategoryID = nil
        inlineTitle = ""
        inlineFrame = .null
    }

    private func inlineEntry(_ category: DaymarkCategory) -> some View {
        HStack(spacing: 7) {
            TextField("할 일 입력", text: $inlineTitle)
                .textFieldStyle(.plain)
                .focused($inlineFocused)
                .submitLabel(.done)
                .frame(minHeight: 44)
                .overlay(alignment: .bottom) { Rectangle().fill(palette.category(category.color)).frame(height: 1) }
                .onSubmit { saveInlineEntry(category) }
                .accessibilityLabel("\(category.title) 할 일 입력")
            Button("추가") { saveInlineEntry(category) }
                .disabled(store.isSaving || inlineTitle.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty)
                .buttonStyle(.bordered)
            Button(action: clearInlineEntry) {
                Image(systemName: "xmark").frame(width: 40, height: 44).contentShape(Rectangle())
            }
            .buttonStyle(.plain)
            .accessibilityLabel("입력 닫기")
        }
        .padding(.leading, rowControlSize + rowColumnSpacing)
        .onGeometryChange(for: CGRect.self) { $0.frame(in: .named("planner")) } action: { inlineFrame = $0 }
        .accessibilityElement(children: .contain)
    }

    private func saveInlineEntry(_ category: DaymarkCategory) {
        let title = inlineTitle.trimmingCharacters(in: .whitespacesAndNewlines)
        guard !title.isEmpty, !store.isSaving else { return }
        let day = selected
        let draft = TaskDraft(title: title, date: day, categoryID: category.id)
        Task {
            if await store.save(draft), selected == day, inlineCategoryID == category.id,
               inlineTitle.trimmingCharacters(in: .whitespacesAndNewlines) == title {
                inlineTitle = ""
                inlineFocused = true
            }
        }
    }

    private func highlight(_ id: String, _ targeted: Bool) {
        if targeted { dropTargetID = id }
        else if dropTargetID == id { dropTargetID = nil }
    }

    private func drop(_ items: [String], category: DaymarkCategory, anchor: DaymarkTask? = nil, before: Bool) -> Bool {
        guard !store.isSaving, items.count == 1, let payload = items.first else { return false }
        guard let source = dateTasks.first(where: { "task:\($0.id)" == payload }) else { return false }
        if source.categoryID != category.id {
            clearInlineEntry()
            Task { await store.moveTaskCategory(source, to: category, anchor: anchor, before: before) }
            return true
        }
        guard store.taskLayoutAvailable, let anchor, anchor.id != source.id,
              anchor.isComplete == source.isComplete else { return false }
        clearInlineEntry()
        Task { await store.reorderTask(source, relativeTo: anchor, before: before) }
        return true
    }

    private func dragPreview(_ title: String, color: CategoryColor) -> some View {
        HStack(spacing: 10) {
            Circle().fill(palette.category(color)).frame(width: 8, height: 8)
            Text(title).lineLimit(2)
        }
        .frame(minWidth: 210, maxWidth: 380, minHeight: 28, alignment: .leading)
        .padding(.horizontal, 16)
        .padding(.vertical, 10)
        .foregroundStyle(palette.ink)
        .background(palette.indexPage, in: RoundedRectangle(cornerRadius: 12))
        .shadow(color: .black.opacity(0.2), radius: 8, y: 4)
    }

    private func reorderableTaskRow(_ task: DaymarkTask, category: DaymarkCategory, rows: [DaymarkTask]) -> some View {
        let index = rows.firstIndex { $0.id == task.id } ?? 0
        let source = rows.firstIndex { $0.id == draggedTaskID }
        let destination = rows.firstIndex { $0.id == dropTargetID }
        var shift: CGFloat = 0
        if store.taskLayoutAvailable, let source, let destination, let draggedTaskID {
            let step = (taskRowHeights[draggedTaskID] ?? 44) + 1
            if source < index, index <= destination { shift = -step }
            if destination <= index, index < source { shift = step }
        }
        let crossCategory = source == nil && draggedTaskID != nil && destination != nil
        if crossCategory, let destination, index >= destination, let draggedTaskID {
            shift = (taskRowHeights[draggedTaskID] ?? 44) + 1
        }
        let leavesSlot = source == index && destination != nil && destination != source
        return ZStack(alignment: .topLeading) {
            taskRow(task, category: category, peers: store.taskLayoutAvailable ? rows : [], draggable: true)
                .offset(y: shift)
                .opacity(leavesSlot ? 0 : 1)
            if dropTargetID == task.id && !leavesSlot {
                if shift != 0 {
                    RoundedRectangle(cornerRadius: 7)
                        .strokeBorder(palette.tint, style: StrokeStyle(lineWidth: 1, dash: [5, 4]))
                        .allowsHitTesting(false)
                } else {
                    RoundedRectangle(cornerRadius: 7)
                        .fill(palette.tint.opacity(0.14))
                        .allowsHitTesting(false)
                }
            }
        }
        .animation(reduceMotion ? nil : .easeOut(duration: 0.15), value: shift)
        .onGeometryChange(for: CGFloat.self) { $0.size.height } action: { taskRowHeights[task.id] = $0 }
        .contentShape(Rectangle())
        .dropDestination(for: String.self) { items, _ in
            draggedTaskID = nil
            let movedUp = items.first.flatMap { payload in rows.firstIndex { "task:\($0.id)" == payload } }
                .map { $0 > index }
            return drop(items, category: category, anchor: task, before: movedUp ?? true)
        } isTargeted: { targeted in
            let dragged = dateTasks.first { $0.id == draggedTaskID }
            let sameCategory = dragged?.categoryID == category.id
            highlight(task.id, targeted && (!sameCategory || dragged?.isComplete == task.isComplete))
        }
    }

    private var rowDivider: some View { Rectangle().fill(palette.rule).frame(height: 1) }

    private func taskRow(_ task: DaymarkTask, category: DaymarkCategory, peers: [DaymarkTask] = [], draggable: Bool = false) -> some View {
        HStack(spacing: rowColumnSpacing) {
            Button {
                Task { await store.setComplete(!task.isComplete, task: task) }
            } label: {
                Image(systemName: task.isComplete ? "checkmark.circle.fill" : "circle")
                    .font(.body.weight(.medium))
                    .foregroundStyle(palette.category(category.color))
                    .frame(width: rowControlSize, height: rowControlSize)
                    .contentShape(Rectangle())
            }
            .buttonStyle(.plain)
            .disabled(store.isSaving)
            .accessibilityLabel(task.isComplete ? "\(task.title) 완료 취소" : "\(task.title) 완료")

            let title = taskTitleButton(task, draggable: draggable)
            if draggable {
                #if os(macOS)
                title.onDrag {
                    guard CGEventSource.secondsSinceLastEventType(.combinedSessionState, eventType: .leftMouseDown) >= 1 else {
                        return NSItemProvider()
                    }
                    draggedTaskID = task.id
                    return NSItemProvider(object: "task:\(task.id)" as NSString)
                } preview: { dragPreview(task.title, color: category.color) }
                #else
                title.simultaneousGesture(
                    LongPressGesture(minimumDuration: 1, maximumDistance: 8)
                        .sequenced(before: DragGesture(minimumDistance: 0))
                        .updating($heldTaskID) { phase, held, _ in
                            if case .second(true, _) = phase { held = task.id }
                        }
                ).onDrag {
                    guard heldTaskID == task.id else { return NSItemProvider() }
                    draggedTaskID = task.id
                    return NSItemProvider(object: "task:\(task.id)" as NSString)
                } preview: { dragPreview(task.title, color: category.color) }
                #endif
            } else { title }

            Button { taskOptionsID = task.id } label: {
                Image(systemName: "ellipsis")
                    .frame(width: rowControlSize, height: rowControlSize)
                    .contentShape(Rectangle())
            }
            .buttonStyle(.plain)
            .disabled(store.isSaving)
            .focusEffectDisabled()
            .focused($focusedTaskActionID, equals: task.id)
            .overlay {
                RoundedRectangle(cornerRadius: 8)
                    .strokeBorder(focusedTaskActionID == task.id ? palette.tint : .clear, lineWidth: 1.5)
                    .allowsHitTesting(false)
            }
            .accessibilityLabel("\(task.title) 더보기")
            .help("더보기")
            #if os(macOS)
            .opacity(hoveredTaskID == task.id || focusedTaskActionID == task.id || taskOptionsID == task.id ? 1 : 0)
            #endif
            .popover(isPresented: Binding(
                get: { taskOptionsID == task.id },
                set: { if !$0 && taskOptionsID == task.id { taskOptionsID = nil } }
            )) {
                ScrollView {
                    VStack(alignment: .leading, spacing: 10) {
                        Text(task.title).font(.headline).lineLimit(2)
                        Text(task.date.map { DaymarkDate.label($0, format: "yyyy년 M월 d일") } ?? "날짜 미정")
                            .font(.caption).foregroundStyle(.secondary)
                        Divider()
                        taskActions(task, peers: peers)
                            .buttonStyle(.bordered)
                            .controlSize(.large)
                        Button("닫기", role: .cancel) { taskOptionsID = nil }
                    }
                    .frame(maxWidth: .infinity, alignment: .leading)
                    .padding()
                }
                .frame(width: 280, height: 380)
                .presentationCompactAdaptation(.popover)
            }
        }
        .font(.body)
        .frame(maxWidth: .infinity, alignment: .leading)
        .background(hoveredTaskID == task.id ? palette.field.opacity(0.4) : .clear,
                    in: RoundedRectangle(cornerRadius: 7))
        .contentShape(Rectangle())
        .onHover { hovered in
            if hovered { hoveredTaskID = task.id }
            else if hoveredTaskID == task.id { hoveredTaskID = nil }
        }
        .overlay(alignment: .bottom) { rowDivider }
    }

    private func taskTitleButton(_ task: DaymarkTask, draggable: Bool) -> some View {
        Button {
            taskOptionsID = task.id
        } label: {
            HStack(spacing: 7) {
                VStack(alignment: .leading, spacing: 4) {
                    Text(task.title)
                        .strikethrough(task.isComplete)
                        .foregroundStyle(task.isComplete ? palette.soft : palette.ink)
                        .multilineTextAlignment(.leading)
                    if !task.notes.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty {
                        Text(task.notes)
                            .font(.caption)
                            .foregroundStyle(palette.soft)
                            .multilineTextAlignment(.leading)
                            .lineLimit(2)
                    }
                    if let date = task.date, showingAll || date != selected {
                        Text(DaymarkDate.label(date, format: "M월 d일"))
                            .font(.caption2)
                            .foregroundStyle(palette.soft)
                    }
                }
                Spacer(minLength: 0)
                if task.repeats != .never || task.hasOtherRepeat {
                    Image(systemName: "repeat").font(.caption)
                        .foregroundStyle(palette.soft)
                        .accessibilityLabel(task.hasOtherRepeat ? "사용자 설정 반복" : task.repeats.title)
                }
            }
            .frame(maxWidth: .infinity, minHeight: 44, alignment: .leading)
            .contentShape(Rectangle())
        }
        .buttonStyle(.plain)
        .disabled(store.isSaving)
        .accessibilityHint(draggable ? "누르면 메뉴가 열리고, 1초간 누른 뒤 끌면 순서를 바꿉니다" : "할 일 메뉴 열기")
    }

    @ViewBuilder private func taskActions(_ task: DaymarkTask, peers: [DaymarkTask]) -> some View {
        if task.date != today {
            Button("오늘로 옮기기") { taskOptionsID = nil; Task { await store.move(task, to: today) } }
        }
        let tomorrow = DaymarkDate.offset(today, by: 1)
        if task.date != tomorrow {
            Button("내일로 옮기기") { taskOptionsID = nil; Task { await store.move(task, to: tomorrow) } }
        }
        Button("다른 날짜로 옮기기") { taskOptionsID = nil; activeSheet = .reschedule(task) }
        if let index = peers.firstIndex(where: { $0.id == task.id }) {
            if index > 0 {
                Button("위로 옮기기") { taskOptionsID = nil; Task { await store.reorderTask(task, relativeTo: peers[index - 1], before: true) } }
            }
            if index + 1 < peers.count {
                Button("아래로 옮기기") { taskOptionsID = nil; Task { await store.reorderTask(task, relativeTo: peers[index + 1], before: false) } }
            }
        }
        Button("할 일 수정") { taskOptionsID = nil; activeSheet = .task(task) }
        Button("삭제", role: .destructive) { taskOptionsID = nil; activeSheet = .deleteTask(task) }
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
    case deleteTask(DaymarkTask)
    case reschedule(DaymarkTask)
    case moveDay(Date)
    case overdue
    case routine(DaymarkRoutine)
    case category, categories, calendar, calendarPanel, routines, history, social, memo
    #if os(iOS)
    case settings
    #endif

    var id: String {
        switch self {
        case let .deleteTask(task): "delete-task-\(task.id)"
        case let .task(task): "task-\(task?.id ?? "new")"
        case let .reschedule(task): "reschedule-\(task.id)"
        case let .routine(routine): "routine-\(routine.id)"
        case .category: "category"
        case .memo: "memo"
        case .categories: "categories"
        case .calendar: "calendar"
        case .calendarPanel: "calendar-panel"
        case .routines: "routines"
        case .history: "history"
        case let .moveDay(date): "move-day-\(CloudDate.key(date))"
        case .overdue: "overdue"
        case .social: "social"
        #if os(iOS)
        case .settings: "settings"
        #endif
        }
    }
}

private enum CalendarDisplay: String { case week, month }

private struct ReleaseNotice: ViewModifier {
    private struct Release: Decodable {
        let version: String
        let changes: [String]
    }

    let enabled: Bool
    @Environment(\.scenePhase) private var phase
    @AppStorage("seenReleaseNotes") private var seen = ""
    @AppStorage("lastUpdateOffer") private var offered = ""
    @State private var notice: Release?
    @State private var checkedAt = Date.distantPast
    private let installed = Bundle.main.object(forInfoDictionaryKey: "CFBundleShortVersionString") as? String ?? ""

    func body(content: Content) -> some View {
        content
            .task(id: enabled && phase == .active) {
                guard enabled, phase == .active, notice == nil, !installed.isEmpty else { return }
                if seen != installed, let url = Bundle.main.url(forResource: "current", withExtension: "json"),
                   let data = try? Data(contentsOf: url),
                   let local = try? JSONDecoder().decode(Release.self, from: data), local.version == installed {
                    notice = local
                    seen = installed
                    return
                }
                guard Date.now.timeIntervalSince(checkedAt) > 3600,
                      let url = URL(string: "https://todobyjong.vercel.app/release/current.json"),
                      let (data, _) = try? await URLSession.shared.data(from: url),
                      !Task.isCancelled,
                      let latest = try? JSONDecoder().decode(Release.self, from: data) else { return }
                checkedAt = .now
                guard latest.version.compare(installed, options: .numeric) == .orderedDescending,
                      offered != latest.version else { return }
                notice = latest
                offered = latest.version
            }
            .alert(notice?.version == installed ? "업데이트 소식" : "업데이트가 있어요",
                   isPresented: Binding(get: { notice != nil }, set: { if !$0 { notice = nil } }),
                   presenting: notice) { _ in
                Button("확인") { notice = nil }
            } message: { release in
                if release.version == installed {
                    Text("todobyjong \(release.version)\n\n" + release.changes.joined(separator: "\n\n"))
                } else {
                    #if os(iOS)
                    Text("todobyjong \(release.version) 버전이 나왔어요. 맥에서 Xcode로 새 버전을 설치해 주세요.")
                    #else
                    Text("todobyjong \(release.version) 버전이 나왔어요. 맥 앱을 최신 빌드로 업데이트해 주세요.")
                    #endif
                }
            }
    }
}
