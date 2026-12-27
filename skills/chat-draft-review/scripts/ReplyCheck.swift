import Foundation

/// A match only means the newly copied text agrees with the draft.
struct ReplyCheck {
    let original: String
    let copyVersion: Int
    let started: TimeInterval

    enum Result: Equatable {
        case changedDraft, expired, noNewCopy, different, identical
    }

    func compare(draft: String, copied: String?, version: Int, now: TimeInterval) -> Result {
        guard !original.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty,
              original.utf8.elementsEqual(draft.utf8) else { return .changedDraft }
        guard now >= started, now - started < 120 else { return .expired }
        guard version != copyVersion else { return .noNewCopy }
        guard let copied, copied.utf8.elementsEqual(original.utf8) else { return .different }
        return .identical
    }
}
