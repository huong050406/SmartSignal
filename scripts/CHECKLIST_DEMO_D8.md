# CHECKLIST KIỂM THỬ & KỊCH BẢN DEMO D8

## A. Checklist trước khi chốt

- [ ] Mở đúng thư mục `SmartSignal_Setup` trong VS Code.
- [ ] `python -m scripts.audit_day8 --full` in `KET LUAN: PASS`.
- [ ] Mở được `data/reports/day8_audit.md`; chỉ tiêu khớp SQLite.
- [ ] Mở Streamlit trên một cổng, nhìn thấy đủ bốn trang.
- [ ] Smart Radar lọc được mã, nhóm, trạng thái, RSI/MACD và MUA/BÁN/CHỜ.
- [ ] Chọn một sự kiện Radar → Chart Analyzer giữ đúng **mã + event_id**.
- [ ] Chart Analyzer hiển thị nến, EMA20/50, RSI, MACD, pivot và bảng giải thích D6.
- [ ] Pattern Academy chọn được ví dụ lịch sử và hiển thị biểu đồ ngay trong cùng ứng dụng.
- [ ] Trade Lab có bảng kết quả D7, thống kê và bộ lọc D6 lịch sử.
- [ ] Nhãn `MUA/BÁN/CHỜ` được ghi rõ là mô phỏng học thuật, không phải khuyến nghị mua bán.
- [ ] Có cảnh báo dữ liệu cũ và nêu rõ snapshot không phải nến D1.
- [ ] Báo cáo ghi đúng tỷ lệ thắng, lợi suất âm, hạn chế dữ liệu và nhận diện mẫu hình.

## B. Demo 5–7 phút

**00:00–00:45 — Giới thiệu.** Mục tiêu SmartSignal, 30 mã cổ phiếu, dữ liệu SSI theo ngày, không phải dữ liệu realtime.

**00:45–02:00 — Smart Radar.** Chọn một mã, thay nhóm mẫu hình và trạng thái; giải thích FORMING/CANDIDATE/CONFIRMED; giới thiệu chấm điểm MUA/BÁN/CHỜ.

**02:00–03:20 — Chart Analyzer.** Mở tín hiệu vừa chọn; chỉ nến, EMA20/50, RSI14, MACD, pivot và ngưỡng mẫu hình. Nói rõ thuật toán nhận diện hình học chưa được kiểm chứng hoàn chỉnh.

**03:20–04:20 — Pattern Academy.** Lọc mẫu hình lịch sử, hiển thị biểu đồ cùng kết quả sau 5/10/20 phiên; giải thích tại sao đánh giá lịch sử không được đưa vào điểm live D6.

**04:20–05:40 — Trade Lab.** Mô tả Open T+1, ATR stop 1,5, target 2R, thời hạn 20 phiên, xử lý gap và cùng nến chạm hai ngưỡng. Trình bày 10.856 giao dịch, 36,74% thắng, lợi suất ròng −0,391%; lọc D6 đạt 38,20% và −0,253% theo lần chạy đã cung cấp.

**05:40–06:30 — Kiểm thử và hạn chế.** Chạy/hiển thị `day8_audit.md`, nói về không nhìn trước dữ liệu và hạn chế dữ liệu điều chỉnh, short giả định, vị thế chồng lấn.

**06:30–07:00 — Kết luận.** Nêu những gì bản thử nghiệm làm được và vòng cải tiến sau D8: xác thực mẫu hình D3, vẽ đúng điểm neo, chạy lại D4→D7.

## C. Lệnh demo

```powershell
cd "D:\Gói 1\SmartSignal_Setup_Day1\SmartSignal_Setup"
python -m scripts.audit_day8 --full
python -m streamlit run scripts/smart_radar_app.py
```

## D. Nếu bị hỏi về kết quả âm

“Bộ lọc D6 cải thiện tương đối so với mô phỏng tất cả mẫu hình nhưng lợi suất ròng bình quân vẫn âm. Nhóm ghi nhận kết quả đúng như quan sát, không khẳng định chiến lược có khả năng sinh lời. Giai đoạn sau tập trung sửa chất lượng nhận diện, dữ liệu giá đã điều chỉnh và kiểm định ngoài mẫu.”
