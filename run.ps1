$ErrorActionPreference = "Stop"

$venv = Join-Path $PSScriptRoot ".venv"
$python = Join-Path $venv "Scripts\python.exe"

Write-Host "Starting FastAPI on http://127.0.0.1:8001 ..."
Start-Process -FilePath $python -ArgumentList "-m","uvicorn","app.main:app","--host","127.0.0.1","--port","8001" -WorkingDirectory $PSScriptRoot

Write-Host "Starting Streamlit on http://127.0.0.1:8501 ..."
& $python -m streamlit run (Join-Path $PSScriptRoot "app\ui\main.py") --server.port 8501
