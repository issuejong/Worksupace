import SwiftUI
import UniformTypeIdentifiers

struct TaskEditor: View {
    let store: ReminderStore
    let task: DaymarkTask?
    @Environment(\.dismiss) private var dismiss
    @State private var draft: TaskDraft
    @State private var date: Date
    @State private var hasDate: Bool

    init(store: ReminderStore, task: DaymarkTask?, date: Date, category: DaymarkCategory) {
        self.store = store
        self.task = task
        let initial = task?.draft ?? TaskDraft(date: date, categoryID: category.id)
        _draft = State(initialValue: initial)
        _date = State(initialValue: initial.date ?? date)
        _hasDate = State(initialValue: initial.date != nil)
    }

    var body: some View {
        EditorPanel(title: task == nil ? "할 일 추가" : "할 일 편집") {
            Form {
                TextField("할 일", text: $draft.title, axis: .vertical)
                    .lineLimit(1...3)
                Picker("카테고리", selection: $draft.categoryID) {
                    ForEach(store.categories) { category in
                        Text(category.title).tag(category.id)
                    }
                }
                Toggle("날짜 지정", isOn: $hasDate)
                if hasDate {
                    DatePicker("날짜", selection: $date, displayedComponents: .date)
                        .environment(\.locale, Locale(identifier: "ko_KR"))
                    Picker("반복", selection: $draft.repeats) {
                        ForEach(DaymarkRepeat.allCases) {
                            Text($0 == .never && task?.hasOtherRepeat == true ? "기존 반복 유지" : $0.title).tag($0)
                        }
                    }
                }
                TextField("메모", text: $draft.notes, axis: .vertical)
                    .lineLimit(2...5)
            }
            .formStyle(.grouped)
        } actions: {
            Button("취소", role: .cancel) { dismiss() }
                .keyboardShortcut(.cancelAction)
            Button("저장") {
                draft.date = hasDate ? DaymarkDate.day(date) : nil
                Task { if await store.save(draft, editing: task) { dismiss() } }
            }
            .disabled(store.isSaving || draft.title.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty)
            .buttonStyle(.borderedProminent)
            .keyboardShortcut(.defaultAction)
        }
    }
}

struct CategoryEditor: View {
    let store: ReminderStore
    let category: DaymarkCategory?
    @Environment(\.dismiss) private var dismiss
    @Environment(\.colorScheme) private var scheme
    @State private var title: String
    @State private var color: CategoryColor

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
                Picker("색상", selection: $color) {
                    ForEach(CategoryColor.allCases) { color in
                        Label(color.title, systemImage: "circle.fill")
                            .foregroundStyle(DeskPalette(scheme: scheme).category(color))
                            .tag(color)
                    }
                }
            }
            .formStyle(.grouped)
        } actions: {
            Button("취소", role: .cancel) { dismiss() }
                .keyboardShortcut(.cancelAction)
            Button(category == nil ? "추가" : "저장") { Task { await save() } }
                .disabled(store.isSaving || title.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty || title.count > 80)
                .buttonStyle(.borderedProminent)
                .keyboardShortcut(.defaultAction)
        }
    }

    private func save() async {
        let saved: Bool
        if let category { saved = await store.editCategory(category, name: title, color: color) }
        else { saved = await store.addCategory(title, color: color) }
        if saved { dismiss() }
    }
}

struct DeskSettings: View {
    let store: ReminderStore
    @Environment(\.dismiss) private var dismiss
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

    private struct CategorySelection: Identifiable {
        let category: DaymarkCategory?
        var id: String { category?.id ?? "new" }
    }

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
                TextField("아이디", text: $identifier)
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
            }
            if store.cloudSite != nil {
                Button("웹 연결 해제") { Task { await store.disconnectCloud() } }
                    .disabled(store.isConnecting || store.isSaving || store.isImporting)
            }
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
