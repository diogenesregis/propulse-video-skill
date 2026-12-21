// Articulacoes do corpo numa imagem (Vision do Mac, gratis). Saida: "nome x y confianca" em pixels da imagem (origem em cima).
// uso: corpo imagem.png
import Foundation
import Vision
import AppKit

guard CommandLine.arguments.count > 1, let img = NSImage(contentsOfFile: CommandLine.arguments[1]),
      let cg = img.cgImage(forProposedRect: nil, context: nil, hints: nil) else { print("uso: corpo imagem.png"); exit(1) }
let w = CGFloat(cg.width), h = CGFloat(cg.height)
let req = VNDetectHumanBodyPoseRequest()
try? VNImageRequestHandler(cgImage: cg, options: [:]).perform([req])
let corpos = (req.results ?? []).sorted { (try? $0.recognizedPoints(.all).count) ?? 0 > (try? $1.recognizedPoints(.all).count) ?? 0 }
guard let c = corpos.first, let pts = try? c.recognizedPoints(.all) else { print("nenhum corpo"); exit(2) }
for (k, p) in pts.sorted(by: { $0.key.rawValue.rawValue < $1.key.rawValue.rawValue }) where p.confidence > 0.1 {
    print(k.rawValue.rawValue, Int(p.location.x * w), Int((1 - p.location.y) * h), String(format: "%.2f", p.confidence))
}
