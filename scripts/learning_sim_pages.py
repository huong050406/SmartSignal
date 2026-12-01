"""Beginner-focused educational pages; ONLY use bars already collected from SSI."""
from __future__ import annotations
import math, sqlite3
from pathlib import Path
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
try:
    from scripts import simulator_engine as sim
except ImportError:
    import simulator_engine as sim


def _list_symbols(db):
    with sqlite3.connect(f'file:{Path(db).resolve().as_posix()}?mode=ro',uri=True) as con:
        return [r[0] for r in con.execute('''SELECT symbol FROM daily_bars GROUP BY symbol
            HAVING COUNT(*)>=80 ORDER BY symbol''')]


def _bars(db,symbol):
    rows=sim.load_bars(db,symbol)
    return pd.DataFrame(rows)


def _candles(df,height=510,levels=None):
    fig=go.Figure()
    fig.add_trace(go.Candlestick(x=df.trading_date,open=df.open,high=df.high,low=df.low,close=df.close,
                                increasing_line_color='#158f72',decreasing_line_color='#db6071',name='Giá SSI'))
    fig.update_layout(height=height,template='plotly_white',xaxis_rangeslider_visible=False,margin=dict(l=10,r=10,t=25,b=10),
                      legend=dict(orientation='h',y=1.02),dragmode='pan',xaxis_title='Ngày giao dịch',yaxis_title='Giá (đơn vị theo dữ liệu SSI)')
    if levels:
        for name,price,color,dash in levels:
            fig.add_hline(y=price,line_dash=dash,line_color=color,line_width=1.6,
                          annotation_text=f'{name} {price:,.0f}',annotation_position='top left')
    st.plotly_chart(fig,use_container_width=True,config={'displaylogo':False})


def _indicators(close,vol):
    ma20=close.rolling(20,min_periods=20).mean()
    ma50=close.rolling(50,min_periods=50).mean()
    delta=close.diff(); up=delta.clip(lower=0).ewm(alpha=1/14,adjust=False).mean();dn=(-delta.clip(upper=0)).ewm(alpha=1/14,adjust=False).mean()
    rsi=100-100/(1+(up/dn.replace(0,float('nan'))))
    macd=close.ewm(span=12,adjust=False).mean()-close.ewm(span=26,adjust=False).mean()
    signal=macd.ewm(span=9,adjust=False).mean()
    v20=vol.rolling(20,min_periods=20).mean()
    return ma20,ma50,rsi,macd,signal,v20


