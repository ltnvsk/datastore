"""
ELT 2: Перекладка данных из STG в DDS

Данные из stg.posts грузятся в таблицы Data Vault:
  - dds.hub_user     (хаб пользователей по бизнес-ключу userId)
  - dds.hub_post     (хаб постов по бизнес-ключу id)
  - dds.link_user_post (связь пользователя и поста)
  - dds.sat_post     (сателлит с телом и заголовком)

Пояснения:
  - По хабам и линкам только вставка, игнорируем дубли по hash_key
  - по саттелиту только если hash_diff изменился добавляем новую запись
"""

import hashlib
import psycopg2
from config import DB_URL

RECORD_SOURCE = "REST_API:jsonplaceholder.typicode.com/posts"


def md5(value: str) -> str:
    return hashlib.md5(value.encode("utf-8")).hexdigest()


def load_hubs_and_links(cur) -> None:
    """Загружает данные в hub_user, hub_post и link_user_post."""
    # hub_user: уникальные пользователи
    cur.execute("""
        INSERT INTO dds.hub_user (user_hash_key, user_id, record_source)
        SELECT DISTINCT
            md5('USER:' || s.user_id::text),
            s.user_id,
            %s
        FROM stg.posts s
        ON CONFLICT (user_hash_key) DO NOTHING
    """, (RECORD_SOURCE,))

    user_count = cur.rowcount
    print(f"  hub_user: добавлено {user_count} новых записей")

    # hub_post: уникальные посты
    cur.execute("""
        INSERT INTO dds.hub_post (post_hash_key, post_id, record_source)
        SELECT DISTINCT
            md5('POST:' || s.post_id::text),
            s.post_id,
            %s
        FROM stg.posts s
        ON CONFLICT (post_hash_key) DO NOTHING
    """, (RECORD_SOURCE,))

    post_count = cur.rowcount
    print(f"  hub_post: добавлено {post_count} новых записей")

    # link_user_post: линк пользователя и поста
    cur.execute("""
        INSERT INTO dds.link_user_post (link_hash_key, user_hash_key, post_hash_key, record_source)
        SELECT DISTINCT
            md5('LINK:' || s.user_id::text || '|' || s.post_id::text),
            md5('USER:' || s.user_id::text),
            md5('POST:' || s.post_id::text),
            %s
        FROM stg.posts s
        ON CONFLICT (link_hash_key) DO NOTHING
    """, (RECORD_SOURCE,))

    link_count = cur.rowcount
    print(f"  link_user_post: добавлено {link_count} новых записей")


def load_satellite(cur) -> None:
    """Загружает данные в sat_post (сателлит с атрибутами поста).

    Добавляет запись только если поменялся hash_diff - используем left_join с текущим саттелитом
    """
    cur.execute("""
        INSERT INTO dds.sat_post (post_hash_key, hash_diff, title, body, record_source)
        SELECT
            h.post_hash_key,
            s.hash_diff,
            s.title,
            s.body,
            %s
        FROM stg.posts s
        JOIN dds.hub_post h
            ON h.post_id = s.post_id
        LEFT JOIN dds.sat_post sp
            ON sp.post_hash_key = h.post_hash_key
            AND sp.load_date = (
                SELECT MAX(sp2.load_date)
                FROM dds.sat_post sp2
                WHERE sp2.post_hash_key = h.post_hash_key
            )
        WHERE sp.hash_diff IS NULL
           OR sp.hash_diff != s.hash_diff
    """, (RECORD_SOURCE,))

    sat_count = cur.rowcount
    print(f"  sat_post: добавлено новых записей: {sat_count}")


def main():
    print("ELT2: Начало")

    conn = psycopg2.connect(DB_URL)
    try:
        with conn.cursor() as cur:
            load_hubs_and_links(cur)
            load_satellite(cur)
        conn.commit()
        print("ELT2: Готово")
    finally:
        conn.close()


if __name__ == "__main__":
    main()
