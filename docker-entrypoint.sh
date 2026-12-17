#!/bin/sh
set -e
APP=streamlit_app.py
[ "$1" = "demo" ] && APP=tests/demo_app.py
exec streamlit run "$APP" --server.port 8501 --server.address 0.0.0.0