def render_scenarios(db,events=None):
    st.markdown('### 🔭 Kịch bản giá — không phải dự đoán chắc chắn')
    st.write('Chọn cổ phiếu và quan sát điều kiện **giá vượt vùng cản / thủng vùng hỗ trợ**. Mỗi kịch bản đều có mức giá vô hiệu, không vẽ trước đường đi tương lai.')
    syms=_list_symbols(db)
    if not syms:st.warning('Chưa có đủ nến SSI để phân tích.');return
    c1,c2=st.columns([1,1])
    sym=c1.selectbox('Cổ phiếu',syms,key='sc_sym')
    window=c2.select_slider('Khoảng tính ngưỡng (phiên)',options=[20,30,40,60],value=20,key='sc_lookback')
    df=_bars(db,sym)
    close=df.close.astype(float);vol=df.volume.astype(float)
    ma20,ma50,rsi,macd,signal,v20=_indicators(close,vol)
    # Breakout zones come only from COMPLETED previous bars, not from the event candle.
    prior=df.iloc[-window-1:-1]
    if len(prior)<window:st.info('Chưa đủ phiên để ước tính vùng giá');return
    top=float(prior.high.max());bottom=float(prior.low.min());last=float(close.iloc[-1])
    buffer=0.003
    confirm_up=top*(1+buffer);confirm_down=bottom*(1-buffer)
    range_size=top-bottom
    target_up=confirm_up+range_size
    target_down=max(0,confirm_down-range_size)
    volume_ok=bool(pd.notna(v20.iloc[-1]) and vol.iloc[-1]>=1.2*v20.iloc[-1])
    above_ma=bool(pd.notna(ma20.iloc[-1]) and last>ma20.iloc[-1]);below_ma=bool(pd.notna(ma20.iloc[-1]) and last<ma20.iloc[-1])
    macd_up=bool(macd.iloc[-1]>signal.iloc[-1]);macd_down=not macd_up
    st.caption(f'Dữ liệu SSI đến phiên **{df.trading_date.iloc[-1]}**. Các ngưỡng chỉ là ví dụ nghiên cứu dựa trên biên cao/thấp {window} phiên trước, **không phải neckline hay mục tiêu do mẫu hình D3 xác nhận**.')
    _candles(df.tail(115),levels=[('Cản',top,'#a26be8','dash'),('Hỗ trợ',bottom,'#1eaa9c','dash')])
    a,b=st.columns(2)
    with a:
        st.success('**Kịch bản vượt kháng cự**')
        st.metric('Giá xác nhận tham khảo',f'{confirm_up:,.0f}')
        st.write(f'Nếu đóng cửa **trên {confirm_up:,.0f}**, kiểm tra thêm khối lượng ≥ 1,2 lần trung bình 20 phiên và xu hướng giá.')
        st.write(f'Mục tiêu đo biên độ tham khảo: **{target_up:,.0f}** · mức vô hiệu cần theo dõi: **{top:,.0f}**.')
        st.caption(f'Các yếu tố hiện tại: giá trên MA20 {"✓" if above_ma else "✕"}; MACD ủng hộ tăng {"✓" if macd_up else "✕"}; khối lượng mạnh {"✓" if volume_ok else "✕"}.')
    with b:
        st.error('**Kịch bản thủng hỗ trợ**')
        st.metric('Giá xác nhận tham khảo',f'{confirm_down:,.0f}')
        st.write(f'Nếu đóng cửa **dưới {confirm_down:,.0f}**, xem biến động giá, thanh khoản và khả năng phá vỡ giả.')
        st.write(f'Mục tiêu đo biên độ tham khảo: **{target_down:,.0f}** · mức vô hiệu cần theo dõi: **{bottom:,.0f}**.')
        st.caption(f'Các yếu tố hiện tại: giá dưới MA20 {"✓" if below_ma else "✕"}; MACD ủng hộ giảm {"✓" if macd_down else "✕"}.')
    st.info('**Cách đọc cho người mới:** Xác nhận = điều kiện cần quan sát; mục tiêu đo biên độ = vùng tham khảo; vô hiệu = vùng khiến giả thuyết ban đầu không còn đúng. Dấu ✓ chỉ là kiểm tra chỉ báo, không phải xác suất thắng.')
    if events is not None and hasattr(events,'empty') and not events.empty and 'symbol' in events.columns:
        selected=events[events.symbol==sym].sort_values('available_date' if 'available_date' in events else 'start_date',ascending=False).head(5)
        if not selected.empty:
            st.markdown('**Mẫu hình SmartSignal từng ghi nhận trên mã này**')
            cols=[c for c in ('pattern','start_date','available_date','latest_status') if c in selected]
            st.dataframe(selected[cols],hide_index=True,use_container_width=True)
            st.caption('Các ngưỡng trên chưa thay thế đường nối pivot/neckline của từng mẫu hình ở Chart Analyzer.')
            with st.expander('📐 Xem ngưỡng đo trực tiếp từ một mẫu hình D3',expanded=False):
                choices=selected.to_dict('records')
                choice=st.selectbox('Chọn mẫu hình đã ghi nhận',list(range(len(choices))),
                    format_func=lambda i:f"{choices[i].get('pattern')} · {choices[i].get('available_date','')}",key='sc_pattern_event')
                e=choices[choice]
                known_date=str(e.get('available_date') or '')
                hi=e.get('upper_level');lo=e.get('lower_level')
                try:hi=float(hi);lo=float(lo)
                except (TypeError,ValueError):hi=lo=None
                if hi is not None and lo is not None and math.isfinite(hi) and math.isfinite(lo) and hi>lo>0:
                    measured=hi-lo
                    st.write(f'**Biên trên D3:** {hi:,.0f} · **Biên dưới D3:** {lo:,.0f} · **Độ cao tham khảo:** {measured:,.0f}.')
                    st.write(f'Phá biên trên +0,3%: **{hi*1.003:,.0f}** → mục tiêu đo chiều cao tham khảo: **{hi*1.003+measured:,.0f}**.')
                    st.write(f'Phá biên dưới −0,3%: **{lo*.997:,.0f}** → mục tiêu đo chiều cao tham khảo: **{max(0,lo*.997-measured):,.0f}**.')
                    st.warning(f'Ngưỡng gốc của sự kiện ngày {known_date}; chỉ có giá trị **tham khảo hình học**, không tự tái tính khi đường biên dốc theo thời gian, không phải dự báo xác suất. Xem đường biên chính xác ở Chart Analyzer.')
                else:st.info('D3 chưa lưu hai biên giá hợp lệ cho mẫu hình này; không tự dựng ngưỡng.')


