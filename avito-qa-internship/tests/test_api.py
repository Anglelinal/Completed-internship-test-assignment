import os
import random
import string
from typing import Dict

import pytest
import requests
from faker import Faker

fake = Faker("ru_RU")

BASE_URL = os.getenv("BASE_URL", "https://qa-internship.avito.com")


def random_seller_id() -> int:
    """Генерируем sellerID из диапазона 111111–999999."""
    return random.randint(111_111, 999_999)


def make_item_payload(
    seller_id: int | None = None,
    name: str | None = None,
    price: int | None = None,
    with_statistics: bool = True,
) -> Dict:
    if seller_id is None:
        seller_id = random_seller_id()
    if name is None:
        name = f"test-item-{''.join(random.choices(string.ascii_lowercase, k=6))}"
    if price is None:
        price = random.randint(100, 10_000)

    payload: Dict = {
        "sellerID": seller_id,
        "name": name,
        "price": price,
    }

    if with_statistics:
        payload["statistics"] = {
            "likes": random.randint(0, 100),
            "viewCount": random.randint(0, 1000),
            "contacts": random.randint(0, 100),
        }

    return payload


@pytest.fixture(scope="session")
def client() -> requests.Session:
    """HTTP-клиент с базовыми заголовками."""
    s = requests.Session()
    s.headers.update({"Accept": "application/json"})
    return s


@pytest.fixture
def created_item(client: requests.Session) -> Dict:
    """
    Фикстура: создаёт валидное объявление через POST /api/1/item
    и возвращает JSON ответа (должен содержать id, sellerId и т.п. по swagger).
    """
    url = f"{BASE_URL}/api/1/item"
    payload = make_item_payload()
    response = client.post(url, json=payload, timeout=10)

    # По swagger ожидаем 200 и объект объявления
    assert response.status_code == 200, f"Unexpected status {response.status_code}: {response.text}"
    data = response.json()

    # Проверяем основные поля согласно swagger.yaml
    for field in ("id", "sellerId", "name", "price", "createdAt"):
        assert field in data, f"Field '{field}' is missing in response: {data}"

    assert isinstance(data["id"], str)
    assert isinstance(data["sellerId"], int)
    assert isinstance(data["name"], str)
    assert isinstance(data["price"], int)

    if data.get("statistics") is not None:
        stats = data["statistics"]
        for f in ("likes", "viewCount", "contacts"):
            assert f in stats, f"Field '{f}' is missing in statistics: {stats}"
            assert isinstance(stats[f], int)

    return data


# ---------- Тесты POST /api/1/item ----------

def test_create_item_success(client: requests.Session):
    """
    TC-001: Успешное создание объявления с валидными данными.
    Ожидаем 200 и объект объявления согласно swagger.
    """
    url = f"{BASE_URL}/api/1/item"
    payload = make_item_payload()
    response = client.post(url, json=payload, timeout=10)

    assert response.status_code == 200, f"Unexpected status: {response.status_code}, body: {response.text}"
    data = response.json()

    for field in ("id", "sellerId", "name", "price", "createdAt"):
        assert field in data

    assert data["name"] == payload["name"]
    assert data["price"] == payload["price"]
    assert data["sellerId"] == payload["sellerID"]


@pytest.mark.xfail(reason="BUG-001: отрицательная цена не валидируется (ожидаем 400, приходит 200)")
def test_create_item_negative_price_should_be_400(client: requests.Session):
    """
    Негативный тест: price < 0.
    По здравому смыслу и тест-кейсам ожидаем 400 Bad Request.
    Фактически (по BUGS.md) сервис возвращает 200.
    """
    url = f"{BASE_URL}/api/1/item"
    payload = make_item_payload(price=-100)
    response = client.post(url, json=payload, timeout=10)
    assert response.status_code == 400


@pytest.mark.xfail(reason="BUG-002: sellerID-строка приводит к 500 вместо 400")
def test_create_item_sellerid_string_should_be_400(client: requests.Session):
    """
    Негативный тест: sellerID передаём строкой.
    Ожидаем 400 Bad Request по swagger, фактически (по BUGS.md) 500.
    """
    url = f"{BASE_URL}/api/1/item"
    payload = make_item_payload()
    payload["sellerID"] = "not-a-number"

    response = client.post(url, json=payload, timeout=10)
    assert response.status_code == 400


