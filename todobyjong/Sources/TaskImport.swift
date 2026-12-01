import Compression
import Foundation

struct ImportBatch {
    let tasks: [ImportTask]
    let rejectedRows: Int

    var dateRange: ClosedRange<Date>? {
        let dates = tasks.compactMap(\.date)
        guard let first = dates.min(), let last = dates.max() else { return nil }
        return first...last
    }

    static func fromFile(_ url: URL) throws -> Self {
        let scoped = url.startAccessingSecurityScopedResource()
        defer { if scoped { url.stopAccessingSecurityScopedResource() } }
        let values = try url.resourceValues(forKeys: [.fileSizeKey])
        guard let size = values.fileSize, size > 0, size <= 24 * 1_024 * 1_024 else { throw ImportError.fileSize }
        let data = try Data(contentsOf: url)
        if url.pathExtension.lowercased() == "xlsx" {
            let book = try Workbook(data)
            let sources = try book.sheets()
            var batches: [Self] = []
            for table in sources {
                if let batch = try? fromTable(table, epoch1904: book.epoch1904) { batches.append(batch) }
            }
            let tasks = batches.flatMap(\.tasks)
            guard !tasks.isEmpty else { throw ImportError.columns }
            return Self(tasks: tasks, rejectedRows: batches.reduce(0) { $0 + $1.rejectedRows })
        }
        guard let text = String(data: data, encoding: .utf8)
            ?? (data.starts(with: [0xFF, 0xFE]) || data.starts(with: [0xFE, 0xFF]) ? String(data: data, encoding: .utf16) : nil)
        else { throw ImportError.encoding }
        return try fromText(text)
    }

    static func fromText(_ text: String) throws -> Self {
        let clean = text.trimmingCharacters(in: CharacterSet(charactersIn: "\u{FEFF}").union(.whitespacesAndNewlines))
        guard !clean.isEmpty, clean.utf8.count <= 24 * 1_024 * 1_024 else { throw ImportError.fileSize }
        for delimiter: Character in ["\t", ",", ";"] {
            if let table = try? delimited(clean, separator: delimiter),
               let batch = try? fromTable(table, epoch1904: false) {
                return batch
            }
        }
        throw ImportError.columns
    }

    static func fromLines(_ text: String) throws -> Self {
        let tasks = text.split(whereSeparator: \.isNewline).compactMap { line -> ImportTask? in
            let title = line.trimmingCharacters(in: .whitespacesAndNewlines)
            guard !title.isEmpty else { return nil }
            return ImportTask(title: title, category: "가져온 할 일", notes: "", date: nil, isComplete: false)
        }
        guard !tasks.isEmpty, tasks.count <= 10_000, text.utf8.count <= 24 * 1_024 * 1_024 else { throw ImportError.fileSize }
        return Self(tasks: tasks, rejectedRows: 0)
    }

    private enum Column: CaseIterable {
        case title, date, category, status, notes

        var aliases: Set<String> {
            switch self {
            case .title: ["할일", "할일내용", "할일제목", "제목", "내용", "이름", "투두", "task", "taskname", "title", "todo", "name", "일정"]
            case .date: ["날짜", "일자", "할일날짜", "예정일", "마감일", "기준일", "일정일", "date", "duedate", "scheduleddate"]
            case .category: ["카테고리", "카테고리명", "목표", "목표명", "분류", "목록", "category", "categoryname", "goal", "list", "project"]
            case .status: ["완료", "완료여부", "완료상태", "상태", "체크", "달성여부", "완료일시", "completed", "iscompleted", "done", "status", "checked"]
            case .notes: ["메모", "비고", "상세내용", "설명", "note", "notes", "memo", "description"]
            }
        }
    }

