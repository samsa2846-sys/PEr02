"""
Этап 2: Добавление документов
Использует:
- Yandex API для эмбеддингов
- Weaviate Cloud для хранения
"""

import os
import sys
import logging
from pathlib import Path
from typing import List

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
from weaviate.classes.config import Configure, DataType, Property
from dotenv import load_dotenv

load_dotenv()

# Настройка логирования для детального вывода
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
        """
        Инициализация Weaviate Cloud Store
        
        Args:
            embedder: YandexEmbedder для создания эмбеддингов
            class_name: Имя класса в Weaviate
        """
        self.embedder = embedder
        self.class_name = class_name
        
        # Получаем настройки из .env
        weaviate_url = os.getenv("WEAVIATE_URL")
        weaviate_api_key = os.getenv("WEAVIATE_API_KEY")
        
        if not weaviate_url:
            raise ValueError("Не указан WEAVIATE_URL в .env файле")
        if not weaviate_api_key:
            raise ValueError("Не указан WEAVIATE_API_KEY в .env файле")
        
        # Подключаемся к Weaviate Cloud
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
        
        # Создаем схему если нужно
        self._ensure_schema()
    
    def _ensure_schema(self):
        """Создание схемы если не существует"""
        try:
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
                        name="doc_id",
                        data_type=DataType.INT,
                        description="ID документа"
                    ),
                    Property(
                        name="source",
                        data_type=DataType.TEXT,
                        description="Источник документа"
                    ),
                    Property(
                        name="filename",
                        data_type=DataType.TEXT,
                        description="Имя файла"
                    )
                ]
            )
            
            logger.info(f"✅ Создан класс '{self.class_name}'")
            
        except Exception as e:
            logger.error(f"Ошибка при создании схемы: {e}")
            raise
    
    def add_texts(self, texts: List[str], metadata: List[dict] = None) -> List[str]:
        """
        Добавляет тексты в Weaviate Cloud
        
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
            
            # Генерируем эмбеддинги через Yandex API
            logger.info(f"Генерация эмбеддингов для {len(texts)} текстов через Yandex API...")
            embeddings = self.embedder.embed_batch(texts)
            
            # Подготавливаем объекты
            objects = []
            for i, (text, embedding) in enumerate(zip(texts, embeddings)):
                meta = metadata[i] if metadata and i < len(metadata) else {}
                
                obj_data = {
                    "text": text,
                    "doc_id": i,
                    "source": meta.get("source", "unknown"),
                    "filename": meta.get("filename", f"doc_{i+1}.txt")
                }
                
                # Создаем объект с вектором
                obj = weaviate.classes.data.DataObject(
                    properties=obj_data,
                    vector=embedding
                )
                objects.append(obj)
            
            # Добавляем в Weaviate Cloud
            logger.info(f"Добавление {len(objects)} объектов в Weaviate Cloud...")
            results = collection.data.insert_many(objects)
            
            logger.info(f"✅ Успешно добавлено {len(results.uuids)} объектов")
            return results.uuids
            
        except Exception as e:
            logger.error(f"❌ Ошибка при добавлении текстов: {e}")
            raise
    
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


def load_text_from_file(file_path: str) -> str:
    """Загружает текст из файла"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            return f.read().strip()
    except Exception as e:
        logger.error(f"Ошибка при чтении файла {file_path}: {e}")
        raise


