"""The PC side of the Guide, on port 8766 (LAN; the firewall rule allows only the TV).

POST /feedback      pick feedback (watched / didn't like / not interested) from the Guide
GET  /ytfeed?who=X  that person's YouTube row, built by scripts/ytfeeds.py
GET  /lists?who=X   that person's watchlists and "continue watching", built by scripts/watchlists.py


The Guide queues feedback in its own storage and POSTs it to this laptop on start-up and
after each choice. Run this, then open the Guide on the TV; entries are merged into
scripts/history/feedback.json (gitignored), which scripts/recommend.py reads.
Usage: python scripts/collect_feedback.py [seconds]   (default: run until Ctrl+C)
"""
import http.server
import json
import os
import sys
import threading
import urllib.parse

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "history", "feedback.json")
YTFEED = os.path.join(os.path.dirname(os.path.abspath(__file__)), "history", "ytfeed.json")
LISTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "history", "lists.json")


def load(path):
    return json.load(open(path, encoding="utf-8")) if os.path.exists(path) else {}


class Handler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        path, _, query = self.path.partition("?")
        who = urllib.parse.parse_qs(query).get("who", [""])[0]
        if path == "/ytfeed":
            data = load(YTFEED).get(who) or {"at": 0, "v": []}
        elif path == "/lists":
            d = load(LISTS)
            sites, art = d.get("people", {}).get(who, {}), d.get("art", {})
            mine = {t for l in sites.values() for t in l.get("watchlist", []) + l.get("continue", [])}
            data = {"at": d.get("at", 0), "status": d.get("status", {}), "sites": sites,
                    "art": {t: art[t] for t in mine if art.get(t)}}
        else:
            self.send_response(404); self.end_headers(); return
        body = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        if self.path != "/feedback":
            self.send_response(404); self.end_headers(); return
        try:
            items = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))) or b"[]")
            os.makedirs(os.path.dirname(OUT), exist_ok=True)
            data = json.load(open(OUT, encoding="utf-8")) if os.path.exists(OUT) else {}
            for it in items:
                data[it["key"]] = {k: it.get(k) for k in ("v", "title", "who", "t")}
            json.dump(data, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
            print("received", len(items), "->", ", ".join("%s (%s)" % (i.get("title"), i.get("v")) for i in items))
            self.send_response(200)
        except Exception as e:
            print("bad request:", e)
            self.send_response(400)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    srv = http.server.ThreadingHTTPServer(("0.0.0.0", 8766), Handler)
    if len(sys.argv) > 1:
        threading.Timer(float(sys.argv[1]), srv.shutdown).start()
    print("listening on :8766 (Guide feedback, YouTube feeds)")
    srv.serve_forever()
