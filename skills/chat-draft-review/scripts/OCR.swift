import CoreGraphics
import Foundation
import Vision

enum ChatOCR {
    private struct Fragment {
        let bounds: CGRect
        let text: String
    }

    static func recognize(_ image: CGImage) throws -> String {
        let request = VNRecognizeTextRequest()
        request.recognitionLevel = .accurate
        request.recognitionLanguages = ["zh-Hans", "en-US"]
        request.automaticallyDetectsLanguage = true
        request.usesLanguageCorrection = false
        try VNImageRequestHandler(cgImage: image, options: [:]).perform([request])

        let fragments = (request.results ?? []).compactMap { observation -> Fragment? in
            guard let candidate = observation.topCandidates(1).first else { return nil }
            let text = candidate.string.trimmingCharacters(in: .whitespacesAndNewlines)
            guard !text.isEmpty else { return nil }
            return Fragment(bounds: observation.boundingBox, text: text)
        }

        // Vision uses a bottom-left origin. Group fragments before sorting each row
        // horizontally so small height differences don't change reading order.
        var rows: [[Fragment]] = []
        for fragment in fragments.sorted(by: { $0.bounds.midY > $1.bounds.midY }) {
            if let first = rows.last?.first,
               first.bounds.midY - fragment.bounds.midY <= min(first.bounds.height, fragment.bounds.height) * 0.5 {
                rows[rows.count - 1].append(fragment)
            } else {
                rows.append([fragment])
            }
        }
        return rows.map { row in
            row.sorted { $0.bounds.minX < $1.bounds.minX }
                .map(\.text)
                .joined(separator: " ")
        }.joined(separator: "\n")
    }
}
