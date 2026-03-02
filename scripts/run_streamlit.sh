#!/bin/bash

# Streamlit启动脚本

echo "启动Streamlit应用..."
streamlit run ../streamlit_app.py --server.port=8501 --server.address=0.0.0.0
