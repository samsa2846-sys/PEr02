# Скрипт для запуска Этапа 2 в PowerShell
# Использование: .\run_stage2.ps1 путь\к\файлу1.txt путь\к\файлу2.txt

param(
    [Parameter(Mandatory=$true)]
    [string]$File1,
    
    [Parameter(Mandatory=$true)]
    [string]$File2
)

Write-Host "================================================================================" -ForegroundColor Cyan
Write-Host "ЭТАП 2: ДОБАВЛЕНИЕ ДОКУМЕНТОВ В WEAVIATE CLOUD" -ForegroundColor Cyan
Write-Host "Используется: Yandex API для эмбеддингов" -ForegroundColor Cyan
Write-Host "================================================================================" -ForegroundColor Cyan
Write-Host ""

# Проверяем наличие файлов
if (-not (Test-Path $File1)) {
    Write-Host "ОШИБКА: Файл не найден: $File1" -ForegroundColor Red
    Write-Host ""
    Write-Host "Использование: .\run_stage2.ps1 путь\к\файлу1.txt путь\к\файлу2.txt" -ForegroundColor Yellow
    Write-Host ""
    Write-Host "Пример:" -ForegroundColor Yellow
    Write-Host "  .\run_stage2.ps1 my_documents\1.txt my_documents\2.txt" -ForegroundColor Yellow
    exit 1
}

if (-not (Test-Path $File2)) {
    Write-Host "ОШИБКА: Файл не найден: $File2" -ForegroundColor Red
    Write-Host ""
    Write-Host "Использование: .\run_stage2.ps1 путь\к\файлу1.txt путь\к\файлу2.txt" -ForegroundColor Yellow
    exit 1
}

Write-Host "Запуск скрипта с файлами:" -ForegroundColor Yellow
Write-Host "  Файл 1: $File1" -ForegroundColor White
Write-Host "  Файл 2: $File2" -ForegroundColor White
Write-Host ""

# Запускаем скрипт
python stage2_yandex_weaviate_cloud.py $File1 $File2

# Проверяем результат
if ($LASTEXITCODE -eq 0) {
    Write-Host ""
    Write-Host "================================================================================" -ForegroundColor Green
    Write-Host "Скрипт выполнен успешно!" -ForegroundColor Green
    Write-Host "Не забудьте сделать скриншот лога добавления документов" -ForegroundColor Green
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