def render_paper(db):
    st.markdown('### 🎮 Phòng giao dịch ảo — học từng phiên')
    st.write('Bắt đầu với **100 triệu đồng tiền ảo**, chọn mã cổ phiếu, đặt lệnh sau khi xem phiên hiện tại. Bấm **Sang phiên tiếp theo** để biết giá và kết quả khớp. Không kết nối tài khoản giao dịch thật.')
    symbols=_list_symbols(db)
    if not symbols:st.warning('Chưa có đủ dữ liệu nến SSI để bắt đầu.');return
    sim.init(db)
    s_id=st.session_state.get('ss_paper_run')
    if s_id:
        try:s=sim.state(db,s_id)
        except (ValueError,sqlite3.Error):s_id=None;st.session_state.pop('ss_paper_run',None)
    if not s_id:
        a,b=st.columns(2)
        symbol=a.selectbox('Cổ phiếu để luyện tập',symbols,key='paper_new_sym')
        bars=sim.load_bars(db,symbol)
        max_start=len(bars)-2
        default=min(max_start,max(40,len(bars)-80))
        st.caption(f'Giá đóng cửa gốc trong SQLite: {bars[default]["close"]:,.2f}. Hãy kiểm tra đơn vị trước khi mô phỏng tiền ảo.')
        idx=b.select_slider('Ngày bắt đầu',options=list(range(25,max_start+1)),value=default,
                            format_func=lambda i:bars[i]['trading_date'],key='paper_start_index')
        unit=st.radio('Đơn vị giá trong SQLite (bắt buộc xác nhận)', ['Đồng/cổ phiếu', 'Nghìn đồng/cổ phiếu'], horizontal=True, key='paper_price_unit', help='Ví dụ giá 25.4 trong SQLite có nghĩa 25,4 nghìn đồng nếu chọn Nghìn đồng. Không đoán đơn vị để tránh sai vốn/lợi nhuận.')
        st.caption('Mỗi phiên luyện tập chỉ giao dịch một mã, không cho bán khống hoặc mua quá tiền ảo.')
        if st.button('Bắt đầu luyện tập',type='primary'):
            st.session_state['ss_paper_run']=sim.start(db,symbol,int(idx),1000 if unit.startswith('Nghìn') else 1);st.rerun()
        return
    s=sim.state(db,s_id)
    bars=sim.load_bars(db,s['symbol']);idx=int(s['cursor']);bar=bars[idx];mult=float(s['price_multiplier'])
    b1,b2,b3,b4=st.columns(4)
    b1.metric('Tiền mặt',f'{s["cash"]:,.0f} đ')
    b2.metric('Đang giữ',f'{s["shares"]:,} cp')
    b3.metric('Giá đóng cửa',f'{bar["close"]*mult:,.0f} đ')
    equity=float(s['cash'])+int(s['shares'])*bar['close']*mult
    b4.metric('Tổng tài sản ảo',f'{equity:,.0f} đ',delta=f'{100*(equity/sim.INITIAL_CASH-1):+.2f}%')
    st.caption(f'**{s["symbol"]} · phiên {bar["trading_date"]}** · giá đã quy đổi sang VND theo đơn vị m xác nhận. Mới xem đến ngày này, chưa biết giá các phiên sau. Lệnh chờ khớp ở MỞ CỬA phiên kế tiếp.')
    view=pd.DataFrame(bars[max(0,idx-75):idx+1])
    _candles(view,levels=[(n,float(s[n])/mult,'#b149ad' if n=='stop' else '#1b9f75','dash') for n in ('stop','target') if s[n] is not None])
    if s['pending_action']:
        st.warning(f'Đang có lệnh chờ: {"MUA" if s["pending_action"]=="BUY" else "BÁN"} {s["pending_qty"]:,} cp. Chưa được tính là đã khớp.')
        if st.button('Hủy lệnh chờ',key='paper_cancel'):
            sim.cancel_order(db,s_id);st.rerun()
    else:
        with st.form('paper_order'):
            st.markdown('**Tạo lệnh cho phiên giao dịch tiếp theo**')
            act=st.radio('Loại lệnh',['MUA','BÁN'],horizontal=True)
            col1,col2,col3=st.columns(3)
            qty=int(col1.number_input('Số lượng (lô 100)',min_value=100,step=100,value=100))
            stop=float(col2.number_input('Dừng lỗ dự kiến (0 = không đặt)',min_value=0.,value=0.,step=100.,format='%.0f',disabled=act=='BÁN'))
            target=float(col3.number_input('Chốt lời dự kiến (0 = không đặt)',min_value=0.,value=0.,step=100.,format='%.0f',disabled=act=='BÁN'))
            st.caption('Mua cộng 0,15% phí + 0,1% trượt giá; bán trừ 0,15% phí, 0,1% thuế bán và 0,1% trượt giá (giả định bài tập).')
            submitted=st.form_submit_button('Đặt lệnh ảo',type='primary')
        if submitted:
            try:
                if act=='MUA' and ((stop==0)!=(target==0)):
                    raise ValueError('Nhập cả Stop và Target hoặc để cả hai bằng 0')
                if act=='MUA' and stop>0 and not(stop<bar['close']*mult<target):
                    raise ValueError('Với lệnh mua, cần Stop < giá hiện tại < Target')
                sim.queue_order(db,s_id,'BUY' if act=='MUA' else 'SELL',qty,
                                stop if stop else None,target if target else None)
                st.success('Đã ghi nhận lệnh ảo, chưa khớp. Nhấn Sang phiên tiếp theo.')
                st.rerun()
            except (ValueError,sqlite3.Error) as ex:st.error(str(ex))
    c1,c2=st.columns([2,1])
    if c1.button('▶ Sang phiên tiếp theo',type='primary',use_container_width=True,disabled=idx>=len(bars)-1):
        try:
            notes=sim.advance(db,s_id)
            st.session_state['paper_last_notes']=notes
            st.rerun()
        except (ValueError,sqlite3.Error) as ex:st.error(str(ex))
    if c2.button('Kết thúc bài và tạo phiên mới',use_container_width=True):
        st.session_state.pop('ss_paper_run',None);st.session_state.pop('paper_last_notes',None);st.rerun()
    for note in st.session_state.get('paper_last_notes',[]):st.info(note)
    fills=sim.history(db,s_id)
    st.markdown('**Nhật ký khớp lệnh ảo**')
    if fills:
        t=pd.DataFrame(fills)
        st.dataframe(t[['trading_date','action','qty','fill_price','fee','tax','realized_pnl','reason']].rename(columns={
            'trading_date':'Ngày','action':'Lệnh','qty':'SL','fill_price':'Giá khớp mô phỏng','fee':'Phí','tax':'Thuế','realized_pnl':'Lãi/lỗ thực hiện','reason':'Lý do'}),hide_index=True,use_container_width=True)
    else:st.caption('Chưa có lệnh khớp.')
    with st.expander('Quy tắc và giới hạn của bài tập'):
        st.markdown('''- Dùng dữ liệu nến ngày SSI đã lưu; không biết thứ tự giao dịch trong ngày, do đó nếu cùng chạm stop và target sẽ ưu tiên stop.
- Lệnh được khớp mô phỏng tại giá mở cửa phiên sau, có trượt giá; giá thực tế có thể khác.
- Chỉ cho bán sau ít nhất hai phiên giao dịch kể từ phiên mua (mô phỏng giản lược T+2, chưa mô phỏng giờ thanh toán thực tế).
- Không có sổ lệnh, độ sâu thị trường, giới hạn biên độ, giao dịch lô lẻ và quy tắc khớp HOSE/HNX/UPCoM đầy đủ.
- Không đặt lệnh SSI, không phản ánh giao dịch thật và không dùng dữ liệu BCTC/nguồn ngoài SSI.''')


