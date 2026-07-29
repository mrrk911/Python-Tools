@echo off
cd /d "%~dp0"


python -m streamlit run main.py 

pause


REM @echo off → hides command output (cleaner)
REM cd /d "%~dp0" → ensures script runs from the same folder as the .bat
REM .venv\Scripts\activate → activates your virtual environment
REM streamlit run main.py → runs your app
REM pause → keeps window open in case of errors
