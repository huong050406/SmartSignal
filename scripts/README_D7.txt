SMARTSIGNAL - NGAY 7 (Trade Lab & Backtest)
==========================================

Chep 3 file .py vao thu muc SmartSignal_Setup/scripts/: 
- trade_lab_day7.py (moi)
- audit_day7.py (moi)
- smart_radar_app.py (GHI DE ban cu co D6; ban D7 da tich hop Trade Lab)

TU ROOT DU AN:
cd "D:\Gói 1\SmartSignal_Setup_Day1\SmartSignal_Setup"
python -m scripts.trade_lab_day7
python -m scripts.audit_day7
python -m streamlit run scripts/smart_radar_app.py

D7 XU LY:
- Lay trang thai CONFIRMED dau tien tu pattern_status_history, khong lay latest_status cuoi qua khu.
- D6 score_one duoc tinh lai tai chinh ngay CONFIRMED, chi voi OHLCV va chi bao den ngay do.
- RSI/MACD divergences phai co confirmed_date <= ngay tin hieu.
- Mo lenh tai open cua phien ngay SAU CONFIRMED.
- Stop = Entry +/- 1.5 ATR14 tai ngay tin hieu; Target = 2R.
- Thoi han toi da 20 phien; neu thieu 20 phien va khong hit stop/target -> CENSORED, khong tinh win/loss.
- Neu gap qua Stop/Target: khoi tao gia thoat tai OPEN, khong gia dinh thoat duoc gia nguong.
- Neu cham ca Stop va Target trong 1 nen: Stop truoc (quy tac bao thu).
- Phi gia dinh 10 bps moi chieu, chua tinh thue, spread/slippage, khong portfolio.
- Mo phong vi the DOWN la short gia dinh, khong mac nhien hop le tren co phieu co so Viet Nam.
- 2 mau ket qua: TAT CA CONFIRMED vs LOC D6 lich su (MUA/UP, BAN/DOWN).
- Loai cac mau direction='BOTH' vi can giai ma huong breakout tai ngay CONFIRMED.
- Phan tich don vi su kien, co the trung thoi diem giao dich; KHONG la equity curve danh muc.

DATABASE MOI: trade_lab_day7
BAO CAO: data/reports/day7_trades.csv; day7_exclusions.json
Mau hinh S8 va nguon gia dieu chinh chua duoc kiem dinh; khong dung ket qua de ket luan loi nhuan.

Can hoan thanh: chay audit PASS va xem giao dien Trade Lab tren Streamlit; gui terminal de chot D7.
