# 🚀 Быстрый старт для домашнего задания

## Шаг 1: Настройка окружения

```bash
# 1. Создайте виртуальное окружение
python -m venv venv

# 2. Активируйте его
# Windows:
venv\Scripts\activate
# Mac/Linux:
source venv/bin/activate

# 3. Установите зависимости
pip install -r requirements_homework.txt
```

## Шаг 2: Настройка переменных окружения

```bash
# Скопируйте пример файла
copy env.example .env  # Windows
cp env.example .env    # Mac/Linux

# Откройте .env и заполните:
# - YANDEX_API_KEY
# - YANDEX_FOLDER_ID
```

## Шаг 3: Запуск Weaviate

```bash
# Запустите Weaviate в Docker
docker-compose up -d

# Проверьте, что он работает
curl http://localhost:8080/v1/.well-known/ready
```

## Шаг 4: Выполнение домашнего задания

### Вариант 1: Автоматический запуск всех этапов

```bash
python run_all.py
```

### Вариант 2: Пошаговое выполнение

```bash
# Этап 2: Добавление документов
python add_documents.py

# Этап 3: Тестирование поиска
python test_search.py

# Этап 4: Анализ результатов
python analyze_results.py
```

## Шаг 5: Скриншоты

После выполнения этапов 2 и 3 сделайте скриншоты:
- `screenshots/добавление_документов.png`
- `screenshots/результаты_поиска.png`

## Остановка Weaviate

```bash
docker-compose down
```

## 📚 Подробная инструкция

См. [HOMEWORK_INSTRUCTIONS.md](HOMEWORK_INSTRUCTIONS.md) для полной инструкции.

