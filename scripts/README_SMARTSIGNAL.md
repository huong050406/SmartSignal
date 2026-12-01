# SMARTSIGNAL — HƯỚNG DẪN CHẠY VÀ BÀN GIAO (D8)

**Phiên bản:** bản thử nghiệm học thuật, cập nhật đến 19/11/2026.  
**Dữ liệu nguồn:** SSI, bộ nến 1D theo mã; không mặc định là giá thời gian thực hoặc giá đã điều chỉnh.  
**Trạng thái:** D1–D7 đã có kết quả kiểm thử trên máy phát triển; D8 chỉ được chốt khi chạy audit tổng thể và kiểm thử giao diện trên máy sử dụng.

## 1. Cấu trúc dự án

```text
SmartSignal_Setup/
├── data/
│   ├── smartsignal.db                  # Dữ liệu thực tế, KHÔNG kèm trong bộ D8
│   └── reports/
│       ├── day6_signal_scores.csv
│       ├── day7_trades.csv
│       ├── day8_audit.json             # Tạo khi kiểm thử D8
│       └── day8_audit.md               # Tạo khi kiểm thử D8
└── scripts/
    ├── radar_day5.py
    ├── scores_day6.py
    ├── trade_lab_day7.py
    ├── smart_radar_app.py
    ├── audit_day5.py
    ├── audit_day6.py
    ├── audit_day7.py
    └── audit_day8.py                  # Tệp mới trong bộ bàn giao
```

**Không ghi đè database và không chạy lại các pipeline D1–D4 chỉ để kiểm thử D8.** Nếu tính lại D3, phải tính lại các sản phẩm phụ thuộc D4 → D6 → D7 rồi audit lại.

## 2. Yêu cầu môi trường

- Windows 10/11 và VS Code.
- Python tương thích với dự án hiện có; sử dụng `.venv` đã tạo.
- Thư viện hiện dùng: `pandas`, `numpy`, `plotly`, `streamlit` và các thư viện phụ thuộc từ D1–D7.
- SQLite dùng thư viện chuẩn Python.

Từ Terminal trong VS Code:

```powershell
cd "D:\Gói 1\SmartSignal_Setup_Day1\SmartSignal_Setup"
.\.venv\Scripts\Activate.ps1
python -m scripts.audit_day8 --full
python -m streamlit run scripts/smart_radar_app.py
```

Nếu `.venv` nằm tại thư mục cha thay vì root, sử dụng `..\.venv\Scripts\Activate.ps1`. Nếu `python` đã trỏ đúng venv, không bắt buộc kích hoạt lại. Không gõ `cpython`.

## 3. Bốn chức năng trong MỘT ứng dụng

1. **Smart Radar:** quét mẫu hình đang hình thành/chờ xác nhận/vừa xác nhận; lọc mã, mẫu hình, phân kỳ và điểm D6.
2. **Chart Analyzer:** biểu đồ nến 1D, EMA, RSI, MACD, pivot, đường kỹ thuật và giải thích điểm số.
3. **Pattern Academy:** ví dụ lịch sử với kết quả D4, biểu đồ và phân nhóm thời hạn.
4. **Trade Lab:** mô phỏng giao dịch từng sự kiện xác nhận, thống kê tỷ lệ thắng, lợi suất ròng và hiệu quả lọc D6.

**Không chạy riêng `pattern_academy_app.py` hoặc một cổng Streamlit khác.**

## 4. Kiểm thử bàn giao

Chạy nhanh (kiểm tra tính nhất quán các bảng và file):

```powershell
python -m scripts.audit_day8
```

Chạy đầy đủ (thêm audit chuyên sâu D5–D7):

```powershell
python -m scripts.audit_day8 --full
```