    private static func fromTable(_ rows: [[String]], epoch1904: Bool) throws -> Self {
        var headerIndex: Int?
        var columns: [Column: Int] = [:]
        for (index, row) in rows.prefix(24).enumerated() {
            let names = row.map { normalize($0) }
            let match = Dictionary(uniqueKeysWithValues: Column.allCases.compactMap { column -> (Column, Int)? in
                names.firstIndex { column.aliases.contains($0) }.map { (column, $0) }
            })
            if match[.title] != nil { headerIndex = index; columns = match; break }
        }
        guard let headerIndex else { throw ImportError.columns }
        let data = rows.dropFirst(headerIndex + 1)
        guard data.count <= 10_000 else { throw ImportError.fileSize }
        var rejected = 0
        var tasks: [ImportTask] = []
        for row in data {
            func value(_ column: Column) -> String {
                guard let index = columns[column], row.indices.contains(index) else { return "" }
                return row[index].trimmingCharacters(in: .whitespacesAndNewlines)
            }
            if row.allSatisfy({ $0.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty }) { continue }
            let title = value(.title)
            let category = value(.category)
            let day = value(.date)
            let date = parseDate(day, epoch1904: epoch1904)
            let completed = parseStatus(value(.status))
            guard !title.isEmpty, category.count <= 80, day.isEmpty || date != nil, let completed else {
                rejected += 1
                continue
            }
            tasks.append(ImportTask(
                title: title, category: category.isEmpty ? "가져온 할 일" : category,
                notes: value(.notes), date: date, isComplete: completed
            ))
        }
        guard !tasks.isEmpty else { throw ImportError.rows }
        return Self(tasks: tasks, rejectedRows: rejected)
    }

    private static func normalize(_ value: String) -> String {
        value.lowercased().filter { $0.isLetter || $0.isNumber }
    }

    private static func parseStatus(_ value: String) -> Bool? {
        if ["✓", "✔", "✅", "○", "⭕"].contains(value) { return true }
        if ["✕", "❌", "□", "—", "-"].contains(value) { return false }
        let key = normalize(value)
        if ["1", "true", "yes", "y", "o", "완료", "달성", "완료됨", "done", "completed", "checked"].contains(key) { return true }
        if ["", "0", "false", "no", "n", "x", "미완료", "진행중", "미달성", "예정", "unchecked", "incomplete", "pending", "todo"].contains(key) { return false }
        return parseDate(value, epoch1904: false).map { _ in true }
    }

    private static func parseDate(_ input: String, epoch1904: Bool) -> Date? {
        guard !input.isEmpty else { return nil }
        if let raw = Double(input), raw.isFinite, (1..<130_000).contains(raw) {
            let year = epoch1904 ? 1904 : 1899
            let month = epoch1904 ? 1 : 12
            let day = epoch1904 ? 1 : (raw < 60 ? 31 : 30)
            if let epoch = DaymarkDate.calendar.date(from: DateComponents(year: year, month: month, day: day)) {
                return DaymarkDate.offset(epoch, by: Int(raw))
            }
        }
        let numbers = input.split(whereSeparator: { !$0.isNumber }).prefix(3)
        var parts = numbers.compactMap { Int($0) }
        if input.count == 8, input.allSatisfy(\.isNumber) {
            parts = [String(input.prefix(4)), String(input.dropFirst(4).prefix(2)), String(input.suffix(2))].compactMap(Int.init)
        }
        guard parts.count == 3, (1900...2400).contains(parts[0]), (1...12).contains(parts[1]), (1...31).contains(parts[2]) else { return nil }
        let components = DateComponents(year: parts[0], month: parts[1], day: parts[2])
        guard let date = DaymarkDate.calendar.date(from: components),
              DaymarkDate.calendar.component(.day, from: date) == parts[2] else { return nil }
        return date
    }

    private static func delimited(_ text: String, separator: Character) throws -> [[String]] {
        var reader = text.makeIterator()
        var character = reader.next()
        var rows: [[String]] = []
        var row: [String] = []
        var field = ""
        var insideQuotes = false
        while let current = character {
            character = reader.next()
            if insideQuotes {
                if current == "\"" {
                    if character == "\"" { field.append("\""); character = reader.next() }
                    else { insideQuotes = false }
                } else {
                    field.append(current)
                }
            } else if current == "\"" && field.isEmpty {
                insideQuotes = true
            } else if current == separator {
                row.append(field)
                field = ""
            } else if current.isNewline {
                row.append(field)
                rows.append(row)
                row = []
                field = ""
            } else {
                field.append(current)
            }
        }
        guard !insideQuotes else { throw ImportError.columns }
        if !field.isEmpty || !row.isEmpty { rows.append(row + [field]) }
        return rows
    }
}

