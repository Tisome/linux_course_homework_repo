"""看一眼服务端库里到底存了什么。

用法：python query_entries.py
只读，不改数据；就是开发时用来核对"页面上的东西真的进库了"。
"""

import os
import sqlite3

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "health.db")

COLUMNS = ("date", "weight", "sleep", "sport", "sport_min", "note", "updated_at")


def main():
    if not os.path.exists(DB_PATH):
        print(f"没有找到 {DB_PATH}，先启动一次 server.py")
        return

    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    rows = conn.execute(
        "SELECT * FROM entries ORDER BY date DESC, updated_at DESC"
    ).fetchall()

    print(f"数据库：{DB_PATH}")
    print(f"记录数：{len(rows)}\n")
    print(f"{'date':<12}{'weight':>7}{'sleep':>7}{'sport':>8}{'sport_min':>10}  note")
    print("-" * 58)
    for row in rows:
        print(
            f"{row['date']:<12}"
            f"{(row['weight'] if row['weight'] is not None else '-'):>7}"
            f"{(row['sleep'] if row['sleep'] is not None else '-'):>7}"
            f"{(row['sport'] or '-'):>8}"
            f"{(row['sport_min'] if row['sport_min'] is not None else '-'):>10}"
            f"  {row['note'] or ''}"
        )
    conn.close()


if __name__ == "__main__":
    main()
