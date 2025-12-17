"""
Скрипт для автоматического запуска всех этапов домашнего задания
"""

import subprocess
import sys
import time
from pathlib import Path

def print_header(text):
    """Печатает заголовок"""
    print("\n" + "="*60)
    print(text)
    print("="*60 + "\n")

def run_command(command, description):
    """Выполняет команду и выводит результат"""
    print(f"🔄 {description}...")
    try:
        result = subprocess.run(
            command,
            shell=True,
            check=True,
            capture_output=True,
            text=True,
            encoding='utf-8'
        )
        print(f"✅ {description} - успешно")
        if result.stdout:
            print(result.stdout)
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Ошибка при {description.lower()}:")
        print(e.stderr)
        return False

def main():
    print_header("🚀 ЗАПУСК ВСЕХ ЭТАПОВ ДОМАШНЕГО ЗАДАНИЯ")
    
    # Проверяем наличие необходимых файлов
    required_files = [
        "docker-compose.yml",
        "yandex_embeddings.py",
        "weaviate_store_homework.py",
        "add_documents.py",
        "test_search.py",
        "analyze_results.py"
    ]
    
    missing_files = [f for f in required_files if not Path(f).exists()]
    if missing_files:
        print(f"❌ Отсутствуют файлы: {', '.join(missing_files)}")
        return
    
    # Этап 1: Запуск Weaviate
    print_header("ЭТАП 1: ЗАПУСК WEAVIATE")
    if not run_command("docker-compose up -d", "Запуск Weaviate"):
        print("⚠️  Продолжаем без проверки Weaviate...")
    
    # Ждем запуска Weaviate
    print("⏳ Ожидание запуска Weaviate (10 секунд)...")
    time.sleep(10)
    
    # Этап 2: Добавление документов
    print_header("ЭТАП 2: ДОБАВЛЕНИЕ ДОКУМЕНТОВ")
    if not run_command(f"{sys.executable} add_documents.py", "Добавление документов"):
        print("❌ Не удалось добавить документы. Проверьте логи.")
        return
    
    # Этап 3: Тестирование поиска
    print_header("ЭТАП 3: ТЕСТИРОВАНИЕ ПОИСКА")
    if not run_command(f"{sys.executable} test_search.py", "Тестирование поиска"):
        print("❌ Не удалось выполнить тестирование. Проверьте логи.")
        return
    
    # Этап 4: Анализ
    print_header("ЭТАП 4: АНАЛИЗ РЕЗУЛЬТАТОВ")
    if not run_command(f"{sys.executable} analyze_results.py", "Анализ результатов"):
        print("⚠️  Анализ не выполнен, но это не критично.")
    
    # Итоги
    print_header("✅ ВСЕ ЭТАПЫ ВЫПОЛНЕНЫ")
    print("📁 Проверьте следующие файлы:")
    print("   - add_documents_result.txt")
    print("   - test_search_result.txt")
    print("   - analysis_result.txt")
    print("\n📸 Не забудьте сделать скриншоты:")
    print("   - screenshots/добавление_документов.png")
    print("   - screenshots/результаты_поиска.png")
    print("\n💡 Для остановки Weaviate выполните: docker-compose down")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️  Прервано пользователем")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Неожиданная ошибка: {e}")
        sys.exit(1)