def add_documents_from_files(file1_path: str, file2_path: str):
    """
    Добавляет документы из двух файлов в Weaviate Cloud
    
    Args:
        file1_path: Путь к первому файлу
        file2_path: Путь ко второму файлу
    """
    print("=" * 80)
    print("ЭТАП 2: ДОБАВЛЕНИЕ ДОКУМЕНТОВ В WEAVIATE CLOUD")
    print("Используется: Yandex API для эмбеддингов")
    print("=" * 80)
    print()
    
    try:
        # 1. Загружаем тексты из файлов
        print("📂 Загрузка файлов...")
        print(f"   → Файл 1: {file1_path}")
        text1 = load_text_from_file(file1_path)
        print(f"   ✅ Загружено: {len(text1)} символов, {len(text1.split())} слов")
        
        print(f"   → Файл 2: {file2_path}")
        text2 = load_text_from_file(file2_path)
        print(f"   ✅ Загружено: {len(text2)} символов, {len(text2.split())} слов")
        print()
        
        # 2. Инициализация Yandex Embedder
        print("🔄 Инициализация Yandex Embedder...")
        embedder = YandexEmbedder()
        print(f"   ✅ Yandex Embedder создан")
        print(f"   → Модель: {embedder.model_name}")
        print(f"   → Размерность: {embedder.dimension}")
        print()
        
        # 3. Инициализация Weaviate Cloud Store
        print("🔄 Подключение к Weaviate Cloud...")
        store = WeaviateCloudStore(embedder=embedder)
        print()
        
        # 4. Добавление документов
        print("=" * 80)
        print("🚀 ПРОЦЕСС ДОБАВЛЕНИЯ ДОКУМЕНТОВ")
        print("=" * 80)
        print()
        
        texts = [text1, text2]
        metadata = [
            {"source": "file1", "filename": Path(file1_path).name},
            {"source": "file2", "filename": Path(file2_path).name}
        ]
        
        print("📊 ШАГ 1: Создание эмбеддингов через Yandex API")
        print("   → Генерация векторных представлений для документов...")
        print(f"   → Используется модель: {embedder.model_name}")
        print(f"   → Размерность векторов: {embedder.dimension}")
        print()
        
        # Добавляем документы
        print("📊 ШАГ 2: Отправка в Weaviate Cloud")
        print("   → Добавление документов в векторное хранилище...")
        
        uuids = store.add_texts(texts, metadata)
        
        print(f"   ✅ Документы успешно добавлены")
        print(f"   → Получено UUID: {len(uuids)} объектов")
        print()
        
        # 5. Проверка добавления
        print("📊 ШАГ 3: Проверка добавления")
        stats = store.get_stats()
        print(f"   → Всего документов в хранилище: {stats.get('total_documents', 0)}")
        print()
        
        # 6. Итоговая информация
        print("=" * 80)
        print("✅ РЕЗУЛЬТАТЫ ДОБАВЛЕНИЯ")
        print("=" * 80)
        print(f"✅ Успешно добавлено документов: {len(texts)}")
        print(f"📊 Хранилище: Weaviate Cloud")
        print(f"🔢 Размерность векторов: {embedder.dimension}")
        print(f"🌐 URL Weaviate: {stats.get('weaviate_url')}")
        print(f"📦 UUID объектов: {len(uuids)}")
        print()
        
        # Показываем примеры добавленных документов
        print("📄 ПРИМЕРЫ ДОБАВЛЕННЫХ ДОКУМЕНТОВ:")
        print()
        for i, (text, meta) in enumerate(zip(texts, metadata), 1):
            preview = text[:150] + "..." if len(text) > 150 else text
            print(f"Документ {i} (из {meta['filename']}):")
            print(f"   {preview}")
            print()
        
        print("=" * 80)
        print("📸 ИНСТРУКЦИЯ ДЛЯ СКРИНШОТА:")
        print("=" * 80)
        print("1. Сделайте скриншот этого окна (весь вывод)")
        print("2. Особенно важны разделы:")
        print("   - 'ПРОЦЕСС ДОБАВЛЕНИЯ ДОКУМЕНТОВ'")
        print("   - 'ШАГ 1: Создание эмбеддингов через Yandex API'")
        print("   - 'ШАГ 2: Отправка в Weaviate Cloud'")
        print("   - 'РЕЗУЛЬТАТЫ ДОБАВЛЕНИЯ'")
        print("3. Сохраните скриншот как 'добавление_документов.png'")
        print("=" * 80)
        
        # Закрываем соединение
        store.close()
        
        return True
        
    except Exception as e:
        print()
        print("=" * 80)
        print("❌ ОШИБКА ПРИ ДОБАВЛЕНИИ ДОКУМЕНТОВ")
        print("=" * 80)
        print(f"Ошибка: {e}")
        print()
        print("Возможные причины:")
        print("1. Не настроен .env файл:")
        print("   - YANDEX_API_KEY")
        print("   - YANDEX_FOLDER_ID")
        print("   - WEAVIATE_URL (URL вашего кластера Weaviate Cloud)")
        print("   - WEAVIATE_API_KEY")
        print("2. Файлы не найдены или недоступны")
        print("3. Проблемы с подключением к Weaviate Cloud")
        print()
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(
        description="Этап 2: Добавление документов в Weaviate Cloud с использованием Yandex API"
    )
    parser.add_argument(
        "file1",
        type=str,
        help="Путь к первому текстовому файлу"
    )
    parser.add_argument(
        "file2",
        type=str,
        help="Путь ко второму текстовому файлу"
    )
    
    args = parser.parse_args()
    
    print()
    print("Начало выполнения Этапа 2...")
    print()
    
    file1 = args.file1
    file2 = args.file2
    
    # Проверяем наличие файлов
    if not Path(file1).exists():
        print(f"❌ Файл не найден: {file1}")
        print("   Проверьте правильность пути к первому файлу")
        sys.exit(1)
    
    if not Path(file2).exists():
        print(f"❌ Файл не найден: {file2}")
        print("   Проверьте правильность пути ко второму файлу")
        sys.exit(1)
    
    success = add_documents_from_files(file1, file2)
    
    if success:
        print()
        print("✅ Этап 2 выполнен успешно!")
        print("📁 Не забудьте сделать скриншот лога добавления документов")
    else:
        print()
        print("❌ Этап 2 не выполнен. Проверьте ошибки выше.")
        sys.exit(1)

