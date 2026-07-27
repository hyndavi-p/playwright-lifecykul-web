@echo off

for /f %%i in ('powershell -NoProfile -Command "Get-Date -Format yyyy-MM-dd_HH-mm-ss"') do set timestamp=%%i

set MODE=regression
set RUN_FOLDER=reports\regression_%timestamp%

mkdir "%RUN_FOLDER%"

pytest ^
tests\test_login_logout.py ^
--html="%RUN_FOLDER%\report.html" ^
--self-contained-html

pause