private struct Workbook {
    private let zip: ExcelZip
    let epoch1904: Bool

    init(_ data: Data) throws {
        let zip = try ExcelZip(data)
        self.zip = zip
        let info = try zip.read("xl/workbook.xml")
        let matches = String(decoding: info, as: UTF8.self)
        epoch1904 = matches.contains("date1904=\"1\"") || matches.contains("date1904=\"true\"")
    }

    func sheets() throws -> [[[String]]] {
        let stringPath = "xl/sharedStrings.xml"
        let shared = zip.names.contains(stringPath) ? try ExcelXML.read(zip.read(stringPath)).strings : []
        let names = zip.names.filter { $0.hasPrefix("xl/worksheets/") && $0.hasSuffix(".xml") && $0.split(separator: "/").count == 3 }
        guard !names.isEmpty, names.count <= 30 else { throw ImportError.workbook }
        return try names.sorted(by: { $0.localizedStandardCompare($1) == .orderedAscending }).map {
            try ExcelXML.read(zip.read($0), shared: shared).rows
        }
    }
}

private final class ExcelXML: NSObject, XMLParserDelegate {
    let shared: [String]
    var rows: [[String]] = []
    var strings: [String] = []
    private var row: [String] = []
    private var column: Int?
    private var cellType = ""
    private var cellText = ""
    private var sharedText = ""
    private var capture = false
    private var inSharedItem = false

    init(shared: [String]) { self.shared = shared }

    static func read(_ data: Data, shared: [String] = []) throws -> ExcelXML {
        let parser = XMLParser(data: data)
        let result = ExcelXML(shared: shared)
        parser.externalEntityResolvingPolicy = .never
        parser.delegate = result
        guard parser.parse() else { throw ImportError.workbook }
        return result
    }

    func parser(_ parser: XMLParser, didStartElement name: String, namespaceURI: String?, qualifiedName: String?, attributes: [String: String]) {
        switch name {
        case "row": row = []
        case "c":
            cellText = ""
            cellType = attributes["t"] ?? ""
            if let ref = attributes["r"] {
                let letters = ref.utf8.prefix(while: { (65...90).contains($0) })
                let positional = letters.prefix(3).reduce(0) { $0 * 26 + Int($1) - 64 }
                column = (1...256).contains(positional) ? positional - 1 : nil
            } else {
                column = row.count < 256 ? row.count : nil
            }
        case "si": inSharedItem = true; sharedText = ""
        case "v", "t": capture = true
        default: break
        }
    }

    func parser(_ parser: XMLParser, foundCharacters string: String) {
        guard capture else { return }
        if inSharedItem { sharedText.append(string) }
        else if column != nil { cellText.append(string) }
    }

    func parser(_ parser: XMLParser, didEndElement name: String, namespaceURI: String?, qualifiedName: String?) {
        switch name {
        case "si":
            strings.append(sharedText)
            inSharedItem = false
        case "v", "t": capture = false
        case "c":
            if let column {
                if column >= row.count { row.append(contentsOf: repeatElement("", count: column - row.count + 1)) }
                if cellType == "s", let index = Int(cellText), shared.indices.contains(index) {
                    row[column] = shared[index]
                } else {
                    row[column] = cellText
                }
            }
            column = nil
        case "row":
            if !row.isEmpty { rows.append(row) }
            if rows.count > 10_025 { parser.abortParsing() }
        default: break
        }
    }
}

private struct ExcelZip {
    private struct Entry {
        let length: Int
        let size: Int
        let offset: Int
        let method: UInt32
        let flags: UInt32
    }

    private let bytes: Data
    private let entries: [String: Entry]
    var names: [String] { Array(entries.keys) }

