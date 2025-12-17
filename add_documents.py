"""
Скрипт для добавления документов (Этап 2 домашнего задания)
"""

import os
import sys
import logging
import re
from pathlib import Path

# Добавляем текущую директорию в путь
sys.path.append(str(Path(__file__).parent))

from weaviate_store_homework import create_weaviate_store
from dotenv import load_dotenv

load_dotenv()

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler('add_documents.log', mode='w', encoding='utf-8')
    ]
)
logger = logging.getLogger(__name__)

# Тексты из домашнего задания
TEXTS = [
    """ПРАВИЛА БЕЗОПАСНОСТИ И ОСОБЕННОСТИ ПОДПИСАНИЯ

КАРТЫ С КОДАМИ:
- Выдаются банком в момент получения ЭЦП
- Обязательны для владельцев ЭЦП с правом второй подписи
- Содержат ограниченное количество кодов
- Код запрашивается произвольно, не в каждом сеансе
- Один код используется только один раз за сеанс
- При невводе кода операция прерывается

КАРТА С ДИСПЛЕЕМ (ГЕНЕРАТОР КОДОВ):
- Альтернатива карте с кодами
- Генерирует коды динамически
- При повреждении можно использовать резервную карту доступа
- Резервную карту получают в офисе банка

СМС-ПОДТВЕРЖДЕНИЕ:
- Для низкорисковых операций
- SMS отправляется на номер с "Базовым" пакетом информирования
- Документ можно отредактировать до отправки
- Статусы документа: "Готовится", "Отбракован", "Подписан"

ВАЖНО: Храните карты и генераторы кодов в безопасном месте, не передавайте третьим лицам.""",
    
    """СПОСОБЫ ПОДПИСАНИЯ ДОКУМЕНТОВ В ИНТЕРНЕТ-БАНКЕ

Документы и операции в интернет-банке, в зависимости от степени риска можно подписать различными способами:

1. ЭЛЕКТРОННАЯ ЦИФРОВАЯ ПОДПИСЬ (ЭЦП)
Основной способ подписания. Выдается банком при подключении к интернет-банку.
Требуется установка специального программного обеспечения на компьютер.

2. ЭЦП + КАРТА С КОДАМИ
Повышенная безопасность. В дополнение к ЭЦП требуется ввести одноразовый код с карты.
Карта выдается всем владельцам ЭЦП с правом второй подписи.

3. КАРТА С ДИСПЛЕЕМ
Альтернативный способ. Генерирует одноразовые коды для подтверждения операций.
Можно использовать как основной или резервный способ подписания.

4. СМС-КОД
Для операций с низким уровнем риска. Код приходит в SMS на мобильный телефон.
Требуется подключенный "Базовый" пакет СМС-информирования.

При выборе способа подписания учитывайте уровень риска операции и доступные средства безопасности."""
]


def split_into_chunks(text: str, chunk_size: int = 300) -> list:
    """
    Разбивает текст на чанки по предложениям
    
    Args:
        text: Исходный текст
        chunk_size: Максимальный размер чанка
        
    Returns:
        Список чанков
    """
    # Разбиваем на предложения
    sentences = re.split(r'(?<=[.!?])\s+', text)
    
    chunks = []
    current_chunk = ""
    
    for sentence in sentences:
        # Если добавление предложения не превысит лимит
        if len(current_chunk) + len(sentence) <= chunk_size:
            if current_chunk:
                current_chunk += " " + sentence
            else:
                current_chunk = sentence
        else:
            # Сохраняем текущий чанк и начинаем новый
            if current_chunk:
                chunks.append(current_chunk.strip())
            current_chunk = sentence
    
    # Добавляем последний чанк
    if current_chunk:
        chunks.append(current_chunk.strip())
    
    return chunks


