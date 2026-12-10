@echo off
python -m venv news_env
call news_env\Scripts\activate
pip install -r requirements.txt
python script.py