// Turns an HTML file with <section class="page"> blocks into an A4 PDF, using the web engine of macOS.
// Run: swift print_pdf.swift in.html out.pdf "Title"
import AppKit
import PDFKit
import WebKit

let args = CommandLine.arguments
let source = URL(fileURLWithPath: args[1]), target = URL(fileURLWithPath: args[2])
let a4 = CGRect(x: 0, y: 0, width: 595.276, height: 841.89), scale = 0.75  // CSS pixels to points

final class Printer: NSObject, WKNavigationDelegate {
    let view = WKWebView(frame: CGRect(x: 0, y: 0, width: 794, height: 1123))
    func start() { view.navigationDelegate = self; view.loadFileURL(source, allowingReadAccessTo: URL(fileURLWithPath: "/")) }
    func webView(_ w: WKWebView, didFinish n: WKNavigation!) { Task { @MainActor in do { try await write() } catch { print("error:", error); exit(1) } } }

    @MainActor func write() async throws {
        let js = """
        JSON.stringify([...document.querySelectorAll('.page')].map(p => { const b = p.getBoundingClientRect(), foot = p.querySelector('.foot').getBoundingClientRect().top;
          const kids = [...p.children].filter(k => !k.classList.contains('foot')).map(k => k.getBoundingClientRect().bottom);
          return {top: b.top + scrollY, w: b.width, h: b.height, free: foot - Math.max(...kids), links: [...p.querySelectorAll('a')].flatMap(a => [...a.getClientRects()].map(r => [r.left, r.top - b.top, r.width, r.height, a.href]))} }))
        """
        let text = try await view.evaluateJavaScript(js) as! String
        let pages = try JSONSerialization.jsonObject(with: text.data(using: .utf8)!) as! [[String: Any]]
        let info = [kCGPDFContextTitle: args.count > 3 ? args[3] : ""] as CFDictionary
        var box = a4
        let out = CGContext(target as CFURL, mediaBox: &box, info)!
        for (i, p) in pages.enumerated() {
            let set = WKPDFConfiguration()
            set.rect = CGRect(x: 0, y: p["top"] as! Double, width: p["w"] as! Double, height: p["h"] as! Double)
            let sheet = PDFDocument(data: try await view.pdf(configuration: set))!.page(at: 0)!.pageRef!
            out.beginPDFPage(nil); out.saveGState(); out.scaleBy(x: scale, y: scale); out.drawPDFPage(sheet); out.restoreGState()
            for l in p["links"] as! [[Any]] {
                let v = l.prefix(4).map { ($0 as! NSNumber).doubleValue * scale }
                if let u = URL(string: l[4] as! String) { out.setURL(u as CFURL, for: CGRect(x: v[0], y: a4.height - v[1] - v[3], width: v[2], height: v[3])) }
            }
            out.endPDFPage()
            print("page \(i + 1): \(Int((p["free"] as! NSNumber).doubleValue * scale)) points of free space above the footer")
        }
        out.closePDF(); exit(0)
    }
}

let app = NSApplication.shared; app.setActivationPolicy(.prohibited)
let printer = Printer(); printer.start()
DispatchQueue.main.asyncAfter(deadline: .now() + 40) { print("error: no result after 40 seconds"); exit(2) }
app.run()
