-- ============================================================
-- DDL скрипты для создания таблиц в слоях STG и DDS
-- Методология Data Vault 2.0
-- Источник: https://jsonplaceholder.typicode.com/posts/
-- ============================================================

-- ==================== Схемы ====================

CREATE SCHEMA IF NOT EXISTS stg;
CREATE SCHEMA IF NOT EXISTS dds;

-- ==================== Слой STG (Staging) ====================

DROP TABLE IF EXISTS stg.posts;

CREATE TABLE stg.posts (
    user_id     INTEGER          NOT NULL,
    post_id     INTEGER          NOT NULL,
    title       TEXT,
    body        TEXT,
    loaded_at   TIMESTAMP        NOT NULL DEFAULT NOW(),
    hash_diff   VARCHAR(32)      NOT NULL,
    PRIMARY KEY (post_id)
);

-- ==================== Слой DDS (Data Vault 2.0) ====================

-- Хеш-функции используются для идентификации записей.
-- hash_key = MD5(бизнес-ключ) — суррогатный ключ хаба/линка
-- hash_diff = MD5(атрибуты) — для отслеживания изменений в сателлитах

-- -------------------- Hub: hub_user --------------------
-- Хранит уникальные бизнес-ключи пользователей (userId)

DROP TABLE IF EXISTS dds.hub_user;

CREATE TABLE dds.hub_user (
    user_hash_key  VARCHAR(32)   NOT NULL,
    user_id        INTEGER       NOT NULL,
    load_date      TIMESTAMP     NOT NULL DEFAULT NOW(),
    record_source  VARCHAR(100)  NOT NULL,
    PRIMARY KEY (user_hash_key)
);

-- -------------------- Hub: hub_post --------------------
-- Хранит уникальные бизнес-ключи постов (id)

DROP TABLE IF EXISTS dds.hub_post;

CREATE TABLE dds.hub_post (
    post_hash_key  VARCHAR(32)   NOT NULL,
    post_id        INTEGER       NOT NULL,
    load_date      TIMESTAMP     NOT NULL DEFAULT NOW(),
    record_source  VARCHAR(100)  NOT NULL,
    PRIMARY KEY (post_hash_key)
);

-- -------------------- Link: link_user_post --------------------
-- Связь между пользователем и постом (userId <-> id)

DROP TABLE IF EXISTS dds.link_user_post;

CREATE TABLE dds.link_user_post (
    link_hash_key     VARCHAR(32)   NOT NULL,
    user_hash_key     VARCHAR(32)   NOT NULL,
    post_hash_key     VARCHAR(32)   NOT NULL,
    load_date         TIMESTAMP     NOT NULL DEFAULT NOW(),
    record_source     VARCHAR(100)  NOT NULL,
    PRIMARY KEY (link_hash_key)
);

-- -------------------- Satellite: sat_post --------------------
-- Описательные атрибуты поста (title, body)
-- hash_diff позволяет отслеживать изменения данных

DROP TABLE IF EXISTS dds.sat_post;

CREATE TABLE dds.sat_post (
    post_hash_key  VARCHAR(32)   NOT NULL,
    hash_diff      VARCHAR(32)   NOT NULL,
    title          TEXT,
    body           TEXT,
    load_date      TIMESTAMP     NOT NULL DEFAULT NOW(),
    record_source  VARCHAR(100)  NOT NULL,
    PRIMARY KEY (post_hash_key, load_date)
);
