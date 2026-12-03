"""健康记录助手 — 迭代 2 的服务端。

只用 Python 3 标准库：http.server 提供静态文件与 JSON 接口，sqlite3 存数据。
启动：python server.py  （默认 8123 端口）
数据：同目录 health.db

接口
  GET    /api/entries            -> {"version":1,"entries":[...]}
  POST   /api/entries            <- {"entries":[entry,...]}  按 id 幂等 upsert
  DELETE /api/entries/<id>       -> {"ok":true}
  GET    /api/health             -> {"ok":true,"db":"health.db"}

一条 entry 的字段固定为
  id(uuid 字符串) date(YYYY-MM-DD) weight(数字|null) sleep(数字|null)
  sport(字符串) sportMin(整数|null) note(字符串) updatedAt(ISO 字符串)
"""

import json
import os
import re
import sqlite3
import uuid
from datetime import datetime, timezone
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "health.db")
API_VERSION = 1

ENTRY_FIELDS = ("date", "weight", "sleep", "sport", "sportMin", "note", "updatedAt")

SCHEMA = """
CREATE TABLE IF NOT EXISTS entries (
    id          TEXT PRIMARY KEY,
    date        TEXT NOT NULL,
    weight      REAL,
    sleep       REAL,
    sport       TEXT,
    sport_min   INTEGER,
    note        TEXT,
    updated_at  TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_entries_date ON entries(date);
"""


def connect():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with connect() as conn:
        conn.executescript(SCHEMA)


def now_iso():
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def row_to_entry(row):
    return {
        "id": row["id"],
        "date": row["date"],
        "weight": row["weight"],
        "sleep": row["sleep"],
        "sport": row["sport"],
        "sportMin": row["sport_min"],
        "note": row["note"],
        "updatedAt": row["updated_at"],
    }


def list_entries(conn):
    rows = conn.execute(
        "SELECT * FROM entries ORDER BY date DESC, updated_at DESC"
    ).fetchall()
    return [row_to_entry(r) for r in rows]


def clean_entry(raw):
    """把客户端传来的一条记录整理成入库形状；不合法就抛 ValueError。"""
    if not isinstance(raw, dict):
        raise ValueError("entry 必须是对象")

    date = str(raw.get("date", "")).strip()
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", date):
        raise ValueError("date 必须是 YYYY-MM-DD")

    def number(key, integer=False):
        value = raw.get(key)
        if value is None or value == "":
            return None
        try:
            number = float(value)
        except (TypeError, ValueError):
            raise ValueError(f"{key} 必须是数字")
        if integer and not float(number).is_integer():
            raise ValueError(f"{key} 必须是整数")
        if number < 0:
            raise ValueError(f"{key} 不能是负数")
        return int(number) if integer else number

    entry_id = str(raw.get("id") or uuid.uuid4())
    return {
        "id": entry_id,
        "date": date,
        "weight": number("weight"),
        "sleep": number("sleep"),
        "sport": str(raw.get("sport") or ""),
        "sportMin": number("sportMin", integer=True),
        "note": str(raw.get("note") or "").strip(),
        "updatedAt": str(raw.get("updatedAt") or now_iso()),
    }


def upsert_entries(conn, entries):
    saved = []
    for raw in entries:
        entry = clean_entry(raw)
        existing = conn.execute(
            "SELECT updated_at FROM entries WHERE id = ?", (entry["id"],)
        ).fetchone()
        # 冲突规则：同一个 id，后写的（updatedAt 更晚）覆盖先写的
        if existing and existing["updated_at"] > entry["updatedAt"]:
            continue
        conn.execute(
            """INSERT INTO entries (id, date, weight, sleep, sport, sport_min, note, updated_at)
               VALUES (?,?,?,?,?,?,?,?)
               ON CONFLICT(id) DO UPDATE SET
                 date=excluded.date, weight=excluded.weight, sleep=excluded.sleep,
                 sport=excluded.sport, sport_min=excluded.sport_min,
                 note=excluded.note, updated_at=excluded.updated_at""",
            (
                entry["id"], entry["date"], entry["weight"], entry["sleep"],
                entry["sport"], entry["sportMin"], entry["note"], entry["updatedAt"],
            ),
        )
        saved.append(entry)
    conn.commit()
    return saved


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=BASE_DIR, **kwargs)

    def log_message(self, fmt, *args):
        print("[%s] %s" % (self.log_date_time_string(), fmt % args), flush=True)

    # ---------- 工具 ----------

    def send_json(self, payload, status=200):
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def read_json(self):
        length = int(self.headers.get("Content-Length") or 0)
        if length <= 0:
            return {}
        try:
            return json.loads(self.rfile.read(length).decode("utf-8"))
        except json.JSONDecodeError:
            raise ValueError("请求体不是合法 JSON")

    # ---------- 路由 ----------

    def do_GET(self):
        path = urlparse(self.path).path
        if path == "/api/health":
            self.send_json({"ok": True, "db": os.path.basename(DB_PATH)})
            return
        if path == "/api/entries":
            with connect() as conn:
                self.send_json({"version": API_VERSION, "entries": list_entries(conn)})
            return
        super().do_GET()

    def do_POST(self):
        path = urlparse(self.path).path
        if path != "/api/entries":
            self.send_json({"error": "not found"}, 404)
            return
        try:
            payload = self.read_json()
            incoming = payload.get("entries")
            if not isinstance(incoming, list):
                raise ValueError("需要 entries 数组")
            with connect() as conn:
                saved = upsert_entries(conn, incoming)
                self.send_json({"ok": True, "saved": len(saved), "entries": list_entries(conn)})
        except ValueError as err:
            self.send_json({"error": str(err)}, 400)

    def do_DELETE(self):
        path = urlparse(self.path).path
        match = re.fullmatch(r"/api/entries/([^/]+)", path)
        if not match:
            self.send_json({"error": "not found"}, 404)
            return
        entry_id = match.group(1)
        with connect() as conn:
            conn.execute("DELETE FROM entries WHERE id = ?", (entry_id,))
            conn.commit()
            self.send_json({"ok": True, "entries": list_entries(conn)})


def main(port=8123):
    init_db()
    server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    print(f"健康记录助手已启动：http://127.0.0.1:{port}/  （数据库 {DB_PATH}）", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n已停止", flush=True)


if __name__ == "__main__":
    import sys

    main(int(sys.argv[1]) if len(sys.argv) > 1 else 8123)
