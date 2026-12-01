
import os
import requests
from pathlib import Path
from dotenv import load_dotenv

# Xác định thư mục gốc SmartSignal_Setup
project_dir = Path(__file__).resolve().parent.parent

# Đọc file .env tại thư mục gốc
env_path = project_dir / ".env"
load_dotenv(dotenv_path=env_path)

# Lấy thông tin API
api_key = os.getenv("SSI_API_KEY")
api_secret = os.getenv("SSI_API_SECRET")
base_url = os.getenv("SSI_BASE_URL", "https://api.ssi.com.vn").strip()

# Kiểm tra file .env và các biến
print("Đã tìm thấy file .env:", env_path.is_file())
print("Đã đọc SSI_API_KEY:", bool(api_key))
print("Đã đọc SSI_API_SECRET:", bool(api_secret))

if not api_key or not api_secret:
    raise ValueError("Thiếu SSI_API_KEY hoặc SSI_API_SECRET trong file .env")
# Gửi yêu cầu lấy Access Token từ SSI
url = base_url + "/api/v3/auth/token"
body = {"apiKey": api_key, "apiSecret": api_secret}

try:
    response = requests.post(url, json=body, timeout=20)
    print("HTTP status:", response.status_code)
    response.raise_for_status()

    data = response.json()
    access_token = data.get("accessToken")

    if access_token:
        print("Kết nối SSI API thành công!")
    else:
        print("Chưa tìm thấy accessToken trong phản hồi SSI.")

except requests.exceptions.RequestException as e:
    print("Lỗi kết nối:", type(e).__name__)

# Lấy dữ liệu giá lịch sử của FPT
url_ohlc = base_url + "/api/v3/data/ohlc"
headers = {"Authorization": "Bearer " + access_token, "Content-Type": "application/json"}
# Lấy dữ liệu FPT với ngày giờ đầy đủ
params = {"symbol": "FPT", "from": "2026/10/01 00:00:00", "to": "2026/10/31 23:59:59", "timeFrame": "1d", "pageIndex": 1, "pageSize": 10}
try:
    response_ohlc = requests.get(url_ohlc, headers=headers, params=params, timeout=30)
    print("OHLC HTTP status:", response_ohlc.status_code)

    # Kiểm tra lỗi từ SSI trước khi xử lý dữ liệu
    if response_ohlc.status_code != 200:
        print("Thông báo từ SSI:", response_ohlc.text[:1000])
    else:
        data_ohlc = response_ohlc.json()
        print("Lấy dữ liệu OHLCV thành công!")
        print("Cấu trúc dữ liệu:", str(data_ohlc)[:1000])

        # Kiểm tra danh sách nến trước khi đọc
        candles = data_ohlc.get("data", [])
        if isinstance(candles, list):
            print("Số nến nhận được:", len(candles))
            for candle in candles[:5]:
                print(candle)
        else:
            print("Cần kiểm tra lại cấu trúc trường data.")

except requests.exceptions.RequestException as e:
    print("Lỗi kết nối:", str(e))
except ValueError:
    print("SSI trả về dữ liệu không đúng định dạng JSON")
