from typing import Any, Dict, List, Tuple
import psycopg2


class DBManager:
    """Класс для управления и выборки данных о самолетах из PostgreSQL."""

    def __init__(self, db_name: str, params: Dict[str, Any]) -> None:
        self.__db_name = db_name
        self.__params = params

    def _execute_query(self, query: str, query_params: Tuple[Any, ...] = ()) -> List[Tuple[Any, ...]]:
        """Вспомогательный метод для выполнения SELECT-запросов."""
        conn = psycopg2.connect(dbname=self.__db_name, **self.__params)
        try:
            with conn.cursor() as cur:
                cur.execute(query, query_params)
                return cur.fetchall()
        finally:
            conn.close()

    def get_countries_and_aeroplanes_count(self) -> List[Tuple[str, int]]:
        """Получает список всех стран и количество самолетов в их воздушных пространствах."""
        query = """
            SELECT c.country_name, COUNT(a.aeroplane_id)
            FROM countries c
            LEFT JOIN aeroplanes a ON c.country_id = a.country_id
            GROUP BY c.country_name
            ORDER BY COUNT(a.aeroplane_id) DESC
        """
        return self._execute_query(query)

    def get_all_aeroplanes(self) -> List[Tuple[str, str, str, float, float]]:
        """Получает список всех воздушных судов с указанием страны наблюдения."""
        query = """
            SELECT c.country_name, a.callsign, a.origin_country, a.velocity, a.altitude
            FROM aeroplanes a
            JOIN countries c ON a.country_id = c.country_id
        """
        return self._execute_query(query)

    def get_avg_speed(self) -> float:
        """Получает среднюю скорость по всем самолетам в БД."""
        query = "SELECT AVG(velocity) FROM aeroplanes"
        result = self._execute_query(query)
        if result and result[0][0] is not None:
            return round(float(result[0][0]), 2)
        return 0.0

    def get_aeroplanes_with_higher_speed(self) -> List[Tuple[str, str, float, float]]:
        """Получает список всех самолетов, у которых скорость выше средней."""
        query = """
            SELECT callsign, origin_country, velocity, altitude
            FROM aeroplanes
            WHERE velocity > (SELECT AVG(velocity) FROM aeroplanes)
            ORDER BY velocity DESC
        """
        return self._execute_query(query)

    def get_aeroplanes_with_keyword(self, keyword: str) -> List[Tuple[str, str, float, float]]:
        """Получает список всех самолетов, в позывном которых содержится переданное слово."""
        query = """
            SELECT callsign, origin_country, velocity, altitude
            FROM aeroplanes
            WHERE callsign ILIKE %s
        """
        return self._execute_query(query, (f"%{keyword.strip()}%",))
