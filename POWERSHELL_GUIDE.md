# 🪟 Руководство по использованию в PowerShell

## Быстрый старт

### Этап 2: Добавление документов

**Вариант 1: Через PowerShell скрипт (рекомендуется)**
```powershell
.\run_stage2.ps1 my_documents\файл1.txt my_documents\файл2.txt
```

**Вариант 2: Напрямую через Python**
```powershell
python stage2_yandex_weaviate_cloud.py my_documents\1.txt my_documents\2.txt
```

### Этап 3: Тестирование поиска

**Вариант 1: Через PowerShell скрипт (рекомендуется)**
```powershell
.\run_stage3.ps1
```

**Вариант 2: Напрямую через Python**
```powershell
python stage3_test_search.py
```

---

## Пошаговая инструкция

### 1. Откройте PowerShell

- Нажмите `Win + X` и выберите "Windows PowerShell" или "Терминал"
- Или найдите "PowerShell" в меню Пуск

### 2. Перейдите в папку проекта

```powershell
cd C:\Cursor\PEr02
```

Или если вы уже в папке проекта:
```powershell
pwd  # Проверка текущей директории
```

### 3. Выполните Этап 2

```powershell
python stage2_yandex_weaviate_cloud.py my_documents\1.txt my_documents\2.txt
```

### 4. Выполните Этап 3

```powershell
python stage3_test_search.py
```

---

## Использование PowerShell скриптов

### Создание скрипта для Этапа 2

Если хотите создать удобный скрипт для Этапа 2, создайте файл `run_stage2.ps1`:

```powershell
# run_stage2.ps1
param(
    [Parameter(Mandatory=$true)]
    [string]$File1,
    
    [Parameter(Mandatory=$true)]
    [string]$File2
)

Write-Host "Запуск Этапа 2..." -ForegroundColor Cyan
python stage2_yandex_weaviate_cloud.py $File1 $File2
```

Использование:
```powershell
.\run_stage2.ps1 my_documents\1.txt my_documents\2.txt
```

### Запуск Этапа 3

Просто выполните:
```powershell
.\run_stage3.ps1
```

Или напрямую:
```powershell
python stage3_test_search.py
```

---

## Решение проблем

### Ошибка: "python не распознан как команда"

**Решение 1:** Используйте полный путь к Python:
```powershell
C:\Users\ВашеИмя\AppData\Local\Programs\Python\Python3XX\python.exe stage3_test_search.py
```

**Решение 2:** Добавьте Python в PATH:
```powershell
$env:Path += ";C:\Users\ВашеИмя\AppData\Local\Programs\Python\Python3XX"
```

**Решение 3:** Используйте `py` вместо `python`:
```powershell
py stage3_test_search.py
```

### Ошибка: "Запрещено выполнение сценариев"

Если видите ошибку о политике выполнения скриптов:

```powershell
# Проверьте текущую политику
Get-ExecutionPolicy

# Если Restricted, измените на RemoteSigned (для текущей сессии)
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope Process

# Или для текущего пользователя
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### Ошибка с кодировкой (кракозябры)

Если видите кракозябры вместо русского текста:

```powershell
# Установите кодировку UTF-8
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
chcp 65001

# Затем запустите скрипт
python stage3_test_search.py
```

---

## Полезные команды PowerShell

### Проверка версии Python
```powershell
python --version
```

### Проверка установленных пакетов
```powershell
pip list
```

### Установка зависимостей
```powershell
python -m pip install weaviate-client requests python-dotenv tenacity tqdm
```

### Просмотр содержимого файла
```powershell
Get-Content my_documents\1.txt
```

### Проверка существования файла
```powershell
Test-Path my_documents\1.txt
```

### Просмотр переменных окружения
```powershell
Get-Content .env
```

---

## Пример полного выполнения

```powershell
# 1. Перейдите в папку проекта
cd C:\Cursor\PEr02

# 2. Проверьте файлы
Test-Path my_documents\1.txt
Test-Path my_documents\2.txt

# 3. Выполните Этап 2
python stage2_yandex_weaviate_cloud.py my_documents\1.txt my_documents\2.txt

# 4. Выполните Этап 3
python stage3_test_search.py

# 5. Скриншоты сохраняйте в папку screenshots
```

---

## Советы

1. **Используйте Tab для автодополнения** - начните вводить имя файла и нажмите Tab
2. **Используйте стрелки вверх/вниз** - для просмотра истории команд
3. **Копирование/вставка**: `Ctrl+C` / `Ctrl+V` или `Ctrl+Shift+C` / `Ctrl+Shift+V`
4. **Очистка экрана**: `Clear` или `Ctrl+L`

---

## Альтернатива: Использование CMD

Если PowerShell не работает, можете использовать обычную командную строку (CMD):

```cmd
cd C:\Cursor\PEr02
python stage3_test_search.py
```

Или используйте готовые `.bat` файлы:
```cmd
run_stage2.bat my_documents\1.txt my_documents\2.txt
```

