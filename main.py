"""
Zombie Game Leaderboard Server — совместим с Railway/Render
"""
import json
import os
import threading

DATA_FILE = "leaderboard_data.json"
leaderboard = []
lock = threading.Lock()

def load_data():
    global leaderboard
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, "r", encoding="utf-8") as f:
                leaderboard = json.load(f)
        except: leaderboard = []
    else: leaderboard = []

def save_data():
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(leaderboard, f, ensure_ascii=False, indent=2)

load_data()

# Простой WSGI сервер
class Application:
    def __call__(self, environ, start_response):
        path = environ.get("PATH_INFO", "/")
        method = environ.get("REQUEST_METHOD", "GET")

        if method == "OPTIONS":
            start_response("200 OK", [
                ("Content-Type", "text/plain"),
                ("Access-Control-Allow-Origin", "*"),
                ("Access-Control-Allow-Methods", "GET, POST, OPTIONS"),
                ("Access-Control-Allow-Headers", "Content-Type"),
            ])
            return [b""]

        if method == "GET" and path == "/leaderboard":
            with lock:
                leaderboard.sort(key=lambda e: (e.get("wave", 0), e.get("kills", 0)), reverse=True)
                data = leaderboard[:20]
            body = json.dumps(data, ensure_ascii=False).encode("utf-8")
            start_response("200 OK", [
                ("Content-Type", "application/json"),
                ("Access-Control-Allow-Origin", "*"),
                ("Content-Length", str(len(body))),
            ])
            return [body]

        if method == "POST" and path == "/submit":
            try:
                content_length = int(environ.get("CONTENT_LENGTH", 0))
                body_raw = environ["wsgi.input"].read(content_length)
                data = json.loads(body_raw.decode("utf-8"))
                name = data.get("name", "Аноним")
                wave = data.get("wave", 1)
                kills = data.get("kills", 0)
                money = data.get("money", 0)
                hats = data.get("hats", 0)
                platform = data.get("platform", "PC")

                with lock:
                    existing = next((e for e in leaderboard if e.get("name") == name), None)
                    if existing:
                        if wave > existing.get("wave", 0):
                            existing.update({"wave": wave, "kills": kills, "money": money, "hats": hats, "platform": platform})
                    else:
                        leaderboard.append({"name": name, "wave": wave, "kills": kills, "money": money, "hats": hats, "platform": platform})
                    save_data()

                resp = json.dumps({"status": "ok"}).encode("utf-8")
                start_response("200 OK", [
                    ("Content-Type", "application/json"),
                    ("Access-Control-Allow-Origin", "*"),
                    ("Content-Length", str(len(resp))),
                ])
                return [resp]
            except Exception as e:
                start_response("400 Bad Request", [("Content-Type", "text/plain")])
                return [str(e).encode()]

        start_response("404 Not Found", [("Content-Type", "text/plain")])
        return [b"Not Found"]

app = Application()

# Для локального запуска
if __name__ == "__main__":
    from wsgiref.simple_server import make_server
    PORT = int(os.environ.get("PORT", 8080))
    httpd = make_server("", PORT, app)
    print(f"🚀 Server on port {PORT}")
    httpd.serve_forever()
