// Acha o rosto (Vision do Mac) em cada imagem de uma pasta. Saida: uma linha por imagem "arquivo x y w h" (normalizado, origem em cima).
// uso: rosto pasta_de_jpgs > rostos.txt
import Foundation
import Vision
import AppKit

let pasta = CommandLine.arguments[1]
let fm = FileManager.default
let arqs = (try? fm.contentsOfDirectory(atPath: pasta))?.filter { $0.hasSuffix(".jpg") }.sorted() ?? []
for a in arqs {
    let url = URL(fileURLWithPath: pasta).appendingPathComponent(a)
    guard let img = NSImage(contentsOf: url), let cg = img.cgImage(forProposedRect: nil, context: nil, hints: nil) else { print(a, "-"); continue }
    let req = VNDetectFaceRectanglesRequest()
    let h = VNImageRequestHandler(cgImage: cg, options: [:])
    try? h.perform([req])
    let rs = (req.results ?? []).sorted { $0.boundingBox.width * $0.boundingBox.height > $1.boundingBox.width * $1.boundingBox.height }
    if let r = rs.first {
        let b = r.boundingBox
        print(a, b.origin.x, 1 - b.origin.y - b.height, b.width, b.height)
    } else { print(a, "-") }
}
