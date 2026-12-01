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
