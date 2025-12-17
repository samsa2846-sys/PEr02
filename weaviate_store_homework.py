"""
Модуль для работы с Weaviate (для домашнего задания)
"""

import os
import logging
import json
from typing import List, Dict, Any, Optional
import weaviate
from weaviate.classes.init import AdditionalConfig, Timeout
from weaviate.classes.config import Configure, DataType, Property
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)


class WeaviateStore:
    """Класс для работы с Weaviate как векторным хранилищем"""
    
    def __init__(self, embedder=None, class_name: str = None):
        self.weaviate_url = os.getenv("WEAVIATE_URL", "http://localhost:8080")
        self.class_name = class_name or os.getenv("WEAVIATE_CLASS_NAME", "Documents")
        
        # Инициализируем эмбеддер
        if embedder is None:
            from yandex_embeddings import get_embedder
            self.embedder = get_embedder()
        else:
            self.embedder = embedder
        
        # Подключаемся к Weaviate
        self.client = self._connect()
        
        # Создаем схему если нужно
        self._ensure_schema()
        
        logger.info(f"WeaviateStore инициализирован (класс: {self.class_name})")
    
    def _connect(self) -> weaviate.Client:
        """Подключение к Weaviate"""
        try:
            client = weaviate.connect_to_local(
                host="localhost",
                port=8080,
                grpc_port=50051,
                additional_config=AdditionalConfig(
                    timeout=Timeout(init=10, query=45, insert=120)  # Увеличиваем таймауты
                )
            )
            
            # Проверяем подключение
            if client.is_ready():
                logger.info(f"✅ Успешно подключились к Weaviate: {self.weaviate_url}")
                return client
            else:
                raise ConnectionError("Weaviate не готов")
                
        except Exception as e:
            logger.error(f"❌ Ошибка подключения к Weaviate: {e}")
            logger.info("Убедитесь, что Weaviate запущен: docker-compose up -d")
            raise
    
    def _ensure_schema(self):
        """Создание схемы если не существует"""
        try:
            # Проверяем существование класса
            if self.client.collections.exists(self.class_name):
                logger.info(f"Класс '{self.class_name}' уже существует")
                return
            
            # Создаем новую коллекцию
            self.client.collections.create(
                name=self.class_name,
                vectorizer_config=Configure.Vectorizer.none(),  # Используем свои векторы
                properties=[
                    Property(
                        name="text",
                        data_type=DataType.TEXT,
                        description="Текст документа"
                    ),
                    Property(
                        name="chunk_id",
                        data_type=DataType.INT,
                        description="ID чанка"
                    ),
                    Property(
                        name="source",
                        data_type=DataType.TEXT,
                        description="Источник документа"
                    ),
                    Property(
                        name="metadata",
                        data_type=DataType.TEXT,
                        description="Дополнительные метаданные"
                    )
                ]
            )
            
            logger.info(f"✅ Создан класс '{self.class_name}'")
            
        except Exception as e:
            logger.error(f"Ошибка при создании схемы: {e}")
            raise
    
    def add_texts(self, texts: List[str], metadata: List[Dict] = None) -> List[str]:
        """
        Добавляет тексты в Weaviate
        
        Args:
            texts: Список текстов
            metadata: Метаданные для каждого текста
            
        Returns:
            Список UUID добавленных объектов
        """
        if not texts:
            return []
        
        try:
            # Получаем коллекцию
            collection = self.client.collections.get(self.class_name)
            
            # Генерируем эмбеддинги
            logger.info(f"Генерация эмбеддингов для {len(texts)} текстов...")
            embeddings = self.embedder.embed_batch(texts)
            
            # Подготавливаем объекты
            objects = []
            for i, (text, embedding) in enumerate(zip(texts, embeddings)):
                meta = metadata[i] if metadata and i < len(metadata) else {}
                
                obj_data = {
                    "text": text,
                    "chunk_id": i,
                    "source": meta.get("source", "unknown"),
                    "metadata": json.dumps(meta, ensure_ascii=False)
                }
                
                # Создаем объект с вектором
                obj = weaviate.classes.data.DataObject(
                    properties=obj_data,
                    vector=embedding
                )
                objects.append(obj)
            
            # Добавляем в Weaviate
            logger.info(f"Добавление {len(objects)} объектов в Weaviate...")
            results = collection.data.insert_many(objects)
            
            logger.info(f"✅ Успешно добавлено {len(results.uuids)} объектов")
            return results.uuids
            
        except Exception as e:
            logger.error(f"❌ Ошибка при добавлении текстов: {e}")
            raise
    
    def search(self, query: str, top_k: int = 5) -> List[Dict]:
        """
        Поиск похожих текстов
        
        Args:
            query: Текст запроса
            top_k: Количество результатов
            
        Returns:
            Список найденных документов
        """
        try:
            # Получаем эмбеддинг запроса
            query_embedding = self.embedder.embed_text(query)
            
            # Получаем коллекцию
            collection = self.client.collections.get(self.class_name)
            
            # Выполняем поиск
            results = collection.query.near_vector(
                near_vector=query_embedding,
                limit=top_k,
                return_metadata=weaviate.classes.query.MetadataQuery(distance=True)
            )
            
            # Форматируем результаты
            formatted_results = []
            for obj in results.objects:
                formatted_results.append({
                    "text": obj.properties["text"],
                    "chunk_id": obj.properties["chunk_id"],
                    "source": obj.properties["source"],
                    "metadata": json.loads(obj.properties["metadata"]),
                    "distance": obj.metadata.distance,
                    "score": 1 - obj.metadata.distance,  # Преобразуем расстояние в score
                    "uuid": obj.uuid
                })
            
            logger.info(f"Найдено {len(formatted_results)} результатов для: '{query}'")
            return formatted_results
            
        except Exception as e:
            logger.error(f"Ошибка при поиске: {e}")
            return []
    
    def get_stats(self) -> Dict:
        """Получение статистики хранилища"""
        try:
            collection = self.client.collections.get(self.class_name)
            count = collection.aggregate.over_all(total_count=True)
            
            return {
                "class_name": self.class_name,
                "total_documents": count.total_count,
                "embedding_dimension": self.embedder.get_dimension(),
                "weaviate_url": self.weaviate_url
            }
        except Exception as e:
            return {"error": str(e)}
    
    def clear_all(self):
        """Очистка всех данных"""
        try:
            self.client.collections.delete(self.class_name)
            logger.info(f"Класс '{self.class_name}' удален")
        except Exception as e:
            logger.error(f"Ошибка при очистке: {e}")
    
    def __del__(self):
        """Закрываем соединение при удалении"""
        if hasattr(self, 'client'):
            self.client.close()


# Фабричная функция для удобства
def create_weaviate_store():
    """Создает и возвращает экземпляр WeaviateStore"""
    return WeaviateStore()


if __name__ == "__main__":
    # Тест подключения
    import sys
    logging.basicConfig(level=logging.INFO)
    
    try:
        store = create_weaviate_store()
        stats = store.get_stats()
        print(f"✅ WeaviateStore работает корректно")
        print(f"   Статистика: {stats}")
    except Exception as e:
        print(f"❌ Ошибка: {e}")
        sys.exit(1)