LESSONS=[
 ('Đọc nến','Một cây nến thể hiện giá mở, cao nhất, thấp nhất và đóng cửa của một phiên. Nến đơn lẻ không đủ xác định xu hướng.',
  'Nến Doji tự nó có chắc chắn báo đảo chiều không?',['Có','Không'],'Không','Doji chủ yếu phản ánh sự lưỡng lự; cần xu hướng trước đó và xác nhận.'),
 ('Xu hướng','Trong xu hướng tăng, giá thường hình thành các đỉnh và đáy cao dần. Xu hướng phải được kiểm tra trên nhiều phiên.',
  'Một phiên giá tăng có đủ kết luận xu hướng tăng không?',['Có','Không'],'Không','Cần chuỗi đỉnh-đáy và bối cảnh, không chỉ một phiên.'),
 ('Hỗ trợ và kháng cự','Hỗ trợ là vùng từng có lực mua đáng chú ý; kháng cự là vùng từng có lực bán đáng chú ý. Đây là vùng giá, không phải đường giá tuyệt đối.',
  'Giá vừa vượt kháng cự có chắc tiếp tục tăng không?',['Có','Không'],'Không','Có thể phá vỡ giả; nên xem đóng cửa, khối lượng và diễn biến sau đó.'),
 ('Mẫu hình giá','Hai đáy, Hai đỉnh, Tam giác... cần nhiều điểm neo và điều kiện xác nhận. Hình vẽ giống nhau chưa chắc cho tín hiệu như nhau.',
  'Hai đáy chưa vượt neckline thì đã xác nhận đảo chiều chưa?',['Rồi','Chưa'],'Chưa','Thông thường cần phá neckline theo bộ quy tắc đã chọn.'),
 ('Chỉ báo kỹ thuật','EMA, RSI và MACD đo các khía cạnh khác nhau của xu hướng/động lượng; nhiều chỉ báo có thể cùng dùng dữ liệu giá nên không hoàn toàn độc lập.',
  'RSI dưới 30 có chắc giá sẽ tăng ngay không?',['Có','Không'],'Không','Trong xu hướng giảm mạnh, RSI có thể ở vùng thấp lâu.'),
 ('Quản trị vốn','Mọi lệnh đều có rủi ro. Sử dụng stop, tỷ lệ lời/lỗ dự kiến và tỷ trọng vốn giúp tránh đặt cược toàn bộ vào một mẫu hình.',
  'Dừng lỗ đặt 5% có đảm bảo lỗ tối đa đúng 5% không?',['Có','Không'],'Không','Khoảng trống giá và trượt giá có thể khiến lỗ lớn hơn.'),
 ('Backtest','Backtest dùng quá khứ để kiểm tra quy tắc. Cần tính chi phí, tránh dùng dữ liệu tương lai, kiểm tra ngoài mẫu và rủi ro chọn lọc quá mức.',
  'Backtest có lãi có đảm bảo tương lai có lãi không?',['Có','Không'],'Không','Kết quả lịch sử không đảm bảo hiệu quả tương lai.')
]

