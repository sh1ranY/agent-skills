// Read one user-selected image. No access to running apps, chats or the pasteboard.
import Foundation
import ImageIO
import UniformTypeIdentifiers

func fail(_ message: String) -> Never {
    FileHandle.standardError.write(Data((message + "\n").utf8))
    exit(1)
}
let args = Array(CommandLine.arguments.dropFirst())
if args == ["--self-test"] {
    let a = ReplyCheck(original: "Meet at 10", copyVersion: 5, started: 100)
    func verify(_ actual: ReplyCheck.Result, _ expected: ReplyCheck.Result) {
        if actual != expected { fail("Unexpected comparison result") }
    }
    verify(a.compare(draft: "Meet at 10", copied: "Meet at 10", version: 6, now: 101), .identical)
    verify(a.compare(draft: "Meet at 11", copied: "Meet at 10", version: 6, now: 101), .changedDraft)
    verify(a.compare(draft: "Meet at 10", copied: nil, version: 6, now: 101), .different)
    verify(a.compare(draft: "Meet at 10", copied: "Meet at 10 ", version: 6, now: 101), .different)
    verify(a.compare(draft: "Meet at 10", copied: "Meet at 10", version: 5, now: 101), .noNewCopy)
    verify(a.compare(draft: "Meet at 10", copied: "Meet at 10", version: 6, now: 220), .expired)
    verify(a.compare(draft: "Meet at 10", copied: "Meet at 10", version: 6, now: 99), .expired)
    print("Seven comparison cases passed.")
    exit(0)
}
guard args.count == 1, !args[0].contains("://") else {
    fail("Usage: chat-review <local.png|local.jpg> or chat-review --self-test")
}
let file = URL(fileURLWithPath: args[0])
guard let source = CGImageSourceCreateWithURL(file as CFURL, nil),
      let type = CGImageSourceGetType(source),
      [UTType.png.identifier, UTType.jpeg.identifier].contains(type as String),
      CGImageSourceGetCount(source) == 1 else {
    fail("Expected a single local PNG or JPEG image.")
}
// The thumbnail API applies orientation metadata and limits the decoded image size.
let options: [CFString: Any] = [kCGImageSourceCreateThumbnailFromImageAlways: true,
    kCGImageSourceCreateThumbnailWithTransform: true, kCGImageSourceThumbnailMaxPixelSize: 4096]
guard let image = CGImageSourceCreateThumbnailAtIndex(source, 0, options as CFDictionary) else {
    fail("Could not decode the input image.")
}
do {
    print(try ChatOCR.recognize(image))
} catch {
    fail("Local text recognition failed.")
}
