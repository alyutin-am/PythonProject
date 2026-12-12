from typing import Any, Dict, List, cast

from src.processing import filter_by_state, sort_by_date
from src.readers import read_csv_transactions, read_excel_transactions
from src.search import process_bank_search
from src.utils import get_transactions
from src.widget import get_date, mask_account_card


def get_user_choice(prompt: str, valid_options: List[str]) -> str:
    """Вспомогательная функция для валидации ввода пользователя (приводит к нижнему регистру)."""
    while True:
        user_input = input(prompt).strip().lower()
        if user_input in valid_options:
            return user_input
        print(f"Некорректный ввод. Пожалуйста, выберите из: {', '.join(valid_options)}")


def main() -> None:
    """
    Основная функция программы. Связывает модули чтения, фильтрации, сортировки и вывода.
    """
    print("Привет! Добро пожаловать в программу работы с банковскими транзакциями.")
    print("Выберите необходимый пункт меню:")
    print("1. Получить информацию о транзакциях из JSON-файла")
    print("2. Получить информацию о транзакциях из CSV-файла")
    print("3. Получить информацию о транзакциях из XLSX-файла")
    choice = get_user_choice("Введите номер пункта (1/2/3): ", ["1", "2", "3"])
    if choice == "1":
        print("Для обработки выбран JSON-файл.")
        file_path = input("Введите путь к JSON-файлу: ").strip()
        transactions = get_transactions(file_path)
    elif choice == "2":
        print("Для обработки выбран CSV-файл.")
        file_path = input("Введите путь к CSV-файлу: ").strip()
        transactions = read_csv_transactions(file_path)
    else:
        print("Для обработки выбран XLSX-файл.")
        file_path = input("Введите путь к XLSX-файлу: ").strip()
        transactions = read_excel_transactions(file_path)
    if not transactions:
        print("Не удалось загрузить данные или файл пуст.")
        return
    valid_states = ["EXECUTED", "CANCELED", "PENDING"]
    print("Введите статус, по которому необходимо выполнить фильтрацию.")
    print(f"Доступные для фильтровки статусы: {', '.join(valid_states)}")
    while True:
        state_input = input("Статус: ").strip().upper()  # Приводим к верхнему регистру
        if state_input in valid_states:
            break
        print(f'Статус операции "{state_input}" недоступен.')
    filtered_data = cast(List[Dict[str, Any]], filter_by_state(transactions, state_input))
    print(f'Операции отфильтрованы по статусу "{state_input}"')
    sort_choice = get_user_choice("Отсортировать операции по дате? Да/Нет: ", ["да", "нет"])
    if sort_choice == "да":
        order_choice = get_user_choice("Отсортировать по возрастанию или по убыванию? ",
                                       ["по возрастанию", "по убыванию"])
        reverse_sort = (order_choice == "по убыванию")
        filtered_data = cast(List[Dict[str, Any]], sort_by_date(filtered_data, sort=reverse_sort))
    rub_choice = get_user_choice("Выводить только рублевые транзакции? Да/Нет: ", ["да", "нет"])
    if rub_choice == "да":
        new_filtered = []
        for t in filtered_data:
            if not isinstance(t, dict):
                continue
            if "operationAmount" in t and isinstance(t["operationAmount"], dict):
                if t["operationAmount"].get("currency", {}).get("code") == "RUB":
                    new_filtered.append(t)
            elif t.get("currency_code", t.get("currency")) == "RUB":
                new_filtered.append(t)
        filtered_data = new_filtered
    search_choice = get_user_choice("Отфильтровать список транзакций по определенному слову в описании? Да/Нет: ",
                                    ["да", "нет"])
    if search_choice == "да":
        search_word = input("Введите слово для поиска: ").strip()
        filtered_data = process_bank_search(filtered_data, search_word)
    print("Распечатываю итоговый список транзакций...")
    if not filtered_data:
        print("Не найдено ни одной транзакции, подходящей под ваши условия фильтрации")
        return
    print(f"Всего банковских операций в выборке: {len(filtered_data)}\n")
    for t in filtered_data:
        if not isinstance(t, dict):
            continue
        date = get_date(str(t.get("date", "")))
        description = t.get("description", "")
        from_acc = t.get("from", "")
        to_acc = t.get("to", "")
        if isinstance(from_acc, float) or str(from_acc).lower() == "nan":
            from_acc = ""
        if isinstance(to_acc, float) or str(to_acc).lower() == "nan":
            to_acc = ""
        accounts_info = ""
        if from_acc and to_acc:
            accounts_info = f"{mask_account_card(str(from_acc))} -> {mask_account_card(str(to_acc))}"
        elif from_acc:
            accounts_info = mask_account_card(str(from_acc))
        elif to_acc:
            accounts_info = mask_account_card(str(to_acc))
        amount = "0"
        currency = ""
        if "operationAmount" in t and isinstance(t["operationAmount"], dict):
            amount = str(t["operationAmount"].get("amount", "0"))
            currency = str(t["operationAmount"].get("currency", {}).get("name", ""))
        else:
            amount = str(t.get("amount", "0"))
            currency = str(t.get("currency_name", t.get("currency", "")))
        print(f"{date} {description}")
        if accounts_info:
            print(accounts_info)
        print(f"Сумма: {amount} {currency}\n")


if __name__ == "__main__":
    main()
