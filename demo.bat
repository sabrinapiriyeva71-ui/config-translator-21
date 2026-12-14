@echo off
setlocal
chcp 65001 >nul
pushd "%~dp0" || exit /b 1
set "PYTHONUTF8=1"
set "PYTHONPATH=%~dp0src"
set "venv_python=.venv\Scripts\python.exe"
if exist "%venv_python%" goto dependencies

echo Подготовка окружения Python...
where py >nul 2>nul
if errorlevel 1 (
    python -m venv .venv
) else (
    py -3 -m venv .venv
)
if errorlevel 1 goto python_error

:dependencies
"%venv_python%" -c "import tomllib" 2>nul
if errorlevel 1 goto python_error
"%venv_python%" -c "import conf21.grammar" 2>nul
if not errorlevel 1 goto examples
echo Первый запуск. Для установки зависимостей нужен интернет.
"%venv_python%" -m pip install --disable-pip-version-check .
if errorlevel 1 goto failed

:examples
echo.
echo [1/3] Библиотека. Результат в library.toml
call run.bat -o library.toml < examples\library.cfg
if errorlevel 1 goto failed
type library.toml
echo.
echo [2/3] Теплица. Результат в greenhouse.toml
call run.bat -o greenhouse.toml < examples\greenhouse.cfg
if errorlevel 1 goto failed
type greenhouse.toml
echo.
echo [3/3] Проверка программы
"%venv_python%" -m unittest discover -s tests -q
if errorlevel 1 goto failed
echo Готово. Оба файла TOML находятся в папке проекта.
popd
pause
exit /b 0

:python_error
echo Нужен Python 3.11 или новее. Проверьте версию Python и папку .venv.
:failed
echo Демонстрация остановлена. Сообщение об ошибке приведено выше.
popd
pause
exit /b 1
