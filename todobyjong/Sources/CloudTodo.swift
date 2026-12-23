import Foundation
import Security

struct CloudCategory: Codable {
    var id: String? = nil
    let title: String
    let color: String

    var category: DaymarkCategory? {
        guard let id else { return nil }
        return DaymarkCategory(id: id, title: title, color: CategoryColor(rawValue: color) ?? .pine)
    }
}

struct CloudTask: Codable {
    var id: String? = nil
    var category_id: String? = nil
    var category: String? = nil
    var title: String? = nil
    var notes: String? = nil
    var due_date: String? = nil
    var is_complete: Bool? = nil
    var repeat_rule: String? = nil
    var created_at: String? = nil

    var task: DaymarkTask? {
        guard let id, let category_id, let title else { return nil }
        return DaymarkTask(
            id: id, categoryID: category_id, title: title, notes: notes ?? "",
            date: due_date.flatMap(CloudDate.day), isComplete: is_complete ?? false,
            repeats: DaymarkRepeat(rawValue: repeat_rule ?? "") ?? .never, hasOtherRepeat: false,
            created: created_at.flatMap(CloudDate.timestamp) ?? .distantPast
        )
    }
}

struct CloudSnapshot: Decodable {
    let categories: [CloudCategory]
    let tasks: [CloudTask]
    let reminders_imported: Bool
    let task_layout_version: Int?
    let routines: [CloudRoutine]?
    let routine_days: [CloudRoutineDay]?
}

struct CloudRoutine: Codable {
    let id: String
    let category_id: String
    let title: String
    let notes: String
    let start_on: String
    let end_on: String?
    let time_of_day: String?
    let manual_add: Bool?
    let frequency: RoutineFrequency
    let every: Int
    let weekdays: Int
    let month_day: Int?

    init(id: String, draft: RoutineDraft) {
        self.id = id
        category_id = draft.categoryID
        title = draft.title.trimmingCharacters(in: .whitespacesAndNewlines)
        notes = draft.notes
        start_on = CloudDate.key(draft.start)
        end_on = draft.end.map(CloudDate.key)
        time_of_day = draft.time
        frequency = draft.frequency
        manual_add = draft.manualAdd
        every = draft.every
        weekdays = frequency == .weekly ? draft.weekdays : 0
        month_day = frequency == .monthly ? draft.monthDay : nil
    }

    var routine: DaymarkRoutine? {
        guard let start = CloudDate.day(start_on) else { return nil }
        var draft = RoutineDraft(categoryID: category_id, start: start)
        draft.title = title
        draft.notes = notes
        draft.end = end_on.flatMap(CloudDate.day)
        draft.time = time_of_day.map { String($0.prefix(5)) }
        draft.frequency = frequency
        draft.manualAdd = manual_add ?? false
        draft.every = every
        if frequency == .weekly { draft.weekdays = weekdays }
        if let month_day { draft.monthDay = month_day }
        return draft.isValid ? DaymarkRoutine(id: id, draft: draft) : nil
    }
}

struct CloudRoutineDay: Decodable {
    let routine_id: String
    let scheduled_on: String
    let status: RoutineStatus
}

struct CloudImport: Encodable {
    var categories: [CloudCategory] = []
    let tasks: [CloudTask]
}

struct CloudImportResult: Decodable {
    let added: Int
    let skipped: Int
}

enum CloudDate {
    static func key(_ date: Date) -> String {
        let fields = DaymarkDate.calendar.dateComponents([.year, .month, .day], from: date)
        return String(format: "%04d-%02d-%02d", fields.year ?? 0, fields.month ?? 0, fields.day ?? 0)
    }

    static func day(_ key: String) -> Date? {
        let fields = key.split(separator: "-").compactMap { Int($0) }
        guard fields.count == 3 else { return nil }
        return DaymarkDate.calendar.date(from: DateComponents(year: fields[0], month: fields[1], day: fields[2]))
    }

    static func timestamp(_ encoded: String) -> Date? {
        let fractional = Date.ISO8601FormatStyle(includingFractionalSeconds: true)
        return (try? fractional.parse(encoded)) ?? (try? Date.ISO8601FormatStyle().parse(encoded))
    }
}

