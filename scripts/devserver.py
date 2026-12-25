"""Local preview server for the TV apps (browser only, never used on the TV).

Serves apps/ on http://127.0.0.1:8765 and proxies the public feeds the Guide reads
(YouTube, Nebula, Dropout), because browsers block those cross-origin requests
(the TV app fetches them directly).
Usage: python scripts/devserver.py [--sample]
  --sample  serve only the committed sample data (hides household.js, channels.js, recs.js, art.js)
"""
import http.server
import os
import sys
import urllib.request

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "apps")
PROXY = {
    "/ytfeed?": "https://www.youtube.com/feeds/videos.xml?",
    "/nebula/": "https://content.api.nebula.app/",
    "/dropout/": "https://watch.dropout.tv/",
    "/pcfeed?": "http://127.0.0.1:8766/ytfeed?",  # scripts/collect_feedback.py on this PC
    "/pclists?": "http://127.0.0.1:8766/lists?",
}
SAMPLE = "--sample" in sys.argv
MINE = {"household.js", "channels.js", "recs.js", "art.js"}


class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **kw):
        super().__init__(*a, directory=ROOT, **kw)

    def do_GET(self):
        pre = next((k for k in PROXY if self.path.startswith(k)), None)
        if SAMPLE and self.path.split("?")[0].rsplit("/", 1)[-1] in MINE:
            return self.send_error(404)
        if not pre:
            return super().do_GET()
        url = PROXY[pre] + self.path[len(pre):]
        ctype = "text/xml; charset=utf-8"
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=15) as r:
                body, code = r.read(), r.status
                ctype = r.headers.get("Content-Type", ctype)
        except urllib.error.HTTPError as e:
            body, code = b"", e.code
        except Exception:
            body, code = b"", 502
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.end_headers()
        self.wfile.write(body)


if __name__ == "__main__":
    http.server.ThreadingHTTPServer(("127.0.0.1", 8765), Handler).serve_forever()
