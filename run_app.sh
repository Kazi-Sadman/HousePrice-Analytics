#!/usr/bin/env bash
python3 -m pip install -r requirements.txt
python3 train_model.py
streamlit run app.py
