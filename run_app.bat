@echo off
call .\.venv\Scripts\activate.bat
set PYTHONPATH=%CD%
streamlit run app\streamlit_app.py

