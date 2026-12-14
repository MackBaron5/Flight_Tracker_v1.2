from unittest.mock import MagicMock, patch
from src.db_manager import DBManager


@patch("src.db_manager.psycopg2.connect")
def test_get_countries_and_aeroplanes_count(mock_connect):
    mock_conn = MagicMock()
    mock_cursor = MagicMock()
    mock_cursor.fetchall.return_value = [("France", 500), ("Spain", 300)]
    mock_conn.cursor.return_value.__enter__.return_value = mock_cursor
    mock_connect.return_value = mock_conn

    db = DBManager("test_db", {"user": "postgres"})
    result = db.get_countries_and_aeroplanes_count()
    assert result == [("France", 500), ("Spain", 300)]


@patch("src.db_manager.psycopg2.connect")
def test_get_avg_speed(mock_connect):
    mock_conn = MagicMock()
    mock_cursor = MagicMock()
    mock_cursor.fetchall.return_value = [(165.934,)]
    mock_conn.cursor.return_value.__enter__.return_value = mock_cursor
    mock_connect.return_value = mock_conn

    db = DBManager("test_db", {"user": "postgres"})
    assert db.get_avg_speed() == 165.93


@patch("src.db_manager.psycopg2.connect")
def test_get_aeroplanes_with_keyword(mock_connect):
    mock_conn = MagicMock()
    mock_cursor = MagicMock()
    mock_cursor.fetchall.return_value = [("AFR123", "France", 220.0, 10000.0)]
    mock_conn.cursor.return_value.__enter__.return_value = mock_cursor
    mock_connect.return_value = mock_conn

    db = DBManager("test_db", {"user": "postgres"})
    result = db.get_aeroplanes_with_keyword("AFR")
    assert len(result) == 1
    assert result[0][0] == "AFR123"
