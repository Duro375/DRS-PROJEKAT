-- PostgreSQL sema za drs projekat

BEGIN;

-- ENUM tipovi
CREATE TYPE user_role    AS ENUM ('reader', 'author', 'admin');
CREATE TYPE trail_type   AS ENUM ('loop', 'one_way', 'summit_climb', 'ridge', 'riverside');
CREATE TYPE season       AS ENUM ('spring', 'summer', 'autumn', 'winter', 'year_round');
CREATE TYPE time_of_day  AS ENUM ('morning', 'noon', 'afternoon');
CREATE TYPE difficulty   AS ENUM ('easy', 'moderate', 'hard');
CREATE TYPE weather      AS ENUM ('sunny', 'cloudy', 'rainy', 'snowy', 'foggy');

-- User ("user" je rezervisana reč, zato množina)
CREATE TABLE users (
    id              INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    first_name      VARCHAR(50)  NOT NULL,
    last_name       VARCHAR(50)  NOT NULL,
    email           VARCHAR(255) NOT NULL UNIQUE,
    birth_date      DATE,
    gender          VARCHAR(1),
    country         VARCHAR(100),
    street          VARCHAR(150),
    street_number   VARCHAR(20),
    role            user_role    NOT NULL DEFAULT 'reader',
    password_hash   VARCHAR(255) NOT NULL,
    image_id        VARCHAR(255)             
);

-- Staze
CREATE TABLE trails (
    id                      INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    user_id                 INTEGER REFERENCES users(id) ON DELETE SET NULL,
    name                    VARCHAR(200) NOT NULL,
    mountain_range          VARCHAR(100) NOT NULL,
    trail_type              trail_type   NOT NULL,
    length_km               NUMERIC(6,2) NOT NULL CHECK (length_km > 0),
    total_ascent_m          INTEGER      NOT NULL CHECK (total_ascent_m >= 0),
    highest_point_m         INTEGER      NOT NULL,
    highest_point_latitude  NUMERIC(9,6) CHECK (highest_point_latitude BETWEEN -90 AND 90),
    highest_point_longitude NUMERIC(9,6) CHECK (highest_point_longitude BETWEEN -180 AND 180),
    recommended_season      season,
    start_time_of_day       time_of_day,
    estimated_duration_min  INTEGER      CHECK (estimated_duration_min > 0),
    difficulty              difficulty   NOT NULL,
    recommended_group_size  SMALLINT     CHECK (recommended_group_size > 0),
    required_equipment      TEXT,
    route_description       TEXT,
    image_id                VARCHAR(255)
);

-- Tag
CREATE TABLE tags (
    id      INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name    VARCHAR(50) NOT NULL UNIQUE
);

-- Tag-Staza
CREATE TABLE trail_tags (
    trail_id    INTEGER NOT NULL REFERENCES trails(id) ON DELETE CASCADE,
    tag_id      INTEGER NOT NULL REFERENCES tags(id)   ON DELETE CASCADE,
    PRIMARY KEY (trail_id, tag_id)
);

-- Ocene
CREATE TABLE ratings (
    user_id     INTEGER  NOT NULL REFERENCES users(id)  ON DELETE CASCADE,
    trail_id    INTEGER  NOT NULL REFERENCES trails(id) ON DELETE CASCADE,
    rating      SMALLINT NOT NULL CHECK (rating BETWEEN 1 AND 5),
    PRIMARY KEY (user_id, trail_id)
);

-- Komentar
CREATE TABLE comments (
    id          INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    user_id     INTEGER      NOT NULL REFERENCES users(id)  ON DELETE CASCADE,
    trail_id    INTEGER      NOT NULL REFERENCES trails(id) ON DELETE CASCADE,
    title       VARCHAR(100) NOT NULL,
    body        TEXT         NOT NULL,
    image_id    VARCHAR(255),
    UNIQUE (user_id, trail_id)
);

-- Dnevnik prelaska
CREATE TABLE hike_logs (
    user_id         INTEGER NOT NULL REFERENCES users(id)  ON DELETE CASCADE,
    trail_id        INTEGER NOT NULL REFERENCES trails(id) ON DELETE CASCADE,
    hike_date       DATE    NOT NULL,
    duration_min    INTEGER      CHECK (duration_min > 0),
    distance_km     NUMERIC(6,2) CHECK (distance_km >= 0),
    weather         weather,
    image_id        VARCHAR(255),
    PRIMARY KEY (user_id, trail_id, hike_date)
);

-- Omiljene staze
CREATE TABLE favorite_trails (
    user_id     INTEGER NOT NULL REFERENCES users(id)  ON DELETE CASCADE,
    trail_id    INTEGER NOT NULL REFERENCES trails(id) ON DELETE CASCADE,
    PRIMARY KEY (user_id, trail_id)
);

-- Indeksi za strane ključeve koje primarni ključevi ne pokrivaju
-- Ubrzava trazenje malo
CREATE INDEX idx_trails_user_id          ON trails(user_id);
CREATE INDEX idx_trail_tags_tag_id       ON trail_tags(tag_id);
CREATE INDEX idx_ratings_trail_id        ON ratings(trail_id);
CREATE INDEX idx_comments_trail_id       ON comments(trail_id);
CREATE INDEX idx_hike_logs_trail_id      ON hike_logs(trail_id);
CREATE INDEX idx_favorite_trails_trail_id ON favorite_trails(trail_id);

-- Početni tagovi
INSERT INTO tags (name) VALUES
    ('marked_trail'),
    ('water_source'),
    ('mountain_lodge'),
    ('child_friendly'),
    ('pets_allowed');

COMMIT;