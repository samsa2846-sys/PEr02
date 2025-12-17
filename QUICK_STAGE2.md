# 🚀 Быстрый старт для Этапа 2

## Что нужно

1. **2 текстовых файла** с вашими документами (статьи, FAQ и т.д.)
2. **Yandex API ключ** и Folder ID (см. [YANDEX_SETUP.md](YANDEX_SETUP.md))
3. **Weaviate Cloud** кластер и API ключ

## Настройка

### 1. Создайте файл `.env`:

```env
# Yandex Cloud API
YANDEX_API_KEY=ваш_api_ключ_яндекс
YANDEX_FOLDER_ID=ваш_folder_id

# Weaviate Cloud
WEAVIATE_URL=https://your-cluster.weaviate.network
WEAVIATE_API_KEY=your_weaviate_api_key_here
```

### 2. Установите зависимости:

```bash
python -m pip install weaviate-client requests python-dotenv tenacity tqdm
```

## Запуск

### Вариант 1: Через командную строку (рекомендуется)

```bash
python stage2_yandex_weaviate_cloud.py путь/к/файлу1.txt путь/к/файлу2.txt
```

**Пример:**
```bash
python stage2_yandex_weaviate_cloud.py test_data.txt test_data/bank_docs.txt
```

### Вариант 2: Через скрипт (Windows)

```bash
run_stage2.bat путь/к/файлу1.txt путь/к/файлу2.txt
```

### Вариант 3: Через скрипт (Mac/Linux)

```bash
chmod +x run_stage2.sh
./run_stage2.sh путь/к/файлу1.txt путь/к/файлу2.txt
```

## Что произойдет

1. ✅ Загрузка ваших 2 файлов
2. ✅ Создание эмбеддингов через Yandex API
3. ✅ Добавление документов в Weaviate Cloud
4. ✅ Вывод подробного лога процесса

## Скриншот

После успешного выполнения сделайте скриншот всего вывода и сохраните как:
```
screenshots/добавление_документов.png
```

## Пример использования

```bash
# У вас есть два файла:
# - documents/article1.txt
# - documents/article2.txt

# Запустите:
python stage2_yandex_weaviate_cloud.py documents/article1.txt documents/article2.txt
```

## Устранение проблем

### Ошибка: "Не указан YANDEX_API_KEY"
- Проверьте файл `.env` в корне проекта
- Убедитесь, что переменные указаны без пробелов

### Ошибка: "Файл не найден"
- Проверьте правильность путей к файлам
- Используйте абсолютные пути или относительные от корня проекта

### Ошибка подключения к Weaviate Cloud
- Проверьте правильность URL (должен начинаться с `https://`)
- Проверьте правильность API ключа
- Убедитесь, что кластер активен

## Что используется

- ✅ **Yandex API** - для создания эмбеддингов (модель: text-search-doc, размерность: 256)
- ✅ **Weaviate Cloud** - для хранения векторов
- ❌ **НЕ используется OpenAI** - только Yandex API
- ❌ **НЕ используется локальный Weaviate** - только облачный

