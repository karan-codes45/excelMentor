import sqlite3
from contextlib import closing

from config import DB_PATH


def log_chat(question: str, answer: str, score: float) -> None:
    with closing(sqlite3.connect(DB_PATH)) as con, con:
        con.execute("""CREATE TABLE IF NOT EXISTS chats (
            id INTEGER PRIMARY KEY, created TEXT DEFAULT CURRENT_TIMESTAMP,
            question TEXT, answer TEXT, score REAL)""")
        con.execute("INSERT INTO chats (question, answer, score) VALUES (?, ?, ?)",
                    (question, answer, score))