struct PinnedMemo: Decodable {
    let body: String
    let revision: Int
    let saved: Bool?
}

@MainActor
final class CloudTodoClient {
    enum CloudError: LocalizedError {
        case invalidAddress, unavailable, invalidLogin, loginLimited, expired, duplicateCategory, ownerOnly, requestFailed

        var errorDescription: String? {
            switch self {
            case .invalidAddress: "todobyjong 웹 주소를 https://부터 입력해 주세요."
            case .unavailable: "동기화 서버를 연결할 수 없어요. 웹 주소와 인터넷 연결을 확인해 주세요."
            case .invalidLogin: "아이디와 비밀번호를 확인해 주세요."
            case .loginLimited: "로그인 시도가 많아요. 잠시 후 다시 시도해 주세요."
            case .expired: "로그인이 만료됐어요. 설정에서 다시 로그인해 주세요."
            case .duplicateCategory: "같은 이름의 카테고리가 있어요."
            case .ownerOnly: "관리자 승인을 받은 계정으로 로그인해 주세요."
            case .requestFailed: "동기화 작업을 마치지 못했어요. 잠시 후 다시 시도해 주세요."
            }
        }
    }

    private struct Configuration: Decodable {
        let url: URL
        let key: String
    }

    private struct Session: Codable {
        struct User: Codable {
            let id: String?
            let email: String?
        }
        let access_token: String
        let refresh_token: String
        let expires_at: TimeInterval
        let user: User
        var login_id: String?
    }

    private struct HTTPError: Error {
        let status: Int
        let code: String?
    }

    private struct ErrorBody: Decodable { let code: String? }
    private struct Empty: Codable {}
    private struct Change<Payload: Encodable>: Encodable { let kind: String; let payload: Payload }
    private struct ImportRequest: Encodable { let payload: CloudImport; let source: String }

    let site: URL
    private let configuration: Configuration
    private var session: Session?
    private var refreshTask: Task<Session, Error>?

    var accountLabel: String? { session?.login_id ?? session?.user.email }

    private init(site: URL, configuration: Configuration) {
        self.site = site
        self.configuration = configuration
    }

    static func open(_ address: String) async throws -> CloudTodoClient {
        guard let site = URL(string: address.trimmingCharacters(in: .whitespacesAndNewlines)),
              site.scheme == "https", site.host != nil, site.user == nil, site.password == nil,
              site.query == nil, site.fragment == nil, site.path.isEmpty || site.path == "/" else {
            throw CloudError.invalidAddress
        }
        do {
            let request = URLRequest(url: site.appending(path: "api/config"), cachePolicy: .reloadIgnoringLocalCacheData, timeoutInterval: 15)
            let configuration: Configuration = try await decode(request)
            guard configuration.url.absoluteString.range(of: #"^https://[a-z0-9-]+\.supabase\.co$"#,
                                                         options: .regularExpression) != nil,
                  configuration.key.hasPrefix("sb_publishable_") else { throw CloudError.unavailable }
            let client = CloudTodoClient(site: site, configuration: configuration)
            let account = configuration.url.absoluteString
            if let data = try await Task.detached(operation: { try Self.readSession(account) }).value {
                client.session = try? JSONDecoder().decode(Session.self, from: data)
            }
            return client
        } catch {
            throw CloudError.unavailable
        }
    }

    func login(identifier: String, password: String) async throws {
        do {
            let session: Session
            if identifier.contains("@") {
                session = try await token("password", body: ["email": identifier, "password": password])
            } else {
                let body = try JSONEncoder().encode(["identifier": identifier, "password": password])
                session = try await Self.decode(request(site.appending(path: "api/login"), body: body))
            }
            try store(session)
        } catch let error as HTTPError where [400, 401].contains(error.status) {
            throw CloudError.invalidLogin
        } catch let error as HTTPError where error.status == 429 {
            throw CloudError.loginLimited
        } catch {
            throw CloudError.unavailable
        }
    }

    func logout() async {
        if let refreshTask { _ = try? await refreshTask.value }
        if let current = session {
            let url = configuration.url.appending(path: "auth/v1/logout").appending(queryItems: [.init(name: "scope", value: "local")])
            let request = request(url, token: current.access_token)
            _ = try? await URLSession.shared.data(for: request)
        }
        try? store(nil)
    }

    func bootstrap() async throws {
        try await change("bootstrap", Empty())
    }

    func snapshot() async throws -> CloudSnapshot {
        do {
            let data = try await rest(path: "rpc/todo_snapshot_v2", method: "POST", body: Data("{}".utf8))
            return try JSONDecoder().decode(CloudSnapshot.self, from: data)
        } catch let error as HTTPError where error.code == "PGRST202" {
            return try await rpc("todo_snapshot", body: Empty())
        } catch let error as HTTPError where error.code == "42501" {
            throw CloudError.ownerOnly
        }
    }

    func change<Payload: Encodable>(_ kind: String, _ payload: Payload, planner: Bool = false) async throws {
        let _: Empty = try await rpc(planner ? "todo_planner_change" : "todo_change", body: Change(kind: kind, payload: payload))
    }

    func deleteCategory(_ source: String, movingTo destination: String) async throws {
        let _: Empty = try await rpc("todo_delete_category", body: ["source_id": source, "destination_id": destination])
    }

    func pinnedMemo(body: String? = nil, revision: Int? = nil) async throws -> PinnedMemo {
        struct Payload: Encodable { let body: String?; let revision: Int? }
        return try await rpc("todo_pinned_memo", body: ["payload": Payload(body: body, revision: revision)])
    }

    func listAction(_ kind: String, payload: TaskListPayload) async throws {
        let _: Empty = try await rpc("todo_list_action", body: Change(kind: kind, payload: payload))
    }

    func changeTaskLayout(_ kind: String, _ payload: [String: String]) async throws {
        let _: Empty = try await rpc("todo_task_layout_change", body: Change(kind: kind, payload: payload))
    }

    func saveRoutine(_ kind: String, payload: CloudRoutine, usesManualMode: Bool) async throws {
        if !usesManualMode {
            try await change(kind, payload, planner: true)
            return
        }
        let _: Empty = try await rpc("todo_save_routine", body: Change(kind: kind, payload: payload))
    }

    func moveTaskCategory(_ task: DaymarkTask, on day: Date, to category: DaymarkCategory,
                          anchor: DaymarkTask?, before: Bool) async throws {
        if let anchor {
            let drop = ["id": task.id, "source_day": CloudDate.key(day), "anchor_id": anchor.id,
                        "source_category": task.categoryID, "target_category": category.id,
                        "placement": before ? "before" : "after"]
            do {
                _ = try await rest(path: "rpc/todo_drop_task_category", method: "POST",
                                   body: JSONEncoder().encode(["payload": drop]))
                return
            } catch let error as HTTPError where error.code == "PGRST202" { }
        }
        let body = try JSONEncoder().encode(["category_id": category.id])
        let filters = ["select": "id", "id": "eq.\(task.id)", "due_date": "eq.\(CloudDate.key(day))",
                       "category_id": "eq.\(task.categoryID)"]
        let data = try await rest(path: "todo_tasks", method: "PATCH", filters: filters, body: body,
                                  prefer: "return=representation")
        guard try JSONDecoder().decode([[String: String]].self, from: data).count == 1 else {
            throw CloudError.requestFailed
        }
        if let anchor {
            try await changeTaskLayout("reorder_task", ["id": task.id, "anchor_id": anchor.id,
                "source_day": CloudDate.key(day), "placement": before ? "before" : "after"])
        }
    }

    func importTasks(_ payload: CloudImport, source: String) async throws -> CloudImportResult {
        try await rpc("todo_import", body: ImportRequest(payload: payload, source: source))
    }

    func socialAccountID() async throws -> String {
        if session?.user.id == nil { try await refresh() }
        guard let id = session?.user.id else { throw CloudError.expired }
        return id
    }

    func socialRows<Row: Decodable>(_ table: String, filters: [String: String] = [:]) async throws -> [Row] {
        let data = try await rest(path: table, method: "GET", filters: filters)
        return try JSONDecoder().decode([Row].self, from: data)
    }

    func changeSocial<Payload: Encodable>(_ table: String, method: String = "POST",
                                          filters: [String: String] = [:], body: Payload) async throws {
        _ = try await rest(path: table, method: method, filters: filters, body: JSONEncoder().encode(body))
    }

    func deleteSocial(_ table: String, filters: [String: String]) async throws {
        _ = try await rest(path: table, method: "DELETE", filters: filters)
    }

    private func rpc<Payload: Encodable, Result: Decodable>(_ name: String, body: Payload) async throws -> Result {
        do {
            let data = try await rest(path: "rpc/\(name)", method: "POST", body: JSONEncoder().encode(body))
            return try JSONDecoder().decode(Result.self, from: data)
        } catch let error as HTTPError where error.code == "23505" {
            throw CloudError.duplicateCategory
        } catch let error as HTTPError where error.code == "42501" {
            throw CloudError.ownerOnly
        } catch let error as CloudError {
            throw error
        } catch {
            throw CloudError.requestFailed
        }
    }

    private func rest(path: String, method: String, filters: [String: String] = [:], body: Data? = nil,
                      prefer: String? = nil) async throws -> Data {
        let endpoint = configuration.url.appending(path: "rest/v1/\(path)")
        let query = filters.map { URLQueryItem(name: $0.key, value: $0.value) }
        let url = query.isEmpty ? endpoint : endpoint.appending(queryItems: query)
        do {
            return try await authenticatedData(url, method: method, body: body, prefer: prefer)
        } catch let error as HTTPError where error.code == "23505" && !path.hasPrefix("rpc/") {
            throw SocialError.duplicate
        }
    }

    private func authenticatedData(_ url: URL, method: String, body: Data?,
                                   prefer: String? = nil) async throws -> Data {
        guard let current = session else { throw CloudError.expired }
        if current.expires_at < Date().timeIntervalSince1970 + 45 { try await refresh() }
        func send() async throws -> Data {
            var authenticated = request(url, token: session?.access_token, body: body)
            authenticated.httpMethod = method
            if let prefer { authenticated.setValue(prefer, forHTTPHeaderField: "Prefer") }
            return try await Self.responseData(authenticated)
        }
        do {
            do {
                return try await send()
            } catch let error as HTTPError where error.status == 401 {
                try await refresh()
                return try await send()
            }
        } catch is URLError {
            throw CloudError.unavailable
        }
    }

    enum SocialError: LocalizedError {
        case duplicate

        var errorDescription: String? { "이미 등록된 아이디 또는 친구 요청이에요." }
    }

    private func refresh() async throws {
        if let refreshTask { _ = try await refreshTask.value; return }
        guard let session else { throw CloudError.expired }
        let task = Task { @MainActor in
            do {
                var refreshed = try await token("refresh_token", body: ["refresh_token": session.refresh_token])
                refreshed.login_id = session.login_id
                try store(refreshed)
                return refreshed
            } catch let error as HTTPError where [400, 401, 403].contains(error.status) {
                try? store(nil)
                throw CloudError.expired
            } catch {
                throw CloudError.unavailable
            }
        }
        refreshTask = task
        defer { refreshTask = nil }
        _ = try await task.value
    }

    private func token(_ grant: String, body: [String: String]) async throws -> Session {
        let url = configuration.url.appending(path: "auth/v1/token").appending(queryItems: [.init(name: "grant_type", value: grant)])
        return try await Self.decode(request(url, body: JSONEncoder().encode(body)))
    }

    private func request(_ url: URL, token: String? = nil, body: Data? = nil) -> URLRequest {
        var request = URLRequest(url: url, cachePolicy: .reloadIgnoringLocalCacheData, timeoutInterval: 20)
        request.httpMethod = "POST"
        if url.host == configuration.url.host { request.setValue(configuration.key, forHTTPHeaderField: "apikey") }
        if let token { request.setValue("Bearer \(token)", forHTTPHeaderField: "Authorization") }
        if let body {
            request.setValue("application/json", forHTTPHeaderField: "Content-Type")
            request.httpBody = body
        }
        return request
    }

    private static func decode<T: Decodable>(_ request: URLRequest) async throws -> T {
        try JSONDecoder().decode(T.self, from: await responseData(request))
    }

    private static func responseData(_ request: URLRequest) async throws -> Data {
        let (data, response) = try await URLSession.shared.data(for: request)
        guard let status = (response as? HTTPURLResponse)?.statusCode else { throw CloudError.unavailable }
        guard (200 ..< 300).contains(status) else {
            throw HTTPError(status: status, code: (try? JSONDecoder().decode(ErrorBody.self, from: data))?.code)
        }
        return data
    }

    nonisolated private static func sessionQuery(_ account: String) -> [String: Any] {
        [kSecClass as String: kSecClassGenericPassword,
         kSecAttrService as String: "kr.daymark.personal.cloud",
         kSecAttrAccount as String: account]
    }

    nonisolated private static func readSession(_ account: String) throws -> Data? {
        var item: CFTypeRef?
        var query = sessionQuery(account)
        query[kSecReturnData as String] = true
        let status = SecItemCopyMatching(query as CFDictionary, &item)
        if status == errSecItemNotFound { return nil }
        guard status == errSecSuccess else { throw CloudError.unavailable }
        return item as? Data
    }

    private func store(_ session: Session?) throws {
        let query = Self.sessionQuery(configuration.url.absoluteString)
        guard let session else {
            self.session = nil
            SecItemDelete(query as CFDictionary)
            return
        }
        let data = try JSONEncoder().encode(session)
        let values = [kSecValueData as String: data]
        let update = SecItemUpdate(query as CFDictionary, values as CFDictionary)
        if update == errSecItemNotFound {
            var entry = query.merging(values) { _, replacement in replacement }
            #if os(iOS)
            entry[kSecAttrAccessible as String] = kSecAttrAccessibleAfterFirstUnlockThisDeviceOnly
            #endif
            guard SecItemAdd(entry as CFDictionary, nil) == errSecSuccess else { throw CloudError.unavailable }
        } else if update != errSecSuccess {
            throw CloudError.unavailable
        }
        self.session = session
    }
}

extension CloudTodoClient {
    var plannerAccountID: String { session?.user.id ?? "" }

    // 공통 화면에는 요청 결과만 반환하고 토큰은 키체인에 유지한다.
    func plannerRequest(_ input: [String: Any]) async throws -> [String: Any] {
        guard let path = input["path"] as? String, let method = input["method"] as? String else {
            throw CloudError.requestFailed
        }
        let procedures = ["todo_snapshot_v2", "todo_snapshot", "todo_change", "todo_save_routine",
                          "todo_drop_task_category", "todo_planner_change", "todo_pinned_memo",
                          "todo_list_action", "todo_task_layout_change", "todo_delete_category"]
        let adminRequest = (path == "/api/admin/signup-requests" && method == "GET")
            || (path == "/api/admin/approve-signup" && method == "POST")
        let tables = ["todo_profiles", "todo_friendships", "todo_messages", "todo_posts"]
        guard adminRequest || (method == "POST" && procedures.contains(where: { path == "rpc/" + $0 })) ||
              (tables.contains(path) && ["GET", "POST", "PATCH", "DELETE"].contains(method)) ||
              (path == "todo_tasks" && method == "PATCH") else { throw CloudError.requestFailed }
        let filters = (input["filters"] as? [String: String]) ?? [:]
        let body = try (input["body"] as? [String: Any]).map { try JSONSerialization.data(withJSONObject: $0) }
        do {
            let data: Data
            if adminRequest {
                data = try await authenticatedData(site.appending(path: String(path.dropFirst())), method: method, body: body)
            } else {
                data = try await rest(path: path, method: method, filters: filters, body: body,
                                      prefer: path == "todo_tasks" ? "return=representation" : nil)
            }
            if data.isEmpty { return ["value": NSNull()] }
            return ["value": try JSONSerialization.jsonObject(with: data, options: .fragmentsAllowed)]
        } catch let error as HTTPError {
            return ["error": CloudError.requestFailed.localizedDescription, "status": error.status,
                    "code": error.code ?? "", "expired": error.status == 401]
        }
    }
}
