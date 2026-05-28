"""
ELT 1
"""

import hashlib
import requests
import psycopg2
from config import DB_URL, API_URL


def compute_hash_diff(title: str, body: str) -> str:
    raw = f"{title}|{body}"
    return hashlib.md5(raw.encode("utf-8")).hexdigest()


def fetch_posts() -> list[dict]:
    response = requests.get(API_URL, timeout=30)
    response.raise_for_status()
    return response.json()


def load_to_stg(posts: list[dict]) -> None:
    conn = psycopg2.connect(DB_URL)
    try:
        with conn.cursor() as cur:
            cur.execute("TRUNCATE TABLE stg.posts")

            rows = []
            for post in posts:
                hash_diff = compute_hash_diff(
                    post.get("title", ""),
                    post.get("body", "")
                )
                rows.append((
                    post["userId"],
                    post["id"],
                    post.get("title"),
                    post.get("body"),
                    hash_diff,
                ))

            insert_sql = """
                INSERT INTO stg.posts (user_id, post_id, title, body, hash_diff)
                VALUES (%s, %s, %s, %s, %s)
            """
            cur.executemany(insert_sql, rows)

        conn.commit()
        print(f"ELT1: В stg.postst загрузили записей: {len(rows)}")
    finally:
        conn.close()


def main():
    print("ELT1: Начало работы")
    posts = fetch_posts()
    print(f"ELT1: Из апи {len(posts)} записей")
    load_to_stg(posts)
    print("ELT1: Готово")


if __name__ == "__main__":
    main()
