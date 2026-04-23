@echo off

echo *** Move to project directory  ***
cd /d "C:\Users\slade1\vs_code\URL"

if not exist .\logs mkdir .\logs

ECHO *** Generate timestamp  ***
for /f "tokens=1-4 delims=/ " %%a in ("%date%") do (
    set yyyy=%%d
    set mm=%%b
    set dd=%%c
)
for /f "tokens=1-3 delims=:." %%a in ("%time%") do (
    set hh=%%a
    set min=%%b
    set sec=%%c
)
set TIMESTAMP=%yyyy%-%mm%-%dd%_%hh%-%min%-%sec%
echo timestamp values ::%TIMESTAMP% 

ECHO *** Run script with logging ***
"C:\Users\slade1\AppData\Local\Programs\Python\Python314\python.exe" url.py >> .\logs\running_url_%TIMESTAMP%.log 2>&1

 
ECHO ***  Script run completed check the logs for the ouput logs\running_url_%TIMESTAMP%.log.  ***

pause