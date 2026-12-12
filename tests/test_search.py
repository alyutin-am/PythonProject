import pytest

from src.search import process_bank_operations, process_bank_search


@pytest.fixture
def sample_transactions():
    """Фикстура с тестовыми данными для проверки поиска и подсчета."""
    return [
        {"id": 1, "description": "Перевод организации",
         "operationAmount": {"amount": "100", "currency": {"code": "RUB"}}},
        {"id": 2, "description": "Перевод с карты на карту",
         "operationAmount": {"amount": "200", "currency": {"code": "USD"}}},
        {"id": 3, "description": "Открытие вклада", "operationAmount": {"amount": "300", "currency": {"code": "RUB"}}},
        {"id": 4, "description": "Перевод организации",
         "operationAmount": {"amount": "400", "currency": {"code": "RUB"}}},
        {"id": 5, "description": "Перевод организации",
         "operationAmount": {"amount": "500", "currency": {"code": "RUB"}}},
    ]


def test_process_bank_search_success(sample_transactions):
    """Тест: поиск по слову (с учетом регистра)."""
    result = process_bank_search(sample_transactions, "перевод")
    assert len(result) == 4
    assert result[0]["id"] == 1


def test_process_bank_search_empty_query(sample_transactions):
    """Тест: пустой поисковый запрос возвращает все транзакции."""
    result = process_bank_search(sample_transactions, "")
    assert len(result) == 5


def test_process_bank_search_not_found(sample_transactions):
    """Тест: поиск по слову, которого нет в описании."""
    result = process_bank_search(sample_transactions, "ипотека")
    assert result == []


def test_process_bank_operations_success(sample_transactions):
    """Тест: подсчет количества операций по категориям."""
    categories = ["Перевод организации", "Открытие вклада", "Несуществующая категория"]
    result = process_bank_operations(sample_transactions, categories)

    assert result == {
        "Перевод организации": 3,
        "Открытие вклада": 1,
    }
    assert "Несуществующая категория" not in result


def test_process_bank_operations_empty_categories(sample_transactions):
    """Тест: если передан пустой список категорий, результат пустой."""
    result = process_bank_operations(sample_transactions, [])
    assert result == {}
