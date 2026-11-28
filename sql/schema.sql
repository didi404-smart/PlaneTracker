-- Страны, за воздушным пространством которых мы следим
CREATE TABLE IF NOT EXISTS countries (
    id      SERIAL PRIMARY KEY,
    name    VARCHAR(100) NOT NULL UNIQUE,
    south   DOUBLE PRECISION NOT NULL,
    north   DOUBLE PRECISION NOT NULL,
    west    DOUBLE PRECISION NOT NULL,
    east    DOUBLE PRECISION NOT NULL
);

-- Самолёты, замеченные в воздушном пространстве этих стран
CREATE TABLE IF NOT EXISTS aeroplanes (
    id              SERIAL PRIMARY KEY,
    country_id      INTEGER NOT NULL REFERENCES countries (id) ON DELETE CASCADE,
    icao24          VARCHAR(10) NOT NULL,
    callsign        VARCHAR(20) NOT NULL,
    origin_country  VARCHAR(100) NOT NULL,
    speed           DOUBLE PRECISION NOT NULL,
    altitude        DOUBLE PRECISION NOT NULL,
    on_ground       BOOLEAN NOT NULL,
    UNIQUE (country_id, icao24)
);