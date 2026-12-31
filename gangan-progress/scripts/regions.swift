// Detect regions only. OCR strings and frame contents stay on the device.
import Foundation
import Vision

struct Box: Encodable {
    let kind: String
    let rect: [Double]
    init(_ kind: String, _ r: CGRect) {
        self.kind = kind
        rect = [Double(r.minX), Double(1 - r.maxY), Double(r.maxX), Double(1 - r.minY)]
    }
}

var frames: [[Box]] = []
for file in CommandLine.arguments.dropFirst() {
    let boxes: [Box] = try autoreleasepool {
        let faces = VNDetectFaceRectanglesRequest()
        let people = VNDetectHumanRectanglesRequest()
        people.upperBodyOnly = true
        let text = VNRecognizeTextRequest()
        text.recognitionLevel = .accurate
        text.recognitionLanguages = ["zh-Hans", "en-US"]
        text.usesLanguageCorrection = false
        text.minimumTextHeight = 0.014
        let handler = VNImageRequestHandler(url: URL(fileURLWithPath: file), options: [:])
        try handler.perform([faces, people, text])
        var result = (faces.results ?? []).map { Box("face", $0.boundingBox) }
        for item in people.results ?? [] where item.confidence > 0.55 {
            result.append(Box("person", item.boundingBox))
        }
        for item in text.results ?? [] where item.boundingBox.width > 0.025 {
            result.append(Box("text", item.boundingBox))
        }
        return result
    }
    frames.append(boxes)
}
FileHandle.standardOutput.write(try JSONEncoder().encode(frames))
