from unittest.mock import MagicMock, patch
from src.db_creator import create_database, create_tables, save_data_to_database


@patch("src.db_creator.psycopg2.connect")
def test_create_database_new(mock_connect):
    mock_conn = MagicMock()
    mock_cursor = MagicMock()
    mock_cursor.fetchone.return_value = None
    mock_conn.cursor.return_value.__enter__.return_value = mock_cursor
    mock_connect.return_value = mock_conn

    create_database("test_db", {"user": "postgres"})

    assert mock_cursor.execute.call_count == 2
    mock_conn.close.assert_called_once()


@patch("src.db_creator.psycopg2.connect")
def test_create_tables(mock_connect):
    mock_conn = MagicMock()
    mock_cursor = MagicMock()
    mock_conn.cursor.return_value.__enter__.return_value = mock_cursor
    mock_connect.return_value = mock_conn

    create_tables("test_db", {"user": "postgres"})

    assert mock_cursor.execute.call_count == 2
    mock_conn.close.assert_called_once()


@patch("src.db_creator.AeroplanesAPI")
@patch("src.db_creator.psycopg2.connect")
def test_save_data_to_database(mock_connect, mock_api_cls):
    mock_conn = MagicMock()
    mock_cursor = MagicMock()
    mock_cursor.fetchone.return_value = (1,)
    mock_conn.cursor.return_value.__enter__.return_value = mock_cursor
    mock_connect.return_value = mock_conn

    mock_api = MagicMock()
    mock_api.get_country_bbox.side_effect = [
        ["36.0", "43.8", "-9.3", "3.3"],
        None,
    ]
    mock_api.get_aeroplanes_by_bbox.return_value = [
        [
            "abc123", "IBE123", "Spain", 1600000, 1600000,
            -3.7, 40.4, 9000.0, False, 220.0, 90.0, 0.0, None, 9100.0
        ]
    ]
    mock_api_cls.return_value = mock_api

    save_data_to_database(["Spain", "UnknownCountry"], "test_db", {"user": "postgres"})

    assert mock_api.get_country_bbox.call_count == 2
    assert mock_api.get_aeroplanes_by_bbox.call_count == 1
    mock_conn.close.assert_called_once()
