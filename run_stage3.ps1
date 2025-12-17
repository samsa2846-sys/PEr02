# Скрипт для запуска Этапа 3 в PowerShell
# Использование: .\run_stage3.ps1

Write-Host "================================================================================" -ForegroundColor Cyan
Write-Host "ЭТАП 3: ТЕСТИРОВАНИЕ ПОИСКА В WEAVIATE CLOUD" -ForegroundColor Cyan
Write-Host "Используется: Yandex API для эмбеддингов запросов" -ForegroundColor Cyan
Write-Host "================================================================================" -ForegroundColor Cyan
Write-Host ""

# Проверяем наличие Python
try {
    $pythonVersion = python --version 2>&1
    Write-Host "Python найден: $pythonVersion" -ForegroundColor Green
} catch {
    Write-Host "ОШИБКА: Python не найден!" -ForegroundColor Red
    Write-Host "Установите Python или добавьте его в PATH" -ForegroundColor Yellow
    exit 1
}

Write-Host ""
Write-Host "Запуск скрипта тестирования поиска..." -ForegroundColor Yellow
Write-Host ""

# Запускаем скрипт
python stage3_test_search.py

# Проверяем результат
if ($LASTEXITCODE -eq 0) {
    Write-Host ""
    Write-Host "================================================================================" -ForegroundColor Green
    Write-Host "Скрипт выполнен успешно!" -ForegroundColor Green
    Write-Host "Не забудьте сделать скриншот результатов поиска" -ForegroundColor Green
    Write-Host "================================================================================" -ForegroundColor Green
} else {
    Write-Host ""
    Write-Host "================================================================================" -ForegroundColor Red
    Write-Host "Произошла ошибка при выполнении скрипта" -ForegroundColor Red
    Write-Host "Проверьте сообщения об ошибках выше" -ForegroundColor Red
    Write-Host "================================================================================" -ForegroundColor Red
}

Write-Host ""
Write-Host "Нажмите любую клавишу для выхода..."
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")

