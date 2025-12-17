"""
Этап 3: Тестирование поиска
Использует:
- Yandex API для эмбеддингов запросов
- Weaviate Cloud для поиска
"""

import os
import sys
import logging
from pathlib import Path
from typing import List, Dict

# Исправление кодировки для Windows
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

# Добавляем текущую директорию в путь
sys.path.insert(0, str(Path(__file__).parent))

from yandex_embeddings import YandexEmbedder
import weaviate
from weaviate.classes.init import AdditionalConfig, Timeout
from weaviate.classes.query import MetadataQuery
from dotenv import load_dotenv

load_dotenv()

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)


class WeaviateCloudStore:
    """Класс для работы с Weaviate Cloud"""
    
    def __init__(self, embedder: YandexEmbedder, class_name: str = "Documents"):
        """Инициализация Weaviate Cloud Store"""
        self.embedder = embedder
        self.class_name = class_name
        
        weaviate_url = os.getenv("WEAVIATE_URL")
        weaviate_api_key = os.getenv("WEAVIATE_API_KEY")
        
        if not weaviate_url:
            raise ValueError("Не указан WEAVIATE_URL в .env файле")
        if not weaviate_api_key:
            raise ValueError("Не указан WEAVIATE_API_KEY в .env файле")
        
        try:
            self.client = weaviate.connect_to_weaviate_cloud(
                cluster_url=weaviate_url,
                auth_credentials=weaviate.auth.AuthApiKey(weaviate_api_key),
                additional_config=AdditionalConfig(
                    timeout=Timeout(init=10, query=45, insert=120)
                )
            )
            
            if self.client.is_ready():
                logger.info(f"✅ Успешно подключились к Weaviate Cloud: {weaviate_url}")
            else:
                raise ConnectionError("Weaviate не готов")
                
        except Exception as e:
            logger.error(f"❌ Ошибка подключения к Weaviate Cloud: {e}")
            raise
    
    def search(self, query: str, top_k: int = 3) -> List[Dict]:
        """
        Поиск похожих документов
        
        Args:
            query: Текст запроса
            top_k: Количество результатов
            
        Returns:
            Список найденных документов с score и текстом
        """
        try:
            # Получаем эмбеддинг запроса через Yandex API
            query_embedding = self.embedder.embed_text(query)
            
            # Получаем коллекцию
            collection = self.client.collections.get(self.class_name)
            
            # Выполняем поиск
            results = collection.query.near_vector(
                near_vector=query_embedding,
                limit=top_k,
                return_metadata=MetadataQuery(distance=True)
            )
            
            # Форматируем результаты
            formatted_results = []
            for obj in results.objects:
                distance = obj.metadata.distance if obj.metadata.distance else 0
                score = 1 - distance  # Преобразуем расстояние в score (чем ближе, тем выше score)
                
                formatted_results.append({
                    "text": obj.properties.get("text", ""),
                    "score": score,
                    "distance": distance,
                    "source": obj.properties.get("source", "unknown"),
                    "filename": obj.properties.get("filename", "unknown"),
                    "doc_id": obj.properties.get("doc_id", -1),
                    "uuid": str(obj.uuid)
                })
            
            logger.info(f"Найдено {len(formatted_results)} результатов для: '{query}'")
            return formatted_results
            
        except Exception as e:
            logger.error(f"Ошибка при поиске: {e}")
            return []
    
    def get_stats(self) -> dict:
        """Получение статистики хранилища"""
        try:
            collection = self.client.collections.get(self.class_name)
            count = collection.aggregate.over_all(total_count=True)
            
            return {
                "class_name": self.class_name,
                "total_documents": count.total_count,
                "embedding_dimension": self.embedder.get_dimension(),
                "weaviate_url": os.getenv("WEAVIATE_URL")
            }
        except Exception as e:
            return {"error": str(e)}
    
    def close(self):
        """Закрывает соединение"""
        if hasattr(self, 'client'):
            self.client.close()


def format_result(result: Dict, index: int) -> str:
    """Форматирует результат для красивого вывода"""
    score = result.get('score', 0)
    distance = result.get('distance', 0)
    similarity_percent = score * 100
    text = result.get('text', '')
    filename = result.get('filename', 'unknown')
    
    # Обрезаем текст для вывода
    text_preview = text[:200] + "..." if len(text) > 200 else text
    
    return f"""
Результат #{index + 1}
├─ Score: {score:.4f}
├─ Схожесть: {similarity_percent:.1f}%
├─ Расстояние: {distance:.4f}
├─ Источник: {result.get('source', 'N/A')}
├─ Файл: {filename}
├─ Doc ID: {result.get('doc_id', 'N/A')}
└─ Текст: {text_preview}
"""


