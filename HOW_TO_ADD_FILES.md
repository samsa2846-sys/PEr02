# 📁 Как загрузить ваши файлы для Этапа 2

## Вариант 1: Просто положите файлы в папку проекта (рекомендуется)

### Шаг 1: Создайте папку для ваших файлов

Создайте папку `my_documents` в корне проекта (рядом с `stage2_yandex_weaviate_cloud.py`):

```
PEr02/
├── stage2_yandex_weaviate_cloud.py
├── my_documents/          ← Создайте эту папку
│   ├── file1.txt          ← Ваш первый файл
│   └── file2.txt          ← Ваш второй файл
├── .env
└── ...
```

### Шаг 2: Скопируйте ваши файлы в эту папку

Просто скопируйте ваши 2 текстовых файла в папку `my_documents/`

### Шаг 3: Запустите скрипт

```bash
python stage2_yandex_weaviate_cloud.py my_documents/file1.txt my_documents/file2.txt
```

---

## Вариант 2: Используйте существующую папку test_data

Если у вас уже есть папка `test_data/`, можете положить файлы туда:

```
PEr02/
├── stage2_yandex_weaviate_cloud.py
├── test_data/
│   ├── bank_docs.txt      ← Уже есть
│   ├── my_file1.txt       ← Ваш первый файл (добавьте сюда)
│   └── my_file2.txt       ← Ваш второй файл (добавьте сюда)
└── ...
```

Запуск:
```bash
python stage2_yandex_weaviate_cloud.py test_data/my_file1.txt test_data/my_file2.txt
```

---

## Вариант 3: Положите файлы прямо в корень проекта

Можете положить файлы прямо в корень проекта:

```
PEr02/
├── stage2_yandex_weaviate_cloud.py
├── document1.txt          ← Ваш первый файл
├── document2.txt         ← Ваш второй файл
└── ...
```

Запуск:
```bash
python stage2_yandex_weaviate_cloud.py document1.txt document2.txt
```

---

## Вариант 4: Используйте абсолютные пути

Если файлы находятся в другом месте на диске:

**Windows:**
```bash
python stage2_yandex_weaviate_cloud.py "C:\Users\ВашеИмя\Documents\file1.txt" "C:\Users\ВашеИмя\Documents\file2.txt"
```

**Mac/Linux:**
```bash
python stage2_yandex_weaviate_cloud.py "/home/username/documents/file1.txt" "/home/username/documents/file2.txt"
```

---

## 📝 Примеры использования

### Пример 1: Файлы в папке проекта
```bash
# Структура:
# PEr02/
#   ├── my_files/
#   │   ├── article1.txt
#   │   └── article2.txt

python stage2_yandex_weaviate_cloud.py my_files/article1.txt my_files/article2.txt
```

### Пример 2: Файлы в корне проекта
```bash
# Структура:
# PEr02/
#   ├── text1.txt
#   └── text2.txt

python stage2_yandex_weaviate_cloud.py text1.txt text2.txt
```

### Пример 3: Файлы с пробелами в именах
```bash
# Если в имени файла есть пробелы, используйте кавычки:
python stage2_yandex_weaviate_cloud.py "my file 1.txt" "my file 2.txt"
```

---

## ✅ Проверка перед запуском

Перед запуском убедитесь, что:

1. ✅ Файлы существуют и доступны для чтения
2. ✅ Файлы содержат текст (не пустые)
3. ✅ Пути указаны правильно (относительно корня проекта или абсолютные)

### Как проверить, что файлы найдены:

**Windows (PowerShell):**
```powershell
# Проверка существования файла
Test-Path "my_documents/file1.txt"

# Просмотр содержимого
Get-Content "my_documents/file1.txt"
```

**Mac/Linux:**
```bash
# Проверка существования файла
ls -la my_documents/file1.txt

# Просмотр содержимого
cat my_documents/file1.txt
```

---

## 🎯 Рекомендуемая структура проекта

```
PEr02/
├── stage2_yandex_weaviate_cloud.py    ← Скрипт для запуска
├── .env                                ← Настройки (Yandex API, Weaviate)
├── my_documents/                       ← Ваши файлы (создайте эту папку)
│   ├── document1.txt                   ← Первый файл
│   └── document2.txt                   ← Второй файл
├── screenshots/                         ← Сюда сохраните скриншот
│   └── добавление_документов.png
└── ...
```

---

## 💡 Советы

1. **Используйте простые имена файлов** без специальных символов
2. **Проверьте кодировку файлов** - должны быть UTF-8
3. **Убедитесь, что файлы не пустые** - должны содержать текст
4. **Используйте относительные пути** - проще и удобнее

---

## ❓ Частые вопросы

### В: Можно ли использовать файлы .docx или .pdf?
**О:** Нет, скрипт работает только с текстовыми файлами (.txt). Если у вас .docx или .pdf, сначала конвертируйте их в .txt.

### В: Сколько текста должно быть в файлах?
**О:** Рекомендуется по 10-15 строк в каждом файле, но можно и больше.

### В: Что если файлы очень большие?
**О:** Скрипт обработает их, но для домашнего задания достаточно небольших файлов.

### В: Можно ли использовать файлы из интернета?
**О:** Нет, файлы должны быть на вашем компьютере. Скачайте их сначала.

---

## 🚀 Быстрый старт

1. Создайте папку `my_documents` в проекте
2. Скопируйте туда ваши 2 текстовых файла
3. Запустите:
   ```bash
   python stage2_yandex_weaviate_cloud.py my_documents/файл1.txt my_documents/файл2.txt
   ```

Готово! 🎉

