"""
Скрипт для анализа результатов (Этап 4 домашнего задания)
"""

import json
from pathlib import Path


def load_results():
    """Загружает результаты из файлов"""
    results = {}
    
    # Загружаем результаты добавления документов
    add_file = Path("add_documents_result.txt")
    if add_file.exists():
        with open(add_file, 'r', encoding='utf-8') as f:
            content = f.read()
            try:
                results['add'] = eval(content)
            except:
                results['add'] = {"raw": content}
    
    # Загружаем результаты поиска
    search_file = Path("test_search_result.txt")
    if search_file.exists():
        with open(search_file, 'r', encoding='utf-8') as f:
            content = f.read()
            try:
                results['search'] = eval(content)
            except:
                results['search'] = {"raw": content}
    
    return results


def generate_analysis():
    """Генерирует анализ результатов"""
    results = load_results()
    
    print("="*60)
    print("ЭТАП 4: АНАЛИЗ РЕЗУЛЬТАТОВ")
    print("="*60)
    
    score1 = 0
    score2 = 0
    
    if 'search' in results:
        search_data = results['search']
        
        print("\n📊 РЕЗУЛЬТАТЫ ТЕСТИРОВАНИЯ:")
        print(f"   Запрос 1: '{search_data.get('query1', 'N/A')}'")
        print(f"   Запрос 2: '{search_data.get('query2', 'N/A')}'")
        
        score1 = search_data.get('best_score1', 0)
        score2 = search_data.get('best_score2', 0)
        
        print(f"   Score точного термина: {score1:.4f}")
        print(f"   Score синонима: {score2:.4f}")
        
        # Анализ
        print("\n🔍 АНАЛИЗ (3 предложения):")
        print("1. ", end="")
        if score1 > 0.7:
            if score2 > 0.6:
                print(f"Точный поиск показал высокий score ({score1:.2%}), синоним также показал хороший результат ({score2:.2%}), что говорит о хорошем семантическом понимании.")
            else:
                print(f"Точный поиск показал высокий score ({score1:.2%}), но синоним дал более низкий результат ({score2:.2%}), что указывает на ограниченное семантическое понимание.")
        else:
            print(f"Оба запроса показали умеренные результаты (точный: {score1:.2%}, синоним: {score2:.2%}).")
        
        print("2. ", end="")
        if abs(score1 - score2) < 0.15:
            print("Система успешно нашла релевантные документы для синонима, что подтверждает способность векторного поиска понимать смысловую близость терминов.")
        else:
            print("Разница в scores значительная, что может указывать на необходимость улучшения эмбеддингов или настройки модели.")
        
        print("3. ", end="")
        print("Для улучшения результатов можно уменьшить размер чанков (150-200 символов), увеличить TOP_K до 5-7, и добавить гибридный поиск (векторный + ключевые слова) для лучшего баланса между точностью и полнотой.")
    
    if 'add' in results:
        add_data = results['add']
        print(f"\n📈 СТАТИСТИКА ХРАНИЛИЩА:")
        print(f"   Добавлено документов: {add_data.get('documents_added', 0)}")
        print(f"   Всего чанков: {add_data.get('chunks_count', 0)}")
        
        if 'stats' in add_data:
            stats = add_data['stats']
            print(f"   Размерность векторов: {stats.get('embedding_dimension', 'N/A')}")
    
    print("\n" + "="*60)
    print("РЕКОМЕНДАЦИИ ПО УЛУЧШЕНИЮ:")
    print("="*60)
    print("1. 📏 Размер чанков: Оптимально 150-300 символов")
    print("2. 🔢 TOP_K: Начинать с 3-5, увеличивать при необходимости")
    print("3. 🔍 Гибридный поиск: Добавить поиск по ключевым словам")
    print("4. 🏷️  Метаданные: Добавить больше полей для фильтрации")
    print("5. 📊 Мониторинг: Логировать все запросы для анализа")
    print("="*60)
    
    # Сохраняем анализ
    analysis_text = f"""
АНАЛИЗ РЕЗУЛЬТАТОВ ДОМАШНЕГО ЗАДАНИЯ

1. СРАВНЕНИЕ SCORES:
   - Точный запрос: {score1:.2%}
   - Синоним: {score2:.2%}
   - Разница: {abs(score1 - score2):.2%}

2. СЕМАНТИЧЕСКИЙ ПОИСК:
   - Синоним понят: {'Да' if score2 > 0.5 else 'Нет'}
   - Качество: {'Высокое' if score2 > 0.7 else 'Среднее' if score2 > 0.5 else 'Низкое'}

3. РЕКОМЕНДАЦИИ:
   - Уменьшить размер чанков до 200 символов
   - Увеличить TOP_K до 5 для более полного покрытия
   - Добавить препроцессинг текста (очистка, нормализация)
   - Тестировать разные модели эмбеддингов
"""
    
    with open("analysis_result.txt", "w", encoding="utf-8") as f:
        f.write(analysis_text)
    
    print(f"\n✅ Анализ сохранен в analysis_result.txt")


if __name__ == "__main__":
    generate_analysis()

