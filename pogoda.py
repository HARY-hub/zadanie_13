import requests
from datetime import datetime, timedelta
import os

# Przykładowe współrzędne (Warszawa)
LATITUDE = 52.2297
LONGITUDE = 21.0122

RESULT_FILE = "wyniki.txt"


def get_searched_date():
    user_input = input("Podaj datę (YYYY-MM-DD) lub wciśnij Enter aby sprawdzić jutro: ").strip()

    if user_input == "":
        return (datetime.today() + timedelta(days=1)).strftime("%Y-%m-%d")

    try:
        datetime.strptime(user_input, "%Y-%m-%d")
        return user_input
    except ValueError:
        print("Nieprawidłowy format daty!")
        exit(1)


def read_from_file(date):
    if not os.path.exists(RESULT_FILE):
        return None

    with open(RESULT_FILE, "r", encoding="utf-8") as f:
        for line in f:
            stored_date, result = line.strip().split(";")
            if stored_date == date:
                return result

    return None


def save_to_file(date, result):
    with open(RESULT_FILE, "a", encoding="utf-8") as f:
        f.write(f"{date};{result}\n")


def check_rain(date):
    url = (
        "https://api.open-meteo.com/v1/forecast"
        f"?latitude={LATITUDE}"
        f"&longitude={LONGITUDE}"
        "&daily=rain_sum"
        "&timezone=Europe%2FLondon"
        f"&start_date={date}"
        f"&end_date={date}"
    )

    response = requests.get(url)
    data = response.json()

    try:
        rain_sum = data["daily"]["rain_sum"][0]

        if rain_sum > 0.0:
            return "Będzie padać"
        elif rain_sum == 0.0:
            return "Nie będzie padać"
        else:
            return "Nie wiem"

    except (KeyError, IndexError, TypeError):
        return "Nie wiem"


def main():
    date = get_searched_date()

    cached_result = read_from_file(date)
    if cached_result:
        print(f"Wynik z pliku: {cached_result}")
        return

    result = check_rain(date)
    save_to_file(date, result)

    print(result)


if __name__ == "__main__":
    main()