    init(_ bytes: Data) throws {
        guard bytes.count >= 22 else { throw ImportError.workbook }
        var endOffset: Int?
        for offset in stride(from: bytes.count - 22, through: max(0, bytes.count - 65_557), by: -1) {
            if bytes.number(at: offset, width: 4) == 0x06054B50,
               let comment = bytes.number(at: offset + 20, width: 2), offset + 22 + Int(comment) == bytes.count {
                endOffset = offset
                break
            }
        }
        guard let endOffset, let count = bytes.number(at: endOffset + 10, width: 2),
              let start = bytes.number(at: endOffset + 16, width: 4), count <= 10_000 else { throw ImportError.workbook }
        var index = Int(start)
        var catalog: [String: Entry] = [:]
        for _ in 0..<count {
            guard bytes.number(at: index, width: 4) == 0x02014B50,
                  let flags = bytes.number(at: index + 8, width: 2),
                  let method = bytes.number(at: index + 10, width: 2),
                  let compressed = bytes.number(at: index + 20, width: 4),
                  let uncompressed = bytes.number(at: index + 24, width: 4),
                  let fileNameSize = bytes.number(at: index + 28, width: 2),
                  let extraSize = bytes.number(at: index + 30, width: 2),
                  let commentSize = bytes.number(at: index + 32, width: 2),
                  let local = bytes.number(at: index + 42, width: 4) else { throw ImportError.workbook }
            let nameOffset = index + 46
            let nameEnd = nameOffset + Int(fileNameSize)
            index = nameEnd + Int(extraSize) + Int(commentSize)
            guard index <= endOffset else { throw ImportError.workbook }
            let name = String(decoding: bytes[nameOffset..<nameEnd], as: UTF8.self)
            catalog[name] = Entry(length: Int(compressed), size: Int(uncompressed), offset: Int(local), method: method, flags: flags)
        }
        self.bytes = bytes
        entries = catalog
    }

    func read(_ name: String) throws -> Data {
        guard let entry = entries[name], entry.flags & 1 == 0, entry.length > 0,
              entry.size > 0, entry.size <= 20 * 1_024 * 1_024,
              bytes.number(at: entry.offset, width: 4) == 0x04034B50,
              let nameCount = bytes.number(at: entry.offset + 26, width: 2),
              let extraCount = bytes.number(at: entry.offset + 28, width: 2) else { throw ImportError.workbook }
        let start = entry.offset + 30 + Int(nameCount) + Int(extraCount)
        let end = start + entry.length
        guard end <= bytes.count else { throw ImportError.workbook }
        let payload = Data(bytes[start..<end])
        if entry.method == 0, entry.length == entry.size { return payload }
        guard entry.method == 8 else { throw ImportError.workbook }
        var output = Data(count: entry.size)
        let count = output.withUnsafeMutableBytes { outputBytes in
            payload.withUnsafeBytes { inputBytes in
                compression_decode_buffer(
                    outputBytes.bindMemory(to: UInt8.self).baseAddress!, entry.size,
                    inputBytes.bindMemory(to: UInt8.self).baseAddress!, entry.length, nil, COMPRESSION_ZLIB
                )
            }
        }
        guard count == entry.size else { throw ImportError.workbook }
        return output
    }
}

private extension Data {
    func number(at index: Int, width: Int) -> UInt32? {
        guard index >= 0, index <= count - width else { return nil }
        return (0..<width).reduce(0) { value, shift in value | UInt32(self[index + shift]) << (8 * shift) }
    }
}

private enum ImportError: LocalizedError {
    case fileSize, columns, workbook, encoding, rows

    var errorDescription: String? {
        switch self {
        case .fileSize: "24MB 이하의 파일을 골라주세요. 한 시트에 최대 1만 개까지 읽을 수 있어요."
        case .columns: "표에서 ‘할 일’, ‘제목’, ‘내용’ 중 하나를 열 제목으로 찾아요. 제목, 날짜, 카테고리, 완료, 메모 순으로 정리한 표도 붙여넣을 수 있어요."
        case .workbook: "엑셀 파일을 열지 못했어요. 암호를 해제하거나 UTF-8 CSV로 저장해 다시 시도해 주세요."
        case .encoding: "파일을 UTF-8 CSV로 저장해 다시 시도해 주세요."
        case .rows: "읽을 수 있는 할 일이 없어요. 제목, 날짜와 완료 상태를 확인해 주세요."
        }
    }
}
