import os

# Настройки подключения к PostgreSQL (совпадают с docker-compose.yml)
DB_HOST = os.getenv("DB_HOST", "db")
DB_PORT = os.getenv("DB_PORT", "5432")
DB_NAME = os.getenv("DB_NAME", "datastore")
DB_USER = os.getenv("DB_USER", "datastore")
DB_PASSWORD = os.getenv("DB_PASSWORD", "datastore")

DB_URL = f"postgresql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

# Источник данных
API_URL = "https://jsonplaceholder.typicode.com/posts/"
