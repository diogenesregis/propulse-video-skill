// Articulacoes de TODOS os corpos em cada imagem de uma pasta (Vision do Mac, gratis), pro indicador em movimento.
// Quem escolhe o corpo certo e o monta.py, por continuidade (a academia tem gente passando na frente e no fundo).
// Saida: "arquivo corpo nome x y confianca" em pixels da imagem (origem em cima); "arquivo -" se nao achou ninguem.
// uso: corpo_pasta pasta_de_jpgs
import Foundation
import Vision
import AppKit

let pasta = CommandLine.arguments[1]
let fm = FileManager.default
let arqs = (try? fm.contentsOfDirectory(atPath: pasta))?.filter { $0.hasSuffix(".jpg") }.sorted() ?? []
for a in arqs {
    let url = URL(fileURLWithPath: pasta).appendingPathComponent(a)
    guard let img = NSImage(contentsOf: url), let cg = img.cgImage(forProposedRect: nil, context: nil, hints: nil) else { print(a, "-"); continue }
    let w = CGFloat(cg.width), h = CGFloat(cg.height)
    let req = VNDetectHumanBodyPoseRequest()
    try? VNImageRequestHandler(cgImage: cg, options: [:]).perform([req])
    var n = 0
    for c in req.results ?? [] {
        guard let pts = try? c.recognizedPoints(.all) else { continue }
        if pts.values.filter({ $0.confidence > 0.2 }).count < 4 { continue }
        for (k, p) in pts where p.confidence > 0.1 {
            print(a, n, k.rawValue.rawValue, Int(p.location.x * w), Int((1 - p.location.y) * h), String(format: "%.2f", p.confidence))
        }
        n += 1
    }
    if n == 0 { print(a, "-") }
}
