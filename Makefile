.PHONY: install api ui run

VENV := .venv
PYTHON := $(VENV)/bin/python
ifeq ($(OS),Windows_NT)
PYTHON := $(VENV)\Scripts\python.exe
endif

install:
	$(shell mkdir -p $(VENV) 2>nul || true)
	$(PYTHON) -m venv $(VENV) 2>nul || python -m venv $(VENV)
	$(PYTHON) -m pip install -r requirements.txt

api:
	$(PYTHON) -m uvicorn app.main:app --host 127.0.0.1 --port 8001

ui:
	$(PYTHON) -m streamlit run app/ui/main.py --server.port 8501

run:
	$(PYTHON) -m uvicorn app.main:app --host 127.0.0.1 --port 8001 &
	$(PYTHON) -m streamlit run app/ui/main.py --server.port 8501
