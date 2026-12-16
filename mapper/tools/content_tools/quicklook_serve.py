r"""Local preview of the landing page + Quick-Look Maps + MAPPER (working copy of mapper.html) on http://127.0.0.1:8099/
  /                 landing page (repo index.html)       /quicklook/   Quick-Look viewer (exports/quicklook_proto)
  /mapper/mapper.html  working copy; its data comes from dist/ (the live -235 content)
Stop with Ctrl+C. Opens the browser at the Quick-Look page."""
import http.server, os, threading, webbrowser
R = r"C:\My stuff\ClaudeTest"
class H(http.server.SimpleHTTPRequestHandler):
    def translate_path(self, path):
        p = path.split("?")[0].split("#")[0]
        if p == "/quicklook": p = "/quicklook/"
        if p.startswith("/quicklook/"): return os.path.join(R, "mapper", "exports", "quicklook_proto", (p[len("/quicklook/"):] or "index.html").replace("/", os.sep))
        if p == "/mapper/mapper.html": return os.path.join(R, "mapper", "mapper.html")
        if p in ("/", "/index.html"): return os.path.join(R, "index.html")
        return os.path.join(R, "dist", p.lstrip("/").replace("/", os.sep))
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 8099), H)
print("Quick-Look preview running: http://127.0.0.1:8099/quicklook/   (Ctrl+C to stop)")
threading.Timer(1.0, lambda: webbrowser.open("http://127.0.0.1:8099/quicklook/#y=-300&c=38,23&z=5")).start()
try: srv.serve_forever()
except KeyboardInterrupt: pass
