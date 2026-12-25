import AppKit
let out = CommandLine.arguments[1]
for n in [180, 192, 512] {
  let s = CGFloat(n)
  let rep = NSBitmapImageRep(bitmapDataPlanes: nil, pixelsWide: n, pixelsHigh: n, bitsPerSample: 8, samplesPerPixel: 4, hasAlpha: true, isPlanar: false, colorSpaceName: .deviceRGB, bytesPerRow: 0, bitsPerPixel: 0)!
  NSGraphicsContext.current = NSGraphicsContext(bitmapImageRep: rep)
  NSGradient(starting: NSColor(srgbRed: 0.07, green: 0.16, blue: 0.26, alpha: 1), ending: NSColor(srgbRed: 0.11, green: 0.35, blue: 0.63, alpha: 1))!.draw(in: NSRect(x: 0, y: 0, width: s, height: s), angle: -45)
  func text(_ t: String, _ size: CGFloat, _ y: CGFloat, _ c: NSColor) {
    let a = NSAttributedString(string: t, attributes: [.font: NSFont.systemFont(ofSize: s * size, weight: .bold), .foregroundColor: c])
    let b = a.size(); a.draw(at: NSPoint(x: (s - b.width) / 2, y: s * y - b.height / 2))
  }
  text("PVQC", 0.23, 0.57, .white); text("英文練習", 0.115, 0.35, NSColor(srgbRed: 1, green: 0.9, blue: 0.54, alpha: 1))
  try! rep.representation(using: .png, properties: [:])!.write(to: URL(fileURLWithPath: "\(out)/icon-\(n).png"))
}
