"""Educational S8 research page for the existing SmartSignal Streamlit app.
Only accesses SSI-derived local SQLite, never writes or requests new data.
"""
import sqlite3

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from s8_expansion import CATALOG, preview_symbol


def render_s8_expansion(db):
    st.subheader('Thư viện 68 mẫu hình và nhóm nghiên cứu')
    st.info('19 mẫu S8 đang có trong D3; 24 mẫu cổ điển mở rộng; 15 mẫu nâng cao và 10 họ Harmonic để học. Các mẫu mới CHƯA được dùng chấm điểm hoặc tạo lệnh.')
    c1,c2,c3,c4=st.columns(4)
    c1.metric('Đã có D3',19);c2.metric('Cổ điển mở rộng',24)
    c3.metric('Nâng cao',15);c4.metric('Harmonic',10)
    q=st.text_input('Tìm mẫu hình',placeholder='Kim cương, Broadening, kênh giá…',key='s8_expand_search')
    group=st.selectbox('Nhóm thư viện',['Tất cả','S8 hiện có','Mở rộng cổ điển','Nâng cao','Harmonic'],key='s8_expand_group')
    rows=[r for r in CATALOG if (group=='Tất cả' or r['stage']==group) and (not q or q.casefold() in (r['name']+' '+r['code']+' '+r['group']).casefold())]
    st.dataframe(pd.DataFrame(rows)[['name','group','stage','engine']].rename(columns={
        'name':'Tên mẫu hình','group':'Nhóm','stage':'Giai đoạn','engine':'Tình trạng nhận diện'}),
        hide_index=True,use_container_width=True)
    st.markdown('### Xem thử nhận diện mở rộng trên cổ phiếu SSI')
    st.caption('Chỉ chạy khi m chọn mã. Đây là bước nghiên cứu hình học, không sửa dữ liệu D3 và chưa phải tín hiệu mua/bán.')
    try:
        with sqlite3.connect(f'file:{db.resolve().as_posix()}?mode=ro',uri=True) as con:
            syms=[row[0] for row in con.execute('SELECT symbol FROM daily_bars GROUP BY symbol HAVING COUNT(*)>=40 ORDER BY symbol')]
    except Exception as exc:
        st.warning(f'Không đọc được danh sách mã đã có nến SSI: {exc}')
        return
    if not syms:
        st.info('Chưa có cổ phiếu đủ 40 phiên trong daily_bars.')
        return
    picked=st.selectbox('Mã cổ phiếu',syms,index=syms.index('FPT') if 'FPT' in syms else 0,key='s8_expand_symbol')
    if not st.button('Phân tích thử mẫu hình mở rộng',key='s8_expand_run'):
        st.caption('Chọn mã rồi nhấn Phân tích thử để xem các ứng viên mới.')
        return
    try:
        res=preview_symbol(db,picked,limit=200)
    except Exception as exc:
        st.error(f'Không thể tính nhận diện thử: {exc}')
        return
    evs=res['candidates'];st.metric('Số ứng viên nghiên cứu trả về',len(evs))
    if not evs:
        st.info('Chưa thấy ứng viên theo bộ ngưỡng nghiên cứu. Không có nghĩa mã không có mẫu hình giá.')
        return
    names={r['code']:r['name'] for r in CATALOG}
    event=st.selectbox('Chọn ứng viên để xem',list(reversed(evs)),
        format_func=lambda e:f"{names.get(e['code'],e['code'])} · {e['available_date']} · {e['status']}",
        key='s8_expand_chosen')
    st.warning('CANDIDATE_RESEARCH = ứng viên hình học. Chưa kiểm chứng phá vỡ, khối lượng, độ tin cậy hoặc hiệu quả backtest.')
    st.write(event['note'])
    with sqlite3.connect(f'file:{db.resolve().as_posix()}?mode=ro',uri=True) as con:
        bars=pd.read_sql_query('SELECT trading_date,open,high,low,close FROM daily_bars WHERE symbol=? AND trading_date<=? ORDER BY trading_date',
                               con,params=(picked,event['available_date']))
    start=max(0,event['start_idx']-35)
    shown=bars.iloc[start:].copy().reset_index(drop=True)
    fig=go.Figure(go.Candlestick(x=shown.trading_date,open=shown.open,high=shown.high,
                                  low=shown.low,close=shown.close,name='SSI OHLCV'))
    anchors=sorted(event['anchors'],key=lambda p:p['index'])
    x=[bars.trading_date.iloc[a['index']] for a in anchors]
    y=[a['price'] for a in anchors]
    fig.add_trace(go.Scatter(x=x,y=y,mode='lines+markers',name='Các đỉnh/đáy được xác nhận',
                             line={'color':'#2563eb','width':2.5},marker={'size':5},
                             hovertemplate='%{x}<br>%{y:,.2f}<extra></extra>'))
    for key,name,color in [('upper_points','Đường biên trên','#e07a19'),
                           ('lower_points','Đường biên dưới','#198f87')]:
        pts=event.get(key,[])
        if pts:
            fig.add_trace(go.Scatter(x=[bars.trading_date.iloc[a] for a,_ in pts],
                  y=[y for _,y in pts],mode='lines',name=name,
                  line={'color':color,'width':1.7,'dash':'dash'}))
    fig.update_layout(height=560,template='plotly_white',title=f'{picked} · Xem thử {names.get(event["code"])}',
                      xaxis_rangeslider_visible=False,hovermode='x unified',margin=dict(l=15,r=15,t=55,b=15))
    st.plotly_chart(fig,use_container_width=True)
    st.caption(f'Ngày nhận diện hợp lệ sớm nhất: {event["available_date"]}. Không vẽ nến sau ngày này. Các điểm phụ chưa được xem là bằng chứng xác nhận tín hiệu.')
