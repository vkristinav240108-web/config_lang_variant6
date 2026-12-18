@echo off
REM Скрипт запуска транслятора конфигурационного языка (Вариант №6)

if "%~1"=="" (
    echo Использование:
    echo   run.bat translate ^<input.conf^>
    echo   run.bat test
    exit /b 1
)

if "%~1"=="translate" (
    shift
    python src\main.py -i %1
    exit /b %errorlevel%
)

if "%~1"=="test" (
    python tests\test_translator.py
    exit /b %errorlevel%
)

echo Неизвестная команда: %1
exit /b 1