def test_create_item_missing_required_field(client: requests.Session):
    """
    Негативный тест: отсутствие обязательного поля name.
    По swagger поле name — required.
    """
    url = f"{BASE_URL}/api/1/item"
    payload = make_item_payload()
    payload.pop("name")

    response = client.post(url, json=payload, timeout=10)
    assert response.status_code == 400, f"Expected 400, got {response.status_code}: {response.text}"


# ---------- GET /api/1/item/{id} ----------

def test_get_item_by_id_returns_array_with_item(client: requests.Session, created_item: Dict):
    """
    TC: Получение объявления по id.
    По swagger: 200 + массив объектов (тип array).
    """
    item_id = created_item["id"]
    url = f"{BASE_URL}/api/1/item/{item_id}"

    response = client.get(url, timeout=10)
    assert response.status_code == 200, f"Unexpected status: {response.status_code}, body: {response.text}"

    data = response.json()
    assert isinstance(data, list), f"Expected list, got {type(data)}: {data}"
    assert len(data) >= 1

    found = next((it for it in data if it["id"] == item_id), None)
    assert found is not None, f"Item {item_id} not found in response: {data}"


def test_get_item_by_unknown_id_404(client: requests.Session):
    """
    TC: Получение объявления по несуществующему id → 404.
    """
    unknown_id = "non-existent-id-" + "".join(random.choices(string.ascii_lowercase, k=6))
    url = f"{BASE_URL}/api/1/item/{unknown_id}"

    response = client.get(url, timeout=10)
    # По swagger ожидаем 404
    assert response.status_code in (400, 404), f"Expected 404 (или 400), got {response.status_code}: {response.text}"


# ---------- GET /api/1/{sellerID}/item ----------

def test_get_items_by_seller_returns_array(client: requests.Session, created_item: Dict):
    """
    TC: Получить все объявления пользователя по sellerID.
    """
    seller_id = created_item["sellerId"]
    url = f"{BASE_URL}/api/1/{seller_id}/item"

    response = client.get(url, timeout=10)
    assert response.status_code == 200, f"Unexpected status: {response.status_code}, body: {response.text}"

    data = response.json()
    assert isinstance(data, list)

    # хотя бы одно объявление с нужным sellerId
    assert any(it["sellerId"] == seller_id for it in data), f"Seller {seller_id} not found in response: {data}"


# ---------- GET /api/1/statistic/{id} и /api/2/statistic/{id} ----------

def test_get_statistic_v1_for_existing_item(client: requests.Session, created_item: Dict):
    """
    TC: Получение статистики по объявлению (v1).
    Ожидаем 200 и массив объектов с likes/viewCount/contacts.
    """
    item_id = created_item["id"]
    url = f"{BASE_URL}/api/1/statistic/{item_id}"

    response = client.get(url, timeout=10)
    assert response.status_code == 200, f"Unexpected status: {response.status_code}, body: {response.text}"

    data = response.json()
    assert isinstance(data, list)
    # если статистика пустая — просто принимаем пустой массив
    for row in data:
        if row is None:
            continue
        assert isinstance(row, dict)
        for f in ("likes", "viewCount", "contacts"):
            assert f in row, f"Field '{f}' missing in statistic row: {row}"
            assert isinstance(row[f], int)


def test_get_statistic_v2_for_existing_item(client: requests.Session, created_item: Dict):
    """
    TC: Получение статистики по объявлению (v2).
    Спецификация такая же, но другой endpoint.
    """
    item_id = created_item["id"]
    url = f"{BASE_URL}/api/2/statistic/{item_id}"

    response = client.get(url, timeout=10)
    # По swagger основной успешный код 200.
    assert response.status_code == 200, f"Unexpected status: {response.status_code}, body: {response.text}"


# ---------- DELETE /api/2/item/{id} ----------

def test_delete_item_v2_by_id(client: requests.Session, created_item: Dict):
    """
    TC: Удаление объявления по идентификатору (v2).
    По swagger ожидаем 200 при успешном удалении.
    """
    item_id = created_item["id"]
    url = f"{BASE_URL}/api/2/item/{item_id}"

    response = client.delete(url, timeout=10)
    assert response.status_code in (200, 404), (
        f"Expected 200 or 404 for delete, got {response.status_code}: {response.text}"
    )
