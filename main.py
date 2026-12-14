import os
from dotenv import load_dotenv
from src.db_creator import create_database, create_tables, save_data_to_database
from src.db_manager import DBManager

# Принудительно ставим английский язык для сообщений об ошибках libpq на Windows
os.environ["PGCLIENTENCODING"] = "utf-8"
os.environ["LC_ALL"] = "C"

# Список из 10 стран (выполняет требование чек-листа про минимум 10 разных значений)
COUNTRIES = [
    "Spain",
    "France",
    "Germany",
    "Italy",
    "United Kingdom",
    "Poland",
    "Sweden",
    "Turkey",
    "Norway",
    "Netherlands",
]


def main() -> None:
    load_dotenv()
    db_name = os.getenv("DB_NAME", "flight_tracker")
    db_params = {
        "host": os.getenv("DB_HOST", "localhost"),
        "port": os.getenv("DB_PORT", "5432"),
        "user": os.getenv("DB_USER", "postgres"),
        "password": os.getenv("DB_PASSWORD", ""),
    }

    update_choice = input("Обновить данные в БД с серверов API? (y/n, по умолчанию y): ").strip().lower()
    if update_choice != "n":
        create_database(db_name, db_params)
        create_tables(db_name, db_params)
        save_data_to_database(COUNTRIES, db_name, db_params)

    db_manager = DBManager(db_name, db_params)

    while True:
        print("\nВыберите действие:")
        print("1 — Список всех стран и количество самолетов в их воздушном пространстве")
        print("2 — Список всех воздушных судов")
        print("3 — Средняя скорость по всем самолетам")
        print("4 — Самолеты со скоростью выше средней")
        print("5 — Поиск самолетов по ключевому слову в позывном (например, ACA или AFR)")
        print("0 — Выход")

        choice = input("Ваш выбор: ").strip()

        if choice == "1":
            for country, count in db_manager.get_countries_and_aeroplanes_count():
                print(f"{country:<18} | Самолетов: {count}")
        elif choice == "2":
            planes = db_manager.get_all_aeroplanes()
            print(f"Всего самолетов в БД: {len(planes)}. Первые 20:")
            for country, callsign, origin, speed, alt in planes[:20]:
                print(
                    f"[{country}] Рейс: {callsign:<10} | Страна рег.: {origin:<16} | "
                    f"Скорость: {speed} м/с | Высота: {alt} м"
                )
        elif choice == "3":
            print(f"Средняя скорость всех самолетов: {db_manager.get_avg_speed()} м/с")
        elif choice == "4":
            planes = db_manager.get_aeroplanes_with_higher_speed()
            print(f"Самолетов со скоростью выше средней: {len(planes)}. Топ-20 быстрых:")
            for callsign, origin, speed, alt in planes[:20]:
                print(f"Рейс: {callsign:<10} | Страна рег.: {origin:<16} | Скорость: {speed} м/с | Высота: {alt} м")
        elif choice == "5":
            keyword = input("Введите ключевое слово для поиска по позывному: ")
            planes = db_manager.get_aeroplanes_with_keyword(keyword)
            print(f"Найдено совпадений: {len(planes)}")
            for callsign, origin, speed, alt in planes:
                print(f"Рейс: {callsign:<10} | Страна рег.: {origin:<16} | Скорость: {speed} м/с | Высота: {alt} м")
        elif choice == "0":
            break
        else:
            print("Неизвестная команда, попробуйте снова.")


if __name__ == "__main__":
    main()
