from typing import Any, Dict, List
import psycopg2
from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT
from src.aeroplane import Aeroplane
from src.api import AeroplanesAPI


def create_database(db_name: str, params: Dict[str, Any]) -> None:
    """Создает базу данных PostgreSQL, если она не существует."""
    conn = psycopg2.connect(dbname="postgres", **params)
    conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
    with conn.cursor() as cur:
        cur.execute("SELECT 1 FROM pg_database WHERE datname = %s", (db_name,))
        if not cur.fetchone():
            cur.execute(f"CREATE DATABASE {db_name}")
    conn.close()


def create_tables(db_name: str, params: Dict[str, Any]) -> None:
    """Создает таблицы countries и aeroplanes."""
    conn = psycopg2.connect(dbname=db_name, **params)
    with conn:
        with conn.cursor() as cur:
            cur.execute("""
                CREATE TABLE IF NOT EXISTS countries (
                    country_id SERIAL PRIMARY KEY,
                    country_name VARCHAR(100) UNIQUE NOT NULL,
                    lamin FLOAT NOT NULL,
                    lamax FLOAT NOT NULL,
                    lomin FLOAT NOT NULL,
                    lomax FLOAT NOT NULL
                )
            """)
            cur.execute("""
                CREATE TABLE IF NOT EXISTS aeroplanes (
                    aeroplane_id SERIAL PRIMARY KEY,
                    callsign VARCHAR(50) NOT NULL,
                    origin_country VARCHAR(100) NOT NULL,
                    velocity FLOAT NOT NULL,
                    altitude FLOAT NOT NULL,
                    country_id INT REFERENCES countries(country_id) ON DELETE CASCADE
                )
            """)
    conn.close()


def save_data_to_database(countries: List[str], db_name: str, params: Dict[str, Any]) -> None:
    """Собирает данные по списку стран через API и сохраняет в таблицы БД."""
    api = AeroplanesAPI()
    conn = psycopg2.connect(dbname=db_name, **params)

    with conn:
        with conn.cursor() as cur:
            cur.execute("TRUNCATE TABLE aeroplanes, countries RESTART IDENTITY CASCADE")

            for country in countries:
                print(f"Получаем данные для страны: {country}...")
                bbox = api.get_country_bbox(country)
                if not bbox or len(bbox) < 4:
                    print(f"Не удалось получить координаты для {country}, пропускаем.")
                    continue

                cur.execute(
                    """
                    INSERT INTO countries (country_name, lamin, lamax, lomin, lomax)
                    VALUES (%s, %s, %s, %s, %s)
                    RETURNING country_id
                    """,
                    (country, float(bbox[0]), float(bbox[1]), float(bbox[2]), float(bbox[3]))
                )
                row = cur.fetchone()
                if not row:
                    continue
                country_id = row[0]

                raw_planes = api.get_aeroplanes_by_bbox(bbox)
                aeroplanes = Aeroplane.cast_to_object_list(raw_planes)

                for plane in aeroplanes:
                    cur.execute(
                        """
                        INSERT INTO aeroplanes (callsign, origin_country, velocity, altitude, country_id)
                        VALUES (%s, %s, %s, %s, %s)
                        """,
                        (plane.callsign, plane.origin_country, plane.velocity, plane.altitude, country_id)
                    )
                print(f"  -> Добавлено самолетов: {len(aeroplanes)}")

    conn.close()
