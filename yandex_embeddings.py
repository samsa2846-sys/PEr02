"""
Модуль для работы с Yandex Embeddings API
"""

import os
import logging
from typing import List, Dict, Any
import requests
import json
from tenacity import retry, stop_after_attempt, wait_exponential
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)


class YandexEmbedder:
    """
    Класс для создания эмбеддингов с помощью Yandex Embeddings API
    """
    
    def __init__(self, api_key: str = None, folder_id: str = None, 
                 model_name: str = "text-search-doc"):
        """
        Инициализация Yandex Embedder
        
        Args:
            api_key: API ключ Yandex Cloud
            folder_id: ID каталога Yandex Cloud
            model_name: Название модели для эмбеддингов
                - "text-search-query" для запросов
                - "text-search-doc" для документов
        """
        self.api_key = api_key or os.getenv("YANDEX_API_KEY")
        self.folder_id = folder_id or os.getenv("YANDEX_FOLDER_ID")
        
        if not self.api_key:
            raise ValueError("Не указан YANDEX_API_KEY в .env файле")
        if not self.folder_id:
            raise ValueError("Не указан YANDEX_FOLDER_ID в .env файле")
        
        self.model_name = model_name
        self.model_uri = f"emb://{self.folder_id}/{model_name}"
        self.dimension = 256  # Для text-search моделей Yandex
        self.embed_url = "https://llm.api.cloud.yandex.net/foundationModels/v1/textEmbedding"
        
        self.headers = {
            "Authorization": f"Api-Key {self.api_key}",
            "Content-Type": "application/json"
        }
        
        logger.info(f"Инициализирован Yandex Embedder (модель: {model_name}, размерность: {self.dimension})")
    
    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
    def _make_embedding_request(self, text: str) -> List[float]:
        """Выполняет запрос к Yandex Embeddings API"""
        try:
            # Ограничиваем длину текста
            max_length = 9500
            if len(text) > max_length:
                logger.warning(f"Текст слишком длинный ({len(text)} символов), усекаем")
                text = text[:max_length]
            
            payload = {
                "modelUri": self.model_uri,
                "text": text.strip()
            }
            
            response = requests.post(
                self.embed_url,
                headers=self.headers,
                json=payload,
                timeout=30
            )
            
            response.raise_for_status()
            result = response.json()
            
            if "embedding" in result:
                return result["embedding"]
            else:
                raise ValueError(f"Не найден embedding в ответе API: {result}")
                
        except requests.exceptions.RequestException as e:
            logger.error(f"Ошибка запроса к Yandex API: {e}")
            raise
        except json.JSONDecodeError as e:
            logger.error(f"Ошибка парсинга JSON: {e}")
            raise
    
    def embed_text(self, text: str) -> List[float]:
        """Преобразует текст в эмбеддинг"""
        if not text or not text.strip():
            logger.warning("Пустой текст для эмбеддинга")
            return [0.0] * self.dimension
        
        try:
            embedding = self._make_embedding_request(text)
            
            if len(embedding) != self.dimension:
                logger.warning(f"Неожиданная размерность: {len(embedding)} (ожидалось {self.dimension})")
            
            return embedding
            
        except Exception as e:
            logger.error(f"Ошибка при создании эмбеддинга: {e}")
            return [0.0] * self.dimension
    
    def embed_batch(self, texts: List[str], batch_size: int = 10) -> List[List[float]]:
        """Преобразует список текстов в эмбеддинги"""
        if not texts:
            return []
        
        embeddings = []
        from tqdm import tqdm
        
        logger.info(f"Создание эмбеддингов для {len(texts)} текстов...")
        
        for i in tqdm(range(0, len(texts), batch_size)):
            batch = texts[i:i + batch_size]
            for text in batch:
                try:
                    embedding = self.embed_text(text)
                    embeddings.append(embedding)
                except Exception as e:
                    logger.error(f"Ошибка для текста {i}: {e}")
                    embeddings.append([0.0] * self.dimension)
            
            # Задержка для соблюдения rate limits
            import time
            time.sleep(0.5)
        
        return embeddings
    
    def get_dimension(self) -> int:
        """Возвращает размерность эмбеддингов"""
        return self.dimension
    
    def get_model_info(self) -> Dict[str, Any]:
        """Возвращает информацию о модели"""
        return {
            "provider": "yandex",
            "model": self.model_name,
            "dimension": self.dimension,
            "model_uri": self.model_uri
        }


# Создаем глобальный инстанс для использования
_embedder_instance = None

def get_embedder() -> YandexEmbedder:
    """Синглтон для получения эмбеддера"""
    global _embedder_instance
    if _embedder_instance is None:
        _embedder_instance = YandexEmbedder()
    return _embedder_instance


if __name__ == "__main__":
    # Тест эмбеддера
    import sys
    logging.basicConfig(level=logging.INFO)
    
    try:
        embedder = get_embedder()
        test_text = "Тестовый текст для проверки эмбеддинга"
        embedding = embedder.embed_text(test_text)
        print(f"✅ Эмбеддинг создан успешно")
        print(f"   Размерность: {len(embedding)}")
        print(f"   Первые 5 значений: {embedding[:5]}")
    except Exception as e:
        print(f"❌ Ошибка: {e}")
        sys.exit(1)

