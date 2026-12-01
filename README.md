# SmartSignal — Khởi tạo dự án

## Windows (PowerShell)

```powershell
py -3 --version
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
streamlit run app.py
```

Nếu bị chặn kích hoạt môi trường ảo, có thể dùng trực tiếp `.\.venv\Scripts\python.exe -m pip install -r requirements.txt` và `.\.venv\Scripts\python.exe -m streamlit run app.py`.

Không đưa `.env`, API Key hoặc API Secret lên GitHub hay chia sẻ trong chat.
