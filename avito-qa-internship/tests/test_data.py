"""Тестовые данные для API тестов"""

class TestData:
    # Валидные тестовые данные
    VALID_NAMES = [
        "Тестовое объявление",
        "Продам телефон iPhone",
        "Сдам квартиру в центре",
        "Услуги репетитора по математике",
        "Продаю автомобиль BMW"
    ]
    
    VALID_PRICES = [100, 500, 1000, 5000, 10000, 999999]
    
    VALID_STATISTICS = [
        {"likes": 0, "viewCount": 0, "contacts": 0},
        {"likes": 10, "viewCount": 100, "contacts": 5},
        {"likes": 50, "viewCount": 500, "contacts": 20},
        {"likes": 999, "viewCount": 9999, "contacts": 99}
    ]
    
    # Невалидные тестовые данные
    INVALID_IDS = ["", "invalid_id", "123", "abc123", "null", "undefined"]
    INVALID_PRICES = [-100, -1, 0, 1000000, "invalid_price", None]
    INVALID_STATISTICS = [
        {"likes": -1, "viewCount": 0, "contacts": 0},
        {"likes": 0, "viewCount": -100, "contacts": 0},
        {"likes": 0, "viewCount": 0, "contacts": -5},
        {"likes": "invalid", "viewCount": 0, "contacts": 0},
        {"viewCount": 100, "contacts": 5},  # отсутствует likes
        {"likes": 10, "contacts": 5}  # отсутствует viewCount
    ]
    
    # Пограничные значения
    BOUNDARY_PRICES = [1, 999999, 1000000]
    BOUNDARY_STATISTICS = [
        {"likes": 0, "viewCount": 0, "contacts": 0},
        {"likes": 999, "viewCount": 9999, "contacts": 99}
    ]