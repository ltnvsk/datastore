## Запуск

```bash
docker-compose up --build
```

Что произойдёт:

1. Поднимется PostgreSQL 16, при первом запуске выполнятся DDL-скрипты (создадутся схемы `stg`, `dds` и таблицы)
2. Поднимется ELT-контейнер, дождётся готовности БД и запустит:
   - **ELT1** — загрузит 100 постов из `https://jsonplaceholder.typicode.com/posts/` в `stg.posts`
   - **ELT2** — переложит данные из STG в DDS (hub_user, hub_post, link_user_post, sat_post)

## Подключение к БД

```
Host: localhost
Port: 5432
DB:   datastore
User: datastore
Pass: datastore
```

## Проверка результата

```sql
SELECT count(*) FROM stg.posts;        -- 100
SELECT count(*) FROM dds.hub_user;     -- 10
SELECT count(*) FROM dds.hub_post;     -- 100
SELECT count(*) FROM dds.link_user_post; -- 100
SELECT count(*) FROM dds.sat_post;     -- 100
```

## Повторный запуск

Чтобы прогрузить данные заново:

```bash
docker-compose up --build elt
```

Чтобы пересоздать БД с нуля:

```bash
docker-compose down -v
docker-compose up --build
```

## Запуск ELT-скриптов локально (без Docker, но бд нужно откуда-то взять)

```bash
pip install -r requirements.txt

# Установим envs
export DB_HOST=localhost
export DB_PORT=5432
export DB_NAME=datastore
export DB_USER=datastore
export DB_PASSWORD=datastore

python elt1_stg.py
python elt2_dds.py
```
