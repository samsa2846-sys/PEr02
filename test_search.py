"""
Скрипт для тестирования поиска (Этап 3 домашнего задания)
"""

import os
import sys
import logging
from pathlib import Path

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
        logging.FileHandler('test_search.log', mode='w', encoding='utf-8')
    ]
)
logger = logging.getLogger(__name__)


def format_result(result: dict, index: int) -> str:
    """Форматирует результат для красивого вывода"""
    score = result.get('score', 0)
    distance = result.get('distance', 0)
    similarity_percent = score * 100
    
    return f"""
🎯 Результат #{index + 1}
├─ Score: {score:.4f}
├─ Схожесть: {similarity_percent:.1f}%
├─ Расстояние: {distance:.4f}
├─ Источник: {result.get('source', 'N/A')}
├─ Чанк ID: {result.get('chunk_id', 'N/A')}
└─ Текст: {result['text'][:120]}...
"""


def test_search():
    """Тестирование поиска по разным запросам"""
    print("="*60)
    print("ЭТАП 3: ТЕСТИРОВАНИЕ ПОИСКА В WEAVIATE")
    print("="*60)
    
    try:
        # 1. Подключаемся к хранилищу
        logger.info("🔄 Подключение к Weaviate...")
        store = create_weaviate_store()
        
        # Проверяем, что есть документы
        stats = store.get_stats()
        if stats.get('total_documents', 0) == 0:
            print("❌ В хранилище нет документов! Сначала запустите add_documents.py")
            return
        
        print(f"📊 Документов в хранилище: {stats['total_documents']}")
        
        # 2. Запрос 1: Точный термин
        print("\n" + "="*60)
        print("ЗАПРОС 1: ТОЧНЫЙ ТЕРМИН")
        print("="*60)
        query1 = "ЭЦП"
        print(f"🔍 Поиск: '{query1}'")
        
        results1 = store.search(query1, top_k=int(os.getenv("TOP_K", 3)))
        
        if results1:
            for i, result in enumerate(results1):
                print(format_result(result, i))
        else:
            print("❌ Результаты не найдены")
        
        # 3. Запрос 2: Синоним
        print("\n" + "="*60)
        print("ЗАПРОС 2: СИНОНИМ")
        print("="*60)
        query2 = "электронная цифровая подпись"
        print(f"🔍 Поиск: '{query2}'")
        
        results2 = store.search(query2, top_k=int(os.getenv("TOP_K", 3)))
        
        if results2:
            for i, result in enumerate(results2):
                print(format_result(result, i))
        else:
            print("❌ Результаты не найдены")
        
        # 4. Дополнительный тест
        print("\n" + "="*60)
        print("ДОПОЛНИТЕЛЬНЫЙ ТЕСТ")
        print("="*60)
        query3 = "карта с кодами"
        print(f"🔍 Поиск: '{query3}'")
        
        results3 = store.search(query3, top_k=2)
        
        if results3:
            for i, result in enumerate(results3):
                print(format_result(result, i))
        
        # 5. Сравнение результатов
        print("\n" + "="*60)
        print("СРАВНЕНИЕ РЕЗУЛЬТАТОВ")
        print("="*60)
        
        if results1 and results2:
            best1 = results1[0]
            best2 = results2[0]
            
            print(f"📌 Запрос 1 ('{query1}'):")
            print(f"   Лучший score: {best1['score']:.4f}")
            print(f"   Текст: {best1['text'][:80]}...")
            
            print(f"\n📌 Запрос 2 ('{query2}'):")
            print(f"   Лучший score: {best2['score']:.4f}")
            print(f"   Текст: {best2['text'][:80]}...")
            
            print(f"\n📊 СРАВНЕНИЕ:")
            print(f"   Разница в score: {abs(best1['score'] - best2['score']):.4f}")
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
        
        return {
            "status": "success",
            "query1": query1,
            "query2": query2,
            "results1_count": len(results1),
            "results2_count": len(results2),
            "best_score1": results1[0]['score'] if results1 else 0,
            "best_score2": results2[0]['score'] if results2 else 0
        }
        
    except Exception as e:
        logger.error(f"❌ Ошибка при тестировании поиска: {e}")
        print(f"\n❌ ОШИБКА: {e}")
        return {"status": "error", "error": str(e)}


if __name__ == "__main__":
    print("Начало выполнения Этапа 3...\n")
    
    result = test_search()
    
    print("\n" + "="*60)
    print("ИНСТРУКЦИЯ ДЛЯ СКРИНШОТА:")
    print("="*60)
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
    print("="*60)
    
    # Сохраняем результаты
    with open("test_search_result.txt", "w", encoding="utf-8") as f:
        f.write(str(result))
    
    print(f"\n✅ Результаты сохранены в test_search_result.txt")

