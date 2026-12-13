@echo off
setlocal
pushd "%~dp0" || exit /b 1
if "%~1"=="" (
    if exist "engineering\delta-front\ACS-review.html" (
        start "" "engineering\delta-front\ACS-review.html"
    ) else if exist "engineering\workbench\sample\ACS-review.html" (
        start "" "engineering\workbench\sample\ACS-review.html"
    ) else if exist "..\ACS-review.html" (
        start "" "..\ACS-review.html"
    ) else (
        echo Use ACS.cmd build --open to create a review.
    )
    popd
    exit /b 0
)
set "PYTHONNOUSERSITE=1"
set "PYTHONUTF8=1"
set "UV_CACHE_DIR=%CD%\.work\uv-cache"
set "UV_LINK_MODE=copy"
set "UV_NO_PROGRESS=1"
set "MPLCONFIGDIR=%CD%\.work\mpl"
set "PY=.venv\Scripts\python.exe"
if /I "%~1"=="setup" goto setup
if not exist "%PY%" (
    echo Run ACS.cmd setup from the project first.
    popd
    exit /b 1
)
"%PY%" -IB "engineering\workbench\run.py" %*
set "RC=%ERRORLEVEL%"
popd
exit /b %RC%

:setup
if /I "%~2"=="--offline" set "UV_OFFLINE=1"
where uv >nul 2>&1 || (echo Install uv first. See engineering\workbench\README.md. & exit /b 1)
if not exist "%PY%" (
    if exist ".venv" (echo Existing .venv is missing its Python. Preserve it and use a clean checkout. & exit /b 1)
    uv venv --python 3.12 .venv || exit /b 1
)
"%PY%" -I -c "import sys; sys.exit(0 if sys.version_info[:2]==(3,12) and sys.prefix!=sys.base_prefix else 'Use a clean checkout with a Python 3.12 virtual environment.')" || exit /b 1
set "WHEELS="
if exist ".work\wheels\" set "WHEELS=--find-links .work\wheels"
uv pip install --offline --python "%PY%" %WHEELS% --only-binary :all: -r engineering\workbench\requirements-win-py312.txt
if errorlevel 1 (
    if /I "%~2"=="--offline" exit /b 1
    uv pip install --python "%PY%" --only-binary :all: -r engineering\workbench\requirements-win-py312.txt || exit /b 1
)
uv pip check --python "%PY%" || exit /b 1
"%PY%" -IB engineering\workbench\run.py doctor
set "RC=%ERRORLEVEL%"
popd
exit /b %RC%