def render_lessons():
    st.markdown('### 📚 Lộ trình nhập môn chứng khoán')
    st.write('Học từng khái niệm ngắn, kiểm tra hiểu bài, rồi chuyển sang Thư viện 32 mẫu hình và giao dịch ảo.')
    choices=[x[0] for x in LESSONS]
    lesson=st.selectbox('Chọn bài học',choices,key='learn_topic')
    i=choices.index(lesson);title,body,question,options,answer,explain=LESSONS[i]
    st.progress((i+1)/len(LESSONS),text=f'Bài {i+1}/{len(LESSONS)}')
    st.info(body)
    with st.form(f'quiz_{i}'):
        st.markdown('**Câu hỏi kiểm tra**')
        st.write(question)
        choice=st.radio('Đáp án',options,index=None,key=f'quiz_choice_{i}')
        submitted=st.form_submit_button('Kiểm tra đáp án')
    if submitted:
        if choice is None:st.warning('Hãy chọn một đáp án.')
        elif choice==answer:st.success('Đúng rồi! '+explain)
        else:st.error('Chưa đúng. '+explain)
    st.caption('Sau bài học, mở Thư viện 32 mẫu hình để xem từng cấu trúc, ví dụ và điều kiện xác nhận; mở Giao dịch ảo để luyện tập với giá SSI.')