def add_documents():
    """Основная функция добавления документов"""
    print("="*60)
    print("ЭТАП 2: ДОБАВЛЕНИЕ ДОКУМЕНТОВ В WEAVIATE")
    print("="*60)
    
    try:
        # 1. Создаем хранилище
        logger.info("🔄 Создание хранилища Weaviate...")
        store = create_weaviate_store()
        
        # 2. Разбиваем тексты на чанки
        logger.info("📝 Разбиение текстов на чанки...")
        all_chunks = []
        metadata_list = []
        
        for doc_idx, text in enumerate(TEXTS):
            chunks = split_into_chunks(text, chunk_size=int(os.getenv("CHUNK_SIZE", 300)))
            all_chunks.extend(chunks)
            
            # Создаем метаданные для каждого чанка
            for chunk_idx, chunk in enumerate(chunks):
                metadata = {
                    "source": f"doc_{doc_idx + 1}",
                    "doc_id": doc_idx,
                    "chunk_num": chunk_idx,
                    "total_chunks": len(chunks),
                    "text_length": len(chunk)
                }
                metadata_list.append(metadata)
        
        logger.info(f"📊 Создано {len(all_chunks)} чанков из {len(TEXTS)} документов")
        
        # 3. Добавляем в Weaviate
        logger.info("🚀 Добавление документов в Weaviate...")
        print("\n" + "="*60)
        print("ПРОЦЕСС ДОБАВЛЕНИЯ:")
        print("="*60)
        
        uuids = store.add_texts(all_chunks, metadata_list)
        
        # 4. Получаем статистику
        stats = store.get_stats()
        
        print("\n" + "="*60)
        print("РЕЗУЛЬТАТЫ ДОБАВЛЕНИЯ:")
        print("="*60)
        print(f"✅ Успешно добавлено: {len(uuids)} документов")
        print(f"📊 Всего в хранилище: {stats.get('total_documents', 0)} документов")
        print(f"🎯 Класс: {stats.get('class_name')}")
        print(f"🔢 Размерность векторов: {stats.get('embedding_dimension')}")
        print(f"🌐 URL Weaviate: {stats.get('weaviate_url')}")
        
        # 5. Показываем примеры добавленных документов
        print("\n" + "="*60)
        print("ПРИМЕРЫ ДОБАВЛЕННЫХ ДОКУМЕНТОВ:")
        print("="*60)
        
        # Получаем несколько документов для демонстрации
        if uuids:
            # Получаем коллекцию
            collection = store.client.collections.get(store.class_name)
            sample = collection.query.fetch_objects(limit=3)
            
            for i, obj in enumerate(sample.objects):
                print(f"\n📄 Пример {i + 1}:")
                text_preview = obj.properties["text"][:150] + "..." if len(obj.properties["text"]) > 150 else obj.properties["text"]
                print(f"   Текст: {text_preview}")
                print(f"   Источник: {obj.properties['source']}")
                print(f"   Чанк ID: {obj.properties['chunk_id']}")
        
        return {
            "status": "success",
            "documents_added": len(uuids),
            "chunks_count": len(all_chunks),
            "stats": stats
        }
        
    except Exception as e:
        logger.error(f"❌ Ошибка при добавлении документов: {e}")
        print(f"\n❌ ОШИБКА: {e}")
        return {"status": "error", "error": str(e)}


if __name__ == "__main__":
    print("Начало выполнения Этапа 2...\n")
    
    # Запускаем добавление документов
    result = add_documents()
    
    print("\n" + "="*60)
    print("ИНСТРУКЦИЯ ДЛЯ СКРИНШОТА:")
    print("="*60)
    print("1. Сделайте скриншот этого окна (весь вывод)")
    print("2. Особенно важны строки:")
    print("   - 'Создание хранилища Weaviate...'")
    print("   - 'Разбиение текстов на чанки...'")
    print("   - 'Добавление документов в Weaviate...'")
    print("   - 'Успешно добавлено: X документов'")
    print("3. Сохраните скриншот как 'добавление_документов.png'")
    print("="*60)
    
    # Создаем папку для скриншотов если нет
    screenshots_dir = Path("screenshots")
    screenshots_dir.mkdir(exist_ok=True)
    
    # Сохраняем логи
    with open("add_documents_result.txt", "w", encoding="utf-8") as f:
        f.write(str(result))
    
    print(f"\n✅ Результат сохранен в add_documents_result.txt")
    print("📁 Скриншоты сохраняйте в папку: screenshots/")

