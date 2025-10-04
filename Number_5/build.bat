     @echo off
echo Установка зависимостей...
pip install -r requirements.txt

echo Сборка приложения с PyInstaller...
pyinstaller --onefile --windowed --name "UFO_Game" ufo_app.py

echo Готово! Исполняемый файл находится в папке dist
pause