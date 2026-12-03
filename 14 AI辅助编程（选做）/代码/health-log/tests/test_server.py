"""迭代 10：先写检查，再谈功能。

这些检查只测服务端——因为它是有状态的那一半：数据怎么写、冲突怎么判、坏数据怎么拒。
页面那一半靠手点（截图在 shots/ 里）。

跑法：python -m unittest discover -s tests -v
"""

import os
import sqlite3
import sys
import tempfile
import threading
import unittest
import urllib.request
from http.server import ThreadingHTTPServer

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import server  # noqa: E402


class CleanEntryTest(unittest.TestCase):
    """一条记录进来，该收的收，该拒的拒。"""

    def test_accepts_complete_entry(self):
        entry = server.clean_entry({
            "date": "2026-11-27", "weight": "62.5", "sleep": "7.5",
            "sport": "跑步", "sportMin": "40", "note": " 早上空腹 ",
        })
        self.assertEqual(entry["date"], "2026-11-27")
        self.assertEqual(entry["weight"], 62.5)
        self.assertEqual(entry["sleep"], 7.5)
        self.assertEqual(entry["sportMin"], 40)
        self.assertEqual(entry["note"], "早上空腹")
        self.assertTrue(entry["id"])
        self.assertTrue(entry["updatedAt"])

    def test_empty_numbers_become_null(self):
        entry = server.clean_entry({"date": "2026-11-27", "weight": "", "sleep": None})
        self.assertIsNone(entry["weight"])
        self.assertIsNone(entry["sleep"])

    def test_rejects_bad_date(self):
        with self.assertRaises(ValueError) as ctx:
            server.clean_entry({"date": "11/27/2026"})
        self.assertIn("date", str(ctx.exception))

    def test_rejects_non_numeric_weight(self):
        with self.assertRaises(ValueError) as ctx:
            server.clean_entry({"date": "2026-11-27", "weight": "六十二"})
        self.assertIn("weight", str(ctx.exception))

    def test_rejects_negative_sleep(self):
        with self.assertRaises(ValueError):
            server.clean_entry({"date": "2026-11-27", "sleep": -1})

    def test_rejects_fractional_sport_minutes(self):
        with self.assertRaises(ValueError) as ctx:
            server.clean_entry({"date": "2026-11-27", "sportMin": 40.5})
        self.assertIn("整数", str(ctx.exception))


class DatabaseTest(unittest.TestCase):
    """库里的行为：幂等写入、旧数据不盖新数据。"""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.original_path = server.DB_PATH
        server.DB_PATH = os.path.join(self.tmp.name, "test.db")
        server.init_db()
        self.conn = server.connect()

    def tearDown(self):
        self.conn.close()
        server.DB_PATH = self.original_path
        self.tmp.cleanup()

    def test_same_id_written_twice_keeps_one_row(self):
        entry = {"id": "abc", "date": "2026-11-27", "weight": 62.5,
                 "updatedAt": "2026-11-27T10:00:00+00:00"}
        server.upsert_entries(self.conn, [entry])
        server.upsert_entries(self.conn, [dict(entry, weight=62.4,
                                               updatedAt="2026-11-27T11:00:00+00:00")])
        rows = server.list_entries(self.conn)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["weight"], 62.4)

    def test_older_update_does_not_overwrite_newer(self):
        entry = {"id": "abc", "date": "2026-11-27", "weight": 62.5,
                 "updatedAt": "2026-11-27T11:00:00+00:00"}
        server.upsert_entries(self.conn, [entry])
        server.upsert_entries(self.conn, [dict(entry, weight=59.0,
                                               updatedAt="2026-11-27T09:00:00+00:00")])
        rows = server.list_entries(self.conn)
        self.assertEqual(rows[0]["weight"], 62.5)


class ApiTest(unittest.TestCase):
    """接口这一层：POST 进来，GET 出来，DELETE 掉。"""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        cls.original_path = server.DB_PATH
        server.DB_PATH = os.path.join(cls.tmp.name, "api.db")
        server.init_db()
        cls.httpd = ThreadingHTTPServer(("127.0.0.1", 0), server.Handler)
        cls.port = cls.httpd.server_address[1]
        cls.thread = threading.Thread(target=cls.httpd.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.httpd.shutdown()
        cls.httpd.server_close()
        server.DB_PATH = cls.original_path
        cls.tmp.cleanup()

    def url(self, path):
        return f"http://127.0.0.1:{self.port}{path}"

    def post(self, payload):
        import json
        data = json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(self.url("/api/entries"), data=data,
                                     headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req) as res:
            import json as j
            return j.loads(res.read().decode("utf-8"))

    def get(self, path):
        import json
        with urllib.request.urlopen(self.url(path)) as res:
            return json.loads(res.read().decode("utf-8"))

    def test_post_then_get(self):
        result = self.post({"entries": [{"id": "e1", "date": "2026-11-27", "weight": 62.5}]})
        self.assertEqual(result["saved"], 1)
        listing = self.get("/api/entries")
        self.assertEqual(listing["version"], 1)
        self.assertTrue(any(e["id"] == "e1" for e in listing["entries"]))

    def test_post_rejects_bad_entry(self):
        import urllib.error
        with self.assertRaises(urllib.error.HTTPError) as ctx:
            self.post({"entries": [{"date": "昨天"}]})
        self.assertEqual(ctx.exception.code, 400)
        ctx.exception.close()  # 不关掉会留下未读的响应体，Windows 上还会报 ResourceWarning

    def test_delete_removes_entry(self):
        self.post({"entries": [{"id": "e2", "date": "2026-11-26", "weight": 63.1}]})
        req = urllib.request.Request(self.url("/api/entries/e2"), method="DELETE")
        with urllib.request.urlopen(req) as res:
            res.read()
        listing = self.get("/api/entries")
        self.assertFalse(any(e["id"] == "e2" for e in listing["entries"]))


if __name__ == "__main__":
    unittest.main()
