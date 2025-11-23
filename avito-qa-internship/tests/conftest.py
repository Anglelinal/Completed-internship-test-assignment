import pytest
import random
from src.api_client import AvitoAPIClient
from tests.test_data import TestData


@pytest.fixture
def api_client():
    """Фикстура для создания API клиента"""
    return AvitoAPIClient()


@pytest.fixture
def random_seller_id():
    """Генерация случайного sellerID"""
    return random.randint(111111, 999999)


@pytest.fixture
def sample_advertisement(api_client, random_seller_id):
    """Фикстура для создания тестового объявления"""
    name = random.choice(TestData.VALID_NAMES)
    price = random.choice(TestData.VALID_PRICES)
    stats = random.choice(TestData.VALID_STATISTICS)
    
    response = api_client.create_advertisement(
        seller_id=random_seller_id,
        name=name,
        price=price,
        statistics=stats
    )
    
    if response["status_code"] == 200:
        return response["response"]
    else:
        pytest.skip(f"Не удалось создать тестовое объявление: {response}")


@pytest.fixture
def advertisement_data():
    """Тестовые данные для создания объявления"""
    return {
        "seller_id": 123456,
        "name": "Тестовое объявление",
        "price": 1000,
        "statistics": {"likes": 5, "viewCount": 100, "contacts": 3}
    }