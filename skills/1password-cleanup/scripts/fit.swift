// Makes 256 px square PNGs: swift fit.swift <folder of images> <existing output folder>
// Opaque square images fill the tile. Anything else is centered on white.
import AppKit

let args = CommandLine.arguments
guard args.count == 3 else { fatalError("usage: swift fit.swift <in> <out>") }
let side = 256.0
for name in try! FileManager.default.contentsOfDirectory(atPath: args[1]).sorted() {
  let source = URL(fileURLWithPath: args[1]).appendingPathComponent(name)
  guard let data = try? Data(contentsOf: source), let image = NSImage(data: data),
    let rep = image.representations.max(by: { $0.pixelsWide < $1.pixelsWide })
  else { print("skipped", name); continue }
  let vector = name.hasSuffix(".svg")
  let width = vector ? image.size.width : Double(rep.pixelsWide)
  let height = vector ? image.size.height : Double(rep.pixelsHigh)
  let tile = NSBitmapImageRep(
    bitmapDataPlanes: nil, pixelsWide: Int(side), pixelsHigh: Int(side), bitsPerSample: 8,
    samplesPerPixel: 4, hasAlpha: true, isPlanar: false, colorSpaceName: .deviceRGB,
    bytesPerRow: 0, bitsPerPixel: 0)!
  let context = NSGraphicsContext(bitmapImageRep: tile)!
  NSGraphicsContext.current = context
  context.imageInterpolation = .high
  var opaque = false
  if !vector, let bitmap = rep as? NSBitmapImageRep {
    opaque = (bitmap.colorAt(x: 1, y: 1)?.alphaComponent ?? 1) > 0.9 && abs(width - height) <= width * 0.06
  }
  NSColor.white.setFill()
  NSRect(x: 0, y: 0, width: side, height: side).fill()
  let margin = opaque ? 0 : (max(width, height) / min(width, height) > 1.5 ? 14.0 : 28.0)
  let scale = (side - 2 * margin) / max(width, height)
  image.draw(in: NSRect(x: (side - width * scale) / 2, y: (side - height * scale) / 2,
                        width: width * scale, height: height * scale))
  context.flushGraphics()
  let output = URL(fileURLWithPath: args[2])
    .appendingPathComponent((name as NSString).deletingPathExtension + ".png")
  try! tile.representation(using: .png, properties: [:])!.write(to: output)
}
