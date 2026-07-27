@echo off

for /f %%i in ('powershell -NoProfile -Command "Get-Date -Format yyyy-MM-dd_HH-mm-ss"') do set timestamp=%%i

set MODE=debug
set RUN_FOLDER=reports\debug_%timestamp%

mkdir "%RUN_FOLDER%"

pytest ^
tests\test_login_logout.py ^
--html="%RUN_FOLDER%\report.html" ^
--self-contained-html

pause