def test_search():
    """Тестирование поиска по разным запросам"""
    print("=" * 80)
    print("ЭТАП 3: ТЕСТИРОВАНИЕ ПОИСКА В WEAVIATE CLOUD")
    print("Используется: Yandex API для эмбеддингов запросов")
    print("=" * 80)
    print()
    
    try:
        # 1. Инициализация
        print("🔄 Инициализация системы...")
        print("   → Создание Yandex Embedder...")
        embedder = YandexEmbedder()
        print(f"   ✅ Yandex Embedder создан (модель: {embedder.model_name})")
        
        print("   → Подключение к Weaviate Cloud...")
        store = WeaviateCloudStore(embedder=embedder)
        print()
        
        # Проверяем наличие документов
        stats = store.get_stats()
        print(f"📊 Документов в хранилище: {stats.get('total_documents', 0)}")
        if stats.get('total_documents', 0) == 0:
            print("❌ В хранилище нет документов! Сначала запустите Этап 2.")
            return False
        print()
        
        # 2. Запрос 1: Точный термин
        print("=" * 80)
        print("ЗАПРОС 1: ТОЧНЫЙ ТЕРМИН")
        print("=" * 80)
        query1 = "ЭЦП"
        print(f"🔍 Поиск: '{query1}'")
        print()
        
        print("📊 ШАГ 1: Создание эмбеддинга запроса через Yandex API")
        print(f"   → Запрос: '{query1}'")
        print(f"   → Модель: {embedder.model_name}")
        print()
        
        print("📊 ШАГ 2: Поиск в Weaviate Cloud")
        results1 = store.search(query1, top_k=3)
        print()
        
        if results1:
            print("✅ РЕЗУЛЬТАТЫ ПОИСКА:")
            for i, result in enumerate(results1, 1):
                print(format_result(result, i))
        else:
            print("❌ Результаты не найдены")
        print()
        
        # 3. Запрос 2: Синоним
        print("=" * 80)
        print("ЗАПРОС 2: СИНОНИМ")
        print("=" * 80)
        query2 = "электронная цифровая подпись"
        print(f"🔍 Поиск: '{query2}'")
        print()
        
        print("📊 ШАГ 1: Создание эмбеддинга запроса через Yandex API")
        print(f"   → Запрос: '{query2}'")
        print(f"   → Модель: {embedder.model_name}")
        print()
        
        print("📊 ШАГ 2: Поиск в Weaviate Cloud")
        results2 = store.search(query2, top_k=3)
        print()
        
        if results2:
            print("✅ РЕЗУЛЬТАТЫ ПОИСКА:")
            for i, result in enumerate(results2, 1):
                print(format_result(result, i))
        else:
            print("❌ Результаты не найдены")
        print()
        
        # 4. Сравнение результатов
        print("=" * 80)
        print("СРАВНЕНИЕ РЕЗУЛЬТАТОВ")
        print("=" * 80)
        print()
        
        if results1 and results2:
            best1 = results1[0]
            best2 = results2[0]
            
            print(f"📌 Запрос 1 ('{query1}'):")
            print(f"   Лучший score: {best1['score']:.4f}")
            print(f"   Схожесть: {best1['score'] * 100:.1f}%")
            print(f"   Текст: {best1['text'][:100]}...")
            print()
            
            print(f"📌 Запрос 2 ('{query2}'):")
            print(f"   Лучший score: {best2['score']:.4f}")
            print(f"   Схожесть: {best2['score'] * 100:.1f}%")
            print(f"   Текст: {best2['text'][:100]}...")
            print()
            
            print("📊 АНАЛИЗ:")
            score_diff = abs(best1['score'] - best2['score'])
            print(f"   Разница в score: {score_diff:.4f}")
            print(f"   Одинаковый источник: {'Да' if best1['source'] == best2['source'] else 'Нет'}")
            
            # Проверяем семантическое понимание
            same_text_start = best1['text'][:50] == best2['text'][:50]
            print(f"   Похожий текст: {'Да' if same_text_start else 'Нет'}")
            
            if best1['score'] > 0.6 and best2['score'] > 0.6:
                print(f"   ✅ Семантика понята: Оба запроса дали высокие scores")
            elif best2['score'] > 0.4:
                print(f"   ⚠️  Семантика понята частично: Синоним показал умеренный score")
            else:
                print(f"   ❌ Семантика не понята: Синоним показал низкий score")
        print()
        
        # 5. Итоговая информация
        print("=" * 80)
        print("✅ РЕЗУЛЬТАТЫ ТЕСТИРОВАНИЯ")
        print("=" * 80)
        print(f"✅ Запрос 1 ('{query1}'): найдено {len(results1)} результатов")
        print(f"✅ Запрос 2 ('{query2}'): найдено {len(results2)} результатов")
        print(f"📊 Хранилище: Weaviate Cloud")
        print(f"🔢 Размерность векторов: {embedder.dimension}")
        print()
        
        print("=" * 80)
        print("📸 ИНСТРУКЦИЯ ДЛЯ СКРИНШОТА:")
        print("=" * 80)
        print("1. Сделайте скриншот этого окна (весь вывод)")
        print("2. Особенно важны разделы:")
        print("   - 'ЗАПРОС 1: ТОЧНЫЙ ТЕРМИН'")
        print("   - 'ЗАПРОС 2: СИНОНИМ'")
        print("   - 'СРАВНЕНИЕ РЕЗУЛЬТАТОВ'")
        print("3. На скриншоте должны быть видны:")
        print("   - Score для каждого результата")
        print("   - Тексты результатов")
        print("   - Сравнение двух запросов")
        print("4. Сохраните скриншот как 'результаты_поиска.png'")
        print("=" * 80)
        
        store.close()
        return True
        
    except Exception as e:
        print()
        print("=" * 80)
        print("❌ ОШИБКА ПРИ ТЕСТИРОВАНИИ ПОИСКА")
        print("=" * 80)
        print(f"Ошибка: {e}")
        print()
        print("Возможные причины:")
        print("1. Не настроен .env файл:")
        print("   - YANDEX_API_KEY")
        print("   - YANDEX_FOLDER_ID")
        print("   - WEAVIATE_URL")
        print("   - WEAVIATE_API_KEY")
        print("2. В хранилище нет документов (запустите Этап 2)")
        print("3. Проблемы с подключением к Weaviate Cloud")
        print()
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    print()
    print("Начало выполнения Этапа 3...")
    print()
    
    success = test_search()
    
    if success:
        print()
        print("✅ Этап 3 выполнен успешно!")
        print("📁 Не забудьте сделать скриншот результатов поиска")
    else:
        print()
        print("❌ Этап 3 не выполнен. Проверьте ошибки выше.")
        sys.exit(1)

