@echo off
"%USERPROFILE%\AppData\Local\Programs\Python\Python312\python.exe" -I -B -S "%~dp0zero_hour.py"
if errorlevel 1 pause
