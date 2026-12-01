
import os
import time
import sqlite3
import requests
from pathlib import Path
from datetime import datetime
from dotenv import load_dotenv

# 1. Cấu hình dự án
project_dir = Path(__file__).resolve().parent.parent
load_dotenv(project_dir / ".env")

api_key = os.getenv("SSI_API_KEY")
api_secret = os.getenv("SSI_API_SECRET")
base_url = os.getenv("SSI_BASE_URL", "https://api.ssi.com.vn").strip().rstrip("/")

if not api_key or not api_secret:
    raise ValueError("Thiếu API Key hoặc API Secret trong .env")

# 2. Danh sách VN30 kỳ 7/2026
symbols = [
    "VCB", "MBB", "TCB", "STB", "ACB", "VPB",
    "SSI", "VND", "VCI", "HCM",
    "DIG", "DXG", "PDR", "KDH", "NLG", "NVL",
    "HPG", "DGC", "DCM", "DPM", "PVD",
    "FPT", "MWG", "FRT", "PNJ", "VNM",
    "GEX", "GMD", "HAH", "VRE"
]
print("Số mã cổ phiếu:", len(symbols))

start_date = "2023/01/01 00:00:00"
end_date = "2026/11/15 23:59:59"
page_size = 100

# 3. Kết nối SSI
response = requests.post(
    base_url + "/api/v3/auth/token",
    json={"apiKey": api_key, "apiSecret": api_secret},
    timeout=30
)
response.raise_for_status()
token = response.json().get("accessToken")

if not token:
    raise ValueError("SSI không trả về accessToken")

print("Đã kết nối SSI thành công!")

headers = {
    "Authorization": "Bearer " + token,
    "Content-Type": "application/json"
}

# 4. Tạo cơ sở dữ liệu SQLite
db_path = project_dir / "data" / "smartsignal.db"
db_path.parent.mkdir(parents=True, exist_ok=True)

conn = sqlite3.connect(db_path)
conn.execute("""
CREATE TABLE IF NOT EXISTS ohlcv (
    symbol TEXT NOT NULL,
    trading_date TEXT NOT NULL,
    open REAL,
    high REAL,
    low REAL,
    close REAL,
    volume INTEGER,
    value INTEGER,
    PRIMARY KEY (symbol, trading_date)
)
""")
conn.commit()

# 5. Hàm lấy toàn bộ dữ liệu của một mã
def download_symbol(symbol):
    all_candles = []
    seen_dates = set()

    for page in range(1, 101):
        params = {
            "symbol": symbol,
            "from": start_date,
            "to": end_date,
            "timeFrame": "1d",
            "pageIndex": page,
            "pageSize": page_size
        }

        r = requests.get(
            base_url + "/api/v3/data/ohlc",
            headers=headers,
            params=params,
            timeout=30
        )

        if r.status_code != 200:
            raise ValueError("HTTP " + str(r.status_code) + ": " + r.text[:200])

        result = r.json()
        candles = result.get("data", [])

        if not isinstance(candles, list):
            raise ValueError("SSI trả về cấu trúc data không hợp lệ")

        if not candles:
            break

        # Kiểm tra lỗi lặp trang hoặc dữ liệu trùng
        page_dates = [c["tradingDate"] for c in candles]
        if len(page_dates) != len(set(page_dates)):
            raise ValueError("Có ngày bị trùng trong cùng một trang")
        if seen_dates.intersection(page_dates):
            raise ValueError("API trả về trang dữ liệu bị lặp")

        seen_dates.update(page_dates)
        all_candles.extend(candles)

        if len(candles) < page_size:
            break

        time.sleep(0.2)
    else:
        raise ValueError("Vượt giới hạn 100 trang, cần kiểm tra phân trang")

    return all_candles

# 6. Chuyển dữ liệu SSI thành dữ liệu số
def clean_candles(symbol, candles):
    rows = []

    for c in candles:
        try:
            day = datetime.strptime(c["tradingDate"], "%Y/%m/%d").strftime("%Y-%m-%d")
            o = float(c["open"])
            h = float(c["high"])
            l = float(c["low"])
            cl = float(c["close"])
            vol = int(float(c["volume"]))
            val = int(float(c.get("value") or 0))

            # Kiểm tra dữ liệu OHLCV
            if min(o, h, l, cl) <= 0 or vol < 0:
                continue
            if h < max(o, cl, l) or l > min(o, cl):
                continue

            rows.append((symbol, day, o, h, l, cl, vol, val))

        except (KeyError, ValueError, TypeError):
            continue

    return rows

# 7. Tải và lưu 30 mã cổ phiếu
for i, symbol in enumerate(symbols, start=1):
    try:
        print(f"[{i}/30] Đang tải {symbol}...")

        candles = download_symbol(symbol)
        rows = clean_candles(symbol, candles)

        if not rows:
            print(f"  {symbol}: không có dữ liệu hợp lệ")
            continue

        conn.executemany("""
        INSERT OR REPLACE INTO ohlcv
        (symbol, trading_date, open, high, low, close, volume, value)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, rows)
        conn.commit()

        print(f"  {symbol}: lưu {len(rows)} phiên thành công")
        time.sleep(0.3)

    except (requests.exceptions.RequestException, ValueError, KeyError) as e:
        print(f"  {symbol}: lỗi - {e}")

# 8. Tổng kết kết quả
print("\nTỔNG KẾT DỮ LIỆU")
summary = conn.execute("""
SELECT symbol, COUNT(*), MIN(trading_date), MAX(trading_date)
FROM ohlcv
GROUP BY symbol
ORDER BY symbol
""").fetchall()

for symbol, n, first, last in summary:
    print(f"{symbol}: {n} phiên | {first} -> {last}")

print("\nTổng số mã có dữ liệu:", len(summary))
print("Tổng số bản ghi:", sum(row[1] for row in summary))
print("File SQLite:", db_path)

conn.close()
