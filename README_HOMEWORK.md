# 📚 Домашнее задание: RAG система с Weaviate и Yandex Embeddings

Этот проект содержит полную реализацию домашнего задания по созданию RAG (Retrieval-Augmented Generation) системы с использованием:
- **Weaviate** - векторное хранилище
- **Yandex Embeddings API** - для создания эмбеддингов
- **Python** - язык программирования

## 📁 Структура проекта

```
PEr02/
├── 📄 Основные файлы для домашнего задания:
│   ├── docker-compose.yml              # Конфигурация Weaviate
│   ├── yandex_embeddings.py            # Модуль работы с Yandex API
│   ├── weaviate_store_homework.py      # Модуль работы с Weaviate
│   ├── add_documents.py                # Этап 2: Добавление документов
│   ├── test_search.py                  # Этап 3: Тестирование поиска
│   ├── analyze_results.py              # Этап 4: Анализ результатов
│   └── run_all.py                      # Автоматический запуск всех этапов
│
├── 📚 Документация:
│   ├── HOMEWORK_INSTRUCTIONS.md        # Полная инструкция
│   ├── QUICKSTART.md                   # Быстрый старт
│   ├── YANDEX_SETUP.md                 # Настройка Yandex API
│   └── README_HOMEWORK.md              # Этот файл
│
├── ⚙️ Конфигурация:
│   ├── env.example                     # Пример файла .env
│   └── requirements_homework.txt       # Зависимости для домашнего задания
│
└── 📂 Данные:
    ├── test_data/
    │   └── bank_docs.txt               # Тестовые документы
    └── screenshots/                     # Папка для скриншотов
```

## 🚀 Быстрый старт

### 1. Установка зависимостей

```bash
# Создайте виртуальное окружение
python -m venv venv
venv\Scripts\activate  # Windows
source venv/bin/activate  # Mac/Linux

# Установите зависимости
pip install -r requirements_homework.txt
```

### 2. Настройка переменных окружения

```bash
# Скопируйте пример файла
copy env.example .env  # Windows
cp env.example .env    # Mac/Linux

# Откройте .env и заполните:
# - YANDEX_API_KEY (см. YANDEX_SETUP.md)
# - YANDEX_FOLDER_ID
```

### 3. Запуск Weaviate

```bash
docker-compose up -d
```

### 4. Выполнение домашнего задания

**Вариант 1: Автоматически (рекомендуется)**
```bash
python run_all.py
```

**Вариант 2: Пошагово**
```bash
# Этап 2
python add_documents.py

# Этап 3
python test_search.py

# Этап 4
python analyze_results.py
```

## 📋 Этапы выполнения

### Этап 2: Добавление документов
- Разбиение текстов на чанки
- Генерация эмбеддингов через Yandex API
- Сохранение в Weaviate
- **Результат**: Скриншот процесса добавления

### Этап 3: Тестирование поиска
- Поиск по точному термину ("ЭЦП")
- Поиск по синониму ("электронная цифровая подпись")
- Сравнение результатов
- **Результат**: Скриншот результатов поиска с scores

### Этап 4: Анализ
- Анализ качества поиска
- Сравнение scores
- Рекомендации по улучшению
- **Результат**: Файл analysis_result.txt с 3 предложениями анализа

## 📸 Требуемые скриншоты

После выполнения сохраните скриншоты в папку `screenshots/`:
1. `добавление_документов.png` - вывод `add_documents.py`
2. `результаты_поиска.png` - вывод `test_search.py`

## 🔧 Устранение проблем

### Weaviate не запускается
```bash
docker-compose down
docker-compose up -d
docker-compose logs weaviate
```

### Ошибка импорта модулей
```bash
# Убедитесь, что вы в виртуальном окружении
pip install --force-reinstall -r requirements_homework.txt
```

### Проблемы с Yandex API
См. подробную инструкцию в [YANDEX_SETUP.md](YANDEX_SETUP.md)

## 📚 Дополнительная документация

- **[HOMEWORK_INSTRUCTIONS.md](HOMEWORK_INSTRUCTIONS.md)** - Полная инструкция со всеми деталями
- **[QUICKSTART.md](QUICKSTART.md)** - Краткая инструкция по быстрому старту
- **[YANDEX_SETUP.md](YANDEX_SETUP.md)** - Подробная инструкция по настройке Yandex API

## ✅ Чеклист выполнения

- [ ] Установлены все зависимости
- [ ] Настроен `.env` файл с Yandex API ключами
- [ ] Запущен Weaviate (`docker-compose up -d`)
- [ ] Выполнен Этап 2 (`python add_documents.py`)
- [ ] Сделан скриншот добавления документов
- [ ] Выполнен Этап 3 (`python test_search.py`)
- [ ] Сделан скриншот результатов поиска
- [ ] Выполнен Этап 4 (`python analyze_results.py`)
- [ ] Сохранен файл `analysis_result.txt`

## 🎓 Что вы изучите

- Работа с векторными базами данных (Weaviate)
- Создание эмбеддингов через API (Yandex)
- Семантический поиск по документам
- Анализ качества поиска
- Оптимизация параметров RAG системы

## 📝 Лицензия

MIT License - используйте свободно в своих проектах.

---

**Удачи с выполнением домашнего задания! 🚀**