D8 luôn tạo hai báo cáo trong `data/reports/`: `day8_audit.json`, `day8_audit.md`. Chỉ chốt D8 khi Terminal in `KET LUAN: PASS`, **đồng thời** làm xong checklist thủ công trong `CHECKLIST_DEMO_D8.md`. PASS kiểm tra kỹ thuật không có nghĩa bộ phát hiện mẫu hình đã được xác thực bằng chuyên gia hoặc giao dịch sinh lời.

## 5. Định nghĩa và giả định tính toán

- **D6:** điểm tăng/giảm từ mẫu hình, EMA20/50, RSI14, MACD, RVOL20, phân kỳ đã được xác nhận; nhãn MUA/BÁN/CHỜ là khuyến nghị mô phỏng theo quy tắc cố định.
- **D7:** chỉ lấy `CONFIRMED` trong lịch sử trạng thái; giao dịch giả định mở tại **Open phiên tiếp theo**; Stop = 1,5 ATR14 tại ngày tín hiệu; Target = 2R; tối đa 20 phiên; phí giả định 10 bps mỗi chiều.
- Nếu giá mở cửa gap qua ngưỡng: thoát tại Open; cùng nến chạm Stop/Target: ưu tiên Stop; nếu chưa đủ phiên quan sát: CENSORED không tính giao dịch hoàn tất.
- Lệnh DOWN được mô phỏng như bán khống lý thuyết, không khẳng định có thể thực hiện trên thị trường cổ phiếu cơ sở Việt Nam.
- Backtest tính độc lập từng sự kiện, có thể có giao dịch chồng thời gian; **không phải** equity curve hay lợi suất một danh mục đầu tư thực thi được.

## 6. Hạn chế bắt buộc trình bày

- Mẫu hình S8 và cách vẽ đường hỗ trợ/kháng cự, neckline, anchor pivot cần kiểm chứng thủ công; hiện trạng audit chưa chứng minh chất lượng nhận diện hình học.
- Cần xác minh dữ liệu SSI có điều chỉnh cổ tức/chia tách hay chưa; các biến động giá do hành động doanh nghiệp có thể tác động mẫu hình và backtest.
- Quy tắc chấm điểm D6 là lựa chọn nghiên cứu, chưa có hiệu chỉnh/kiểm định ngoài mẫu.
- Kết quả D7 trung bình âm trong lần chạy đã được người thực hiện báo cáo; không trình bày hệ thống như công cụ giao dịch lợi nhuận cao.
- Mô phỏng chưa xử lý tiền mặt, thanh khoản/khớp lệnh, hạn chế khối lượng, spread, slippage, thuế và tương quan vị thế.

## 7. Quy trình sửa sau D8

1. Tạo bản sao SQLite trước khi thay đổi mô hình hoặc giá.
2. Chọn danh sách ví dụ đúng/sai cho từng mẫu S7/S8, đối chiếu slide và điểm pivot.
3. Sửa thuật toán D3 + giải thích đường hình học theo điểm neo đúng.
4. Rà soát ngày khả dụng để tránh look-ahead.
5. Tính lại D4, D5, D6, D7 theo thứ tự; chạy audit đầy đủ và so sánh kết quả trước/sau.
6. Chốt báo cáo sau khi xác nhận UI và kết quả mới.

## 8. Gỡ lỗi phổ biến

- `No module named scripts`: mở Terminal trong đúng root `SmartSignal_Setup`.
- `File does not exist scripts/...`: kiểm tra đang ở đúng root dự án.
- Streamlit không nhận file mới: Explorer → Refresh, dừng Streamlit bằng `Ctrl+C`, mở lại.
- `StreamlitWidgetAlreadyInstantiatedError`: chỉ đổi trang bằng callback `on_click`, không sửa key của radio sau khi radio đã được tạo trong cùng lượt chạy.
- `Database ... not found`: kiểm tra `data/smartsignal.db` nằm dưới root.
- D8 FAIL: mở `data/reports/day8_audit.md`, xử lý từng kiểm tra FAIL trước khi kết luận.
