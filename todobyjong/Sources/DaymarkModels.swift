import Foundation

enum TodoIdentity {
    static let name = "todobyjong"
    private static let listPrefix = "\(name) · "
    private static let previousListPrefix = "하루칸 · "

    static func listName(for category: String) -> String {
        listPrefix + category
    }

    static func categoryName(from listName: String) -> String? {
        guard let prefix = [listPrefix, previousListPrefix].first(where: listName.hasPrefix) else { return nil }
        let category = listName.dropFirst(prefix.count).trimmingCharacters(in: .whitespacesAndNewlines)
        return category.isEmpty ? nil : category
    }
}

enum DaymarkDate {
    static var calendar: Calendar {
        var calendar = Calendar(identifier: .gregorian)
        calendar.firstWeekday = 2
        return calendar
    }

    static func day(_ date: Date) -> Date {
        calendar.startOfDay(for: date)
    }

    static func offset(_ date: Date, by days: Int) -> Date {
        calendar.date(byAdding: .day, value: days, to: date) ?? date
    }

    static func week(containing date: Date) -> [Date] {
        let first = calendar.dateInterval(of: .weekOfYear, for: date)?.start ?? day(date)
        return (0..<7).map { offset(first, by: $0) }
    }

    static func monthGrid(containing date: Date) -> [Date] {
        guard let month = calendar.dateInterval(of: .month, for: date) else { return week(containing: date) }
        let first = week(containing: month.start)[0]
        let last = week(containing: offset(month.end, by: -1))[6]
        let count = (calendar.dateComponents([.day], from: first, to: last).day ?? 0) + 1
        return (0..<count).map { offset(first, by: $0) }
    }

    static func weekdayBit(_ date: Date) -> Int {
        1 << ((calendar.component(.weekday, from: date) + 5) % 7)
    }

    static func label(_ date: Date, format: String) -> String {
        let formatter = DateFormatter()
        formatter.locale = Locale(identifier: "ko_KR")
        formatter.calendar = calendar
        formatter.dateFormat = format
        return formatter.string(from: date)
    }
}

enum DaymarkRepeat: String, CaseIterable, Identifiable {
    case never, daily, weekly, monthly, yearly

    var id: Self { self }

    var title: String {
        switch self {
        case .never: "반복 안 함"
        case .daily: "매일"
        case .weekly: "매주"
        case .monthly: "매월"
        case .yearly: "매년"
        }
    }
}

enum CategoryColor: String, CaseIterable, Identifiable {
    case pine, clay, ink, gold, plum

    var id: Self { self }

    var title: String {
        switch self {
        case .pine: "솔잎"
        case .clay: "벽돌"
        case .ink: "남색"
        case .gold: "황토"
        case .plum: "자두"
        }
    }

    var rgb: (Double, Double, Double) {
        switch self {
        case .pine: (0.19, 0.43, 0.34)
        case .clay: (0.65, 0.28, 0.22)
        case .ink: (0.24, 0.39, 0.61)
        case .gold: (0.53, 0.37, 0.12)
        case .plum: (0.49, 0.34, 0.55)
        }
    }

    static func nearest(red: Double, green: Double, blue: Double) -> Self {
        allCases.min {
            distance($0.rgb, red, green, blue) < distance($1.rgb, red, green, blue)
        } ?? .pine
    }

    private static func distance(_ rgb: (Double, Double, Double), _ r: Double, _ g: Double, _ b: Double) -> Double {
        pow(rgb.0 - r, 2) + pow(rgb.1 - g, 2) + pow(rgb.2 - b, 2)
    }
}

struct DaymarkCategory: Identifiable, Hashable {
    let id: String
    let title: String
    let color: CategoryColor
}

struct DaymarkTask: Identifiable {
    let id: String
    let categoryID: String
    let title: String
    let notes: String
    let date: Date?
    let isComplete: Bool
    let repeats: DaymarkRepeat
    let hasOtherRepeat: Bool
    let created: Date

    var draft: TaskDraft {
        TaskDraft(title: title, notes: notes, date: date, categoryID: categoryID, repeats: repeats)
    }
}

struct TaskDraft {
    var title = ""
    var notes = ""
    var date: Date?
    var categoryID: String
    var repeats: DaymarkRepeat = .never
}

struct ImportTask: Hashable {
    let title: String
    let category: String
    let notes: String
    let date: Date?
    let isComplete: Bool
}

enum RoutineFrequency: String, CaseIterable, Identifiable, Codable {
    case daily, weekly, monthly

    var id: Self { self }
    var title: String {
        switch self {
        case .daily: "매일"
        case .weekly: "매주"
        case .monthly: "매월"
        }
    }

    var intervalUnit: String {
        switch self {
        case .daily: "일"
        case .weekly: "주"
        case .monthly: "개월"
        }
    }
}

