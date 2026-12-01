# BÁO CÁO KỸ THUẬT SƠ BỘ — SMARTSIGNAL

> **Tài liệu bàn giao ngày 8.** Các con số dưới đây là kết quả người thực hiện đã chạy trên máy phát triển và cung cấp trong cuộc trao đổi. Báo cáo D8 sẽ xác nhận lại từ SQLite khi `audit_day8.py` chạy. Không xem đây là đánh giá độc lập về chất lượng dự báo.

## 1. Mục tiêu

Xây dựng một ứng dụng phân tích kỹ thuật học thuật cho nhóm cổ phiếu Việt Nam, hỗ trợ quét mẫu hình nến và mẫu hình biểu đồ, giải thích tín hiệu MUA/BÁN/CHỜ theo quy tắc và mô phỏng giao dịch lịch sử trên dữ liệu ngày. Sản phẩm ưu tiên tính minh bạch và khả năng truy vết hơn tuyên bố dự báo chính xác.

## 2. Phạm vi, dữ liệu

- **Nguồn:** SSI; dữ liệu OHLCV theo ngày giao dịch, dữ liệu lịch sử lưu trong SQLite.
- **Mẫu thực nghiệm:** 30 mã, 28.860 bản ghi nến 1D; 28.860 bản ghi chỉ báo.
- **Ngày dữ liệu cuối của lần chạy được cung cấp:** 13/11/2026.
- **Hạn chế:** chính sách điều chỉnh dữ liệu cổ tức/chia tách chưa được xác minh; dữ liệu không được xem là realtime.

## 3. Thiết kế theo giai đoạn

| Giai đoạn | Đầu ra | Vai trò |
|---|---|---|
| D1 | `daily_bars` | Chuẩn hóa dữ liệu nguồn, kiểm tra ngày, OHLCV |
| D2 | `daily_indicators`, `pivot_events`, `divergence_events` | EMA/RSI/MACD/ATR/RVOL và nhận diện pivot, phân kỳ |
| D3 | `pattern_events`, `pattern_status_history` | Sự kiện mẫu hình S7/S8 và lịch sử trạng thái |
| D4 | `academy_evaluations` | Phân loại kết quả lịch sử, thư viện ví dụ |
| D5 | Smart Radar, Chart Analyzer | Quét, lọc và trực quan trên Streamlit |
| D6 | `signal_scores_day6` | Chấm điểm theo quy tắc và giải thích |
| D7 | `trade_lab_day7` | Mô phỏng từng giao dịch, đánh giá hiệu quả |
| D8 | `audit_day8.py`, tài liệu bàn giao | Audit liên kết dữ liệu, README, kịch bản demo |

## 4. Kết quả kỹ thuật đã nhận

### 4.1. D5 — Radar

- 159 tín hiệu tại ngày dữ liệu cuối, gồm 90 CONFIRMED, 46 CANDIDATE và 23 FORMING.
- Audit D5: `Issues: 0`, `PASS`.

### 4.2. D6 — Điểm tín hiệu

- 159 điểm cho 30 mã; MUA: 4, BÁN: 15, CHỜ: 140.
- Điểm tăng trung bình: 28,21; điểm giảm trung bình: 39,54.
- Audit D6: `Problems: 0`, `PASS`.

Điểm được tạo theo quy tắc cố định, phụ thuộc ngưỡng và hướng tín hiệu. Nhãn CHỜ chiếm đa số phản ánh chính thiết kế lọc hiện tại, không đủ để suy ra khả năng dự báo tốt hay xấu.

### 4.3. D7 — Backtest từng sự kiện

- 14.462 sự kiện lịch sử đã xác nhận được xem xét.
- 10.856 giao dịch mô phỏng hoàn tất; 2.293 giao dịch đáp ứng lọc D6 lịch sử.
- Loại trừ: 3.358 chưa rõ hướng, 117 thiếu ATR, 120 chưa đủ chân trời quan sát, 11 thiếu phiên giao dịch sau tín hiệu.

| Chỉ tiêu | Tất cả | Sau bộ lọc D6 lịch sử |
|---|---:|---:|
| Số giao dịch | 10.856 | 2.293 |
| Tỷ lệ thắng ròng | 36,74% | 38,20% |
| Lợi suất ròng bình quân/giao dịch | −0,391% | −0,253% |

**Diễn giải:** Bộ lọc D6 giúp tỷ lệ thắng tăng 1,46 điểm phần trăm và lợi suất ròng bình quân/giao dịch bớt âm 0,138 điểm phần trăm so với toàn bộ mẫu hình. **Cả hai nhóm có lợi suất bình quân âm.** Tỷ lệ thắng và bình quân giao dịch không được diễn giải là lợi suất danh mục hoặc kết luận nhân quả. Audit D7: `Issues: 0`, `PASS`.

## 5. Kiểm soát sai lệch thời gian

- Trạng thái lịch sử CONFIRMED được đối chiếu ngày, không dùng trạng thái cuối cùng của sự kiện làm tín hiệu quá khứ.
- D6 lịch sử được tính theo ngày xác nhận, không dùng nhãn lợi suất tương lai từ D4.
- Mở lệnh tại Open phiên kế tiếp; ATR tại ngày tín hiệu; nếu nến chạm cả Stop/Target, chọn Stop để giảm lạc quan giả định.
- Trường hợp chưa hoàn tất theo thiết kế được loại khỏi thống kê thắng/thua.

Các kiểm tra này làm giảm một số loại nhìn trước dữ liệu, nhưng không thay thế kiểm định độc lập từng nhận diện và chất lượng giá đã điều chỉnh.

## 6. Đánh giá giới hạn

**Độ chính xác hình học:** một số đường cổ, hỗ trợ/kháng cự, hai đỉnh/hai đáy trên Chart Analyzer chưa phản ánh trực quan các pivot được chọn. Cần đối chiếu thủ công nhãn đúng/sai trước khi dùng như nghiên cứu độ chính xác mẫu hình.

**Dữ liệu:** chưa xác minh chuỗi giá đã điều chỉnh; ngày dữ liệu cuối 13/11/2026, không được gọi là dữ liệu trực tiếp.

**Mô phỏng:** sử dụng giả định short cho chiều giảm, phí cố định, không xử lý lệnh chồng lấn, sức chứa thị trường, spread/slippage, thuế hoặc quản trị vốn danh mục.

**Đánh giá hiệu quả:** chưa có tách tập ngoài mẫu được chứng minh để ước lượng hiệu quả chiến lược đối với các ngưỡng chấm điểm và tham số giao dịch.

## 7. Kết luận sơ bộ

SmartSignal phiên bản thử nghiệm đã hình thành chuỗi xử lý dữ liệu → nhận diện mẫu hình → giao diện → chấm điểm → backtest. Bộ chỉ tiêu đánh giá cho thấy việc lọc theo D6 cải thiện đôi chút các kết quả bình quân quan sát, nhưng chưa tạo lợi suất ròng bình quân dương. Thành quả kỹ thuật nằm ở quy trình có thể truy vết và tái kiểm thử; trước khi sử dụng cho kết luận đầu tư cần hiệu chỉnh chất lượng mẫu hình, dữ liệu giá và giả định thực thi.

**Kết luận D8:** để trống đến khi chạy `python -m scripts.audit_day8 --full` và hoàn thành kiểm thử giao diện theo checklist.
