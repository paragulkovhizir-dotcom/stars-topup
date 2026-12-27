import sqlite3

conn = sqlite3.connect("payments.db", check_same_thread=False)
conn.execute("""
CREATE TABLE IF NOT EXISTS users (
    user_id INTEGER PRIMARY KEY,
    balance INTEGER NOT NULL DEFAULT 0
)
""")
conn.execute("""
CREATE TABLE IF NOT EXISTS payments (
    charge_id TEXT PRIMARY KEY,
    user_id INTEGER NOT NULL,
    stars INTEGER NOT NULL,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
)
""")
conn.commit()


def get_balance(user_id: int) -> int:
    row = conn.execute(
        "SELECT balance FROM users WHERE user_id = ?", (user_id,)
    ).fetchone()
    return row[0] if row else 0


def credit_stars(user_id: int, stars: int, charge_id: str) -> bool:
    try:
        with conn:
            conn.execute(
                "INSERT INTO payments (charge_id, user_id, stars) VALUES (?, ?, ?)",
                (charge_id, user_id, stars),
            )
            conn.execute(
                """
                INSERT INTO users (user_id, balance) VALUES (?, ?)
                ON CONFLICT(user_id) DO UPDATE SET balance = balance + excluded.balance
                """,
                (user_id, stars),
            )
        return True
    except sqlite3.IntegrityError:
        return False
