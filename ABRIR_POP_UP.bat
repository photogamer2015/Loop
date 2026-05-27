@echo off
cd /d "%~dp0"

REM ============================================================
REM  Configura aqui tus credenciales de Google OAuth.
REM  Ve a https://console.cloud.google.com/apis/credentials
REM  Crea un OAuth Client ID tipo "Web application"
REM  Authorized redirect URI: http://127.0.0.1:8000/accounts/google/login/callback/
REM  Luego pega aqui el Client ID y Client Secret.
REM ============================================================
set GOOGLE_CLIENT_ID=PEGA_AQUI_TU_CLIENT_ID
set GOOGLE_CLIENT_SECRET=PEGA_AQUI_TU_CLIENT_SECRET

echo ============================================================
echo  Instalando dependencias...
echo ============================================================
python -m pip install -r requirements.txt
if errorlevel 1 (
    echo.
    echo ERROR: Fallo la instalacion de dependencias.
    echo Revisa el mensaje de arriba. Posibles causas:
    echo   - No tienes conexion a internet.
    echo   - Tu version de Python es muy nueva ^(3.14^) y alguna
    echo     dependencia no la soporta todavia.
    echo.
    pause
    exit /b 1
)

echo.
echo Verificando que django-allauth quedo instalado...
python -c "import allauth; print('allauth OK, version:', allauth.__version__)"
if errorlevel 1 (
    echo.
    echo ERROR: django-allauth no se instalo correctamente.
    echo Intenta manualmente desde una terminal:
    echo     python -m pip install django-allauth
    echo.
    pause
    exit /b 1
)

echo.
echo ============================================================
echo  Aplicando migraciones...
echo ============================================================
python manage.py migrate
if errorlevel 1 (
    echo.
    echo ERROR: Fallo la migracion. Revisa el mensaje de arriba.
    pause
    exit /b 1
)

echo.
echo ============================================================
echo  Iniciando Loop...
echo  Cuando aparezca el servidor, abre http://127.0.0.1:8000/
echo  Para cerrar, presiona Ctrl+C en esta ventana.
echo ============================================================
echo.
python manage.py runserver
pause
