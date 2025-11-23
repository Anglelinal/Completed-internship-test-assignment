import requests
import random
import time
from typing import Dict, Any, List, Optional


class AvitoAPIClient:
    """
    Клиент для работы с API микросервиса объявлений Avito
    """
    
    def __init__(self, base_url: str = "https://qa-internship.avito.com"):
        self.base_url = base_url.rstrip('/')
        self.session = requests.Session()
        self.session.headers.update({
            'Accept': 'application/json',
            'Content-Type': 'application/json'
        })
    
    def generate_seller_id(self) -> int:
        """Генерация уникального sellerID в диапазоне 111111-999999"""
        return random.randint(111111, 999999)
    
    def create_advertisement(self, seller_id: int, name: str, price: int, 
                           statistics: Dict[str, int] = None) -> Dict[str, Any]:
        """
        Создание объявления (POST /api/1/item)
        
        Args:
            seller_id: ID продавца
            name: Название объявления
            price: Цена
            statistics: Статистика (лайки, просмотры, контакты)
        
        Returns:
            Dict с status_code и response
        """
        url = f"{self.base_url}/api/1/item"
        
        if statistics is None:
            statistics = {"likes": 0, "viewCount": 0, "contacts": 0}
        
        data = {
            "sellerID": seller_id,
            "name": name,
            "price": price,
            "statistics": statistics
        }
        
        try:
            response = self.session.post(url, json=data, timeout=10)
            return {
                "status_code": response.status_code,
                "response": response.json() if response.content else {}
            }
        except requests.exceptions.RequestException as e:
            return {
                "status_code": 500,
                "response": {"error": str(e)}
            }
    
    def get_advertisement(self, ad_id: str, api_version: int = 1) -> Dict[str, Any]:
        """
        Получение объявления по ID (GET /api/{version}/item/{id})
        
        Args:
            ad_id: ID объявления
            api_version: Версия API (1 или 2)
        
        Returns:
            Dict с status_code и response
        """
        url = f"{self.base_url}/api/{api_version}/item/{ad_id}"
        
        try:
            response = self.session.get(url, timeout=10)
            return {
                "status_code": response.status_code,
                "response": response.json() if response.content else {}
            }
        except requests.exceptions.RequestException as e:
            return {
                "status_code": 500,
                "response": {"error": str(e)}
            }
    
    def get_seller_ads(self, seller_id: int) -> Dict[str, Any]:
        """
        Получение всех объявлений продавца (GET /api/1/{sellerID}/item)
        
        Args:
            seller_id: ID продавца
        
        Returns:
            Dict с status_code и response
        """
        url = f"{self.base_url}/api/1/{seller_id}/item"
        
        try:
            response = self.session.get(url, timeout=10)
            return {
                "status_code": response.status_code,
                "response": response.json() if response.content else {}
            }
        except requests.exceptions.RequestException as e:
            return {
                "status_code": 500,
                "response": {"error": str(e)}
            }
    
    def get_statistics(self, ad_id: str, api_version: int = 1) -> Dict[str, Any]:
        """
        Получение статистики по объявлению (GET /api/{version}/statistic/{id})
        
        Args:
            ad_id: ID объявления
            api_version: Версия API (1 или 2)
        
        Returns:
            Dict с status_code и response
        """
        url = f"{self.base_url}/api/{api_version}/statistic/{ad_id}"
        
        try:
            response = self.session.get(url, timeout=10)
            return {
                "status_code": response.status_code,
                "response": response.json() if response.content else {}
            }
        except requests.exceptions.RequestException as e:
            return {
                "status_code": 500,
                "response": {"error": str(e)}
            }
    
    def delete_advertisement(self, ad_id: str) -> Dict[str, Any]:
        """
        Удаление объявления (DELETE /api/2/item/{id})
        
        Args:
            ad_id: ID объявления
        
        Returns:
            Dict с status_code и response
        """
        url = f"{self.base_url}/api/2/item/{ad_id}"
        
        try:
            response = self.session.delete(url, timeout=10)
            return {
                "status_code": response.status_code,
                "response": response.json() if response.content else {}
            }
        except requests.exceptions.RequestException as e:
            return {
                "status_code": 500,
                "response": {"error": str(e)}
            }
    
    def wait_for_ad_creation(self, ad_id: str, max_wait: int = 30) -> bool:
        """
        Ожидание создания объявления
        
        Args:
            ad_id: ID объявления
            max_wait: Максимальное время ожидания в секундах
        
        Returns:
            True если объявление создано, False если timeout
        """
        start_time = time.time()
        while time.time() - start_time < max_wait:
            response = self.get_advertisement(ad_id)
            if response["status_code"] == 200:
                return True
            time.sleep(1)
        return False