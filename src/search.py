import re
from collections import Counter
from typing import Any, Dict, List


def process_bank_search(data: List[Dict[str, Any]], search: str) -> List[Dict[str, Any]]:
    """
    Функция ищет в списке словарей операции, в описании которых есть заданная строка.
    Использует библиотеку re для работы с регулярными выражениями.
    """
    if not search:
        return data
    pattern = re.compile(search, re.IGNORECASE)
    result = []
    for transaction in data:
        description = transaction.get("description", "")
        if isinstance(description, str) and pattern.search(description):
            result.append(transaction)
    return result


def process_bank_operations(data: List[Dict[str, Any]], categories: List[str]) -> Dict[str, int]:
    """
    Функция подсчитывает количество операций для каждой категории из списка categories.
    Использует Counter из библиотеки collections.
    """
    descriptions = [t.get("description", "") for t in data if isinstance(t.get("description"), str)]
    counter = Counter(descriptions)
    result = {category: counter[category] for category in categories if category in counter}
    return result
