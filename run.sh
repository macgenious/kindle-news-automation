#!/usr/bin/env bash
set -e
python -m venv news_env
source news_env/bin/activate
pip install -r requirements.txt
python script.py