def render_explainer(db,events=None):
    st.markdown('### 💬 Trợ lý giải thích bằng dữ liệu')
    st.write('Trợ lý quy tắc giúp đọc thị trường **không cần AI ngoài hay nguồn tin thứ ba**. Chỉ giải thích điều giá/khối lượng SSI và các chỉ báo tính ra thực sự hỗ trợ; không suy đoán nguyên nhân kinh tế.')
    syms=_list_symbols(db)
    if not syms:st.warning('Chưa có đủ dữ liệu SSI.');return
    sym=st.selectbox('Cổ phiếu muốn hiểu',syms,key='explainer_sym')
    df=_bars(db,sym);c=df.close.astype(float);v=df.volume.astype(float)
    ma20,ma50,rsi,macd,sig,v20=_indicators(c,v)
    vnow=float(v.iloc[-1]);last=float(c.iloc[-1]);prev=float(c.iloc[-2])
    delta=100*(last/prev-1) if prev else 0.
    a,b,c_col=st.columns(3)
    a.metric('Đóng cửa SSI',f'{last:,.0f}',delta=f'{delta:+.2f}%')
    b.metric('MA20',f'{ma20.iloc[-1]:,.0f}' if pd.notna(ma20.iloc[-1]) else 'Chưa đủ dữ liệu')
    c_col.metric('RSI (14)',f'{rsi.iloc[-1]:.1f}' if pd.notna(rsi.iloc[-1]) else 'Chưa đủ dữ liệu')
    st.caption(f'Ngày cuối: {df.trading_date.iloc[-1]}. Không có tin tức, không có BCTC, không có dữ liệu ngoài SSI.')
    with st.container(border=True):
        st.markdown('**Điều quan sát được**')
        if pd.notna(ma20.iloc[-1]):
            st.write('• Giá đang **trên** đường trung bình MA20, cho thấy mạnh hơn trung bình ngắn hạn.' if last>ma20.iloc[-1] else '• Giá đang **dưới** MA20, cho thấy yếu hơn trung bình ngắn hạn.')
        if pd.notna(rsi.iloc[-1]):
            r=float(rsi.iloc[-1]); msg=('RSI trên 70: động lượng đang mạnh, không có nghĩa giá chắc chắn giảm.' if r>70 else 'RSI dưới 30: động lượng đang yếu, không có nghĩa giá chắc chắn tăng.' if r<30 else 'RSI trong vùng 30–70: chưa nằm ở hai cực trị thường dùng.')
            st.write('• '+msg)
        st.write('• MACD đang **trên** đường tín hiệu.' if macd.iloc[-1]>sig.iloc[-1] else '• MACD đang **dưới** đường tín hiệu.')
        if pd.notna(v20.iloc[-1]) and v20.iloc[-1]>0:
            ratio=vnow/v20.iloc[-1]
            st.write(f'• Khối lượng phiên mới nhất bằng **{ratio:.2f} lần** trung bình 20 phiên.')
        st.write('**Điều chưa thể kết luận:** Không thể khẳng định nguyên nhân biến động, giá tương lai hoặc lệnh nên mua/bán chỉ từ những số này.')
    if events is not None and hasattr(events,'empty') and not events.empty and 'symbol' in events.columns:
        related=events[events.symbol==sym]
        if 'available_date' in related:related=related.sort_values('available_date',ascending=False)
        if not related.empty:
            st.write(f'SmartSignal đã lưu **{len(related):,}** lần nhận diện mẫu hình lịch sử trên mã này. Hãy qua Chart Analyzer để kiểm tra các điểm pivot và trạng thái thay vì chỉ nhìn tên mẫu hình.')
