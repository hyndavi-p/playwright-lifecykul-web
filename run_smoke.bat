@echo off

for /f %%i in ('powershell -NoProfile -Command "Get-Date -Format yyyy-MM-dd_HH-mm-ss"') do set timestamp=%%i

set MODE=smoke
set RUN_FOLDER=reports\smoke_%timestamp%

mkdir "%RUN_FOLDER%"

pytest ^
tests\test_all_combos_quiz.py ^
--html="%RUN_FOLDER%\report.html" ^
--self-contained-html

pause