struct RoutineDraft {
    var title = ""
    var notes = ""
    var categoryID: String
    var start: Date
    var end: Date?
    var time: String?
    var manualAdd = false
    var frequency: RoutineFrequency = .weekly
    var every = 1
    var weekdays: Int
    var monthDay: Int

    init(categoryID: String, start: Date) {
        self.categoryID = categoryID
        self.start = DaymarkDate.day(start)
        weekdays = DaymarkDate.weekdayBit(start)
        monthDay = DaymarkDate.calendar.component(.day, from: start)
    }

    var isValid: Bool {
        let name = title.trimmingCharacters(in: .whitespacesAndNewlines)
        return !name.isEmpty && name.count <= 200 && (1...52).contains(every)
            && end.map { DaymarkDate.day($0) >= DaymarkDate.day(start) } != false
            && (frequency != .weekly || (1...127).contains(weekdays))
            && (frequency != .monthly || (1...31).contains(monthDay))
    }
}

struct DaymarkRoutine: Identifiable {
    let id: String
    let draft: RoutineDraft

    func occurs(on date: Date) -> Bool {
        let date = DaymarkDate.day(date)
        let start = DaymarkDate.day(draft.start)
        guard draft.every > 0, date >= start, draft.end.map({ date <= DaymarkDate.day($0) }) != false else { return false }
        let calendar = DaymarkDate.calendar

        switch draft.frequency {
        case .daily:
            let days = calendar.dateComponents([.day], from: start, to: date).day ?? 0
            return days % draft.every == 0
        case .weekly:
            let firstWeek = calendar.dateInterval(of: .weekOfYear, for: start)?.start ?? start
            let targetWeek = calendar.dateInterval(of: .weekOfYear, for: date)?.start ?? date
            let weeks = (calendar.dateComponents([.day], from: firstWeek, to: targetWeek).day ?? 0) / 7
            return weeks % draft.every == 0 && draft.weekdays & DaymarkDate.weekdayBit(date) != 0
        case .monthly:
            let year = calendar.component(.year, from: date) - calendar.component(.year, from: start)
            let month = calendar.component(.month, from: date) - calendar.component(.month, from: start)
            return (year * 12 + month) % draft.every == 0 && calendar.component(.day, from: date) == draft.monthDay
        }
    }

    var scheduleLabel: String {
        let cadence = draft.every == 1 ? draft.frequency.title : "\(draft.every)\(draft.frequency.intervalUnit)마다"
        switch draft.frequency {
        case .daily: return cadence
        case .weekly:
            let weekdays = ["월", "화", "수", "목", "금", "토", "일"].enumerated()
                .filter { draft.weekdays & (1 << $0.offset) != 0 }.map(\.element)
            return cadence + " " + weekdays.joined(separator: "·")
        case .monthly: return cadence + " \(draft.monthDay)일"
        }
    }
}

enum RoutineStatus: String, Codable {
    case added, completed, skipped
}

struct RoutineOccurrence: Identifiable {
    let routine: DaymarkRoutine
    let date: Date
    let status: RoutineStatus?

    var id: String { routine.id }
    var isSuggestion: Bool { routine.draft.manualAdd && status == nil }
}


struct TaskListPayload: Encodable {
    let source_day: String
    let target_day: String?
    let category_id: String?
    let ids: [String]
}

enum KoreanHolidays {
    private static let key = "koreanHolidayUpdates"
    private static let bundled: [String: String] = {
        guard let url = Bundle.main.url(forResource: "holidays", withExtension: "json"),
              let data = try? Data(contentsOf: url) else { return [:] }
        return (try? JSONDecoder().decode([String: String].self, from: data)) ?? [:]
    }()

    static func replacingYears(in old: [String: String], with updates: [String: String]) -> [String: String] {
        let years = Set(updates.keys.map { $0.prefix(4) })
        return old.filter { !years.contains($0.key.prefix(4)) }.merging(updates) { _, new in new }
    }

    static func saved() -> [String: String] {
        replacingYears(in: bundled, with: UserDefaults.standard.dictionary(forKey: key) as? [String: String] ?? [:])
    }

    static func refresh() async -> [String: String]? {
        guard let url = URL(string: "https://todobyjong.vercel.app/api/holidays"),
              let (data, response) = try? await URLSession.shared.data(from: url),
              (response as? HTTPURLResponse)?.statusCode == 200,
              let updates = try? JSONDecoder().decode([String: String].self, from: data),
              !updates.isEmpty else { return nil }
        let defaults = UserDefaults.standard
        let cached = defaults.dictionary(forKey: key) as? [String: String] ?? [:]
        defaults.set(replacingYears(in: cached, with: updates), forKey: key)
        return saved()
    }
}
