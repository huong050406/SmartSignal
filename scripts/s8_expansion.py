"""SmartSignal S8 research catalogue and READ-ONLY experimental detectors.

No market-data providers or API calls. Only the project's preexisting SSI SQLite.
No inserts into D3/D4/D5/D6/D7/D8; no trade recommendations.
Recognizes 10 candidate patterns in preview only; remaining new patterns are education/research.

CLI: python -m scripts.s8_expansion --symbol FPT --db data/smartsignal.db
"""
from __future__ import annotations
import argparse
import json
import math
import sqlite3
from pathlib import Path

import numpy as np
import pandas as pd

CORE = [
 ('DOUBLE_TOP','Hai đỉnh','Đảo chiều'),('DOUBLE_BOTTOM','Hai đáy','Đảo chiều'),
 ('TRIPLE_TOP','Ba đỉnh','Đảo chiều'),('TRIPLE_BOTTOM','Ba đáy','Đảo chiều'),
 ('HEAD_SHOULDERS','Vai–Đầu–Vai','Đảo chiều'),('INVERSE_HEAD_SHOULDERS','Vai–Đầu–Vai ngược','Đảo chiều'),
 ('ASCENDING_TRIANGLE','Tam giác tăng','Tích lũy'),('DESCENDING_TRIANGLE','Tam giác giảm','Tích lũy'),
 ('SYMMETRICAL_TRIANGLE','Tam giác cân','Tích lũy'),('RECTANGLE','Hình chữ nhật','Tích lũy'),
 ('BULL_FLAG','Cờ tăng','Tiếp diễn'),('BEAR_FLAG','Cờ giảm','Tiếp diễn'),
 ('BULL_PENNANT','Cờ đuôi nheo tăng','Tiếp diễn'),('BEAR_PENNANT','Cờ đuôi nheo giảm','Tiếp diễn'),
 ('RISING_WEDGE','Nêm tăng','Tích lũy'),('FALLING_WEDGE','Nêm giảm','Tích lũy'),
 ('CUP_HANDLE','Cốc và tay cầm','Tích lũy'),('ROUNDING_TOP','Đỉnh vòm','Đảo chiều'),
 ('ROUNDING_BOTTOM','Đáy tròn','Đảo chiều')]
ADDED = [
 ('BROADENING_TOP','Đỉnh mở rộng','Mở rộng'),('BROADENING_BOTTOM','Đáy mở rộng','Mở rộng'),
 ('RIGHT_ANGLED_ASC_BROADENING','Mở rộng góc vuông tăng','Mở rộng'),
 ('RIGHT_ANGLED_DESC_BROADENING','Mở rộng góc vuông giảm','Mở rộng'),
 ('ASC_BROADENING_WEDGE','Nêm mở rộng tăng','Mở rộng'),
 ('DESC_BROADENING_WEDGE','Nêm mở rộng giảm','Mở rộng'),
 ('DIAMOND_TOP','Đỉnh kim cương','Đảo chiều'),('DIAMOND_BOTTOM','Đáy kim cương','Đảo chiều'),
 ('INVERTED_CUP_HANDLE','Cốc và tay cầm ngược','Đảo chiều'),
 ('HIGH_TIGHT_FLAG','Cờ tăng mạnh','Tiếp diễn'),
 ('ASC_PRICE_CHANNEL','Kênh giá tăng','Kênh giá'),('DESC_PRICE_CHANNEL','Kênh giá giảm','Kênh giá'),
 ('MEASURED_MOVE_UP','Nhịp tăng đo lường','Tiếp diễn'),('MEASURED_MOVE_DOWN','Nhịp giảm đo lường','Tiếp diễn'),
 ('BUMP_RUN_TOP','Bump-and-Run đỉnh','Đảo chiều'),('BUMP_RUN_BOTTOM','Bump-and-Run đáy','Đảo chiều'),
 ('COMPLEX_HS_TOP','Vai–Đầu–Vai phức tạp','Đảo chiều'),
 ('COMPLEX_HS_BOTTOM','Vai–Đầu–Vai ngược phức tạp','Đảo chiều'),
 ('V_TOP','Đỉnh chữ V','Đảo chiều'),('V_BOTTOM','Đáy chữ V','Đảo chiều'),
 ('ISLAND_TOP','Đảo chiều đảo giá ở đỉnh','Đảo chiều'),
 ('ISLAND_BOTTOM','Đảo chiều đảo giá ở đáy','Đảo chiều'),
 ('THREE_FALLING_PEAKS','Ba đỉnh hạ dần','Đảo chiều'),
 ('THREE_RISING_VALLEYS','Ba đáy nâng dần','Đảo chiều')]
ADVANCED = [
 ('BIG_M','M lớn'),('BIG_W','W lớn'),('ASC_SCALLOP','Vỏ sò tăng'),('DESC_SCALLOP','Vỏ sò giảm'),
 ('ROOF','Mái nhà'),('INVERTED_ROOF','Mái nhà ngược'),('PIPE_TOP','Đỉnh ống'),('PIPE_BOTTOM','Đáy ống'),
 ('HORN_TOP','Đỉnh sừng'),('HORN_BOTTOM','Đáy sừng'),('THREE_PEAKS_DOMED_HOUSE','Ba đỉnh và nhà vòm'),
 ('CLOUDBANKS','Cloudbanks'),('DIVING_BOARD','Diving Board'),
 ('BULLISH_WOLFE_WAVE','Wolfe Wave tăng'),('BEARISH_WOLFE_WAVE','Wolfe Wave giảm')]
HARMONIC = [
 ('AB_CD','AB=CD'),('GARTLEY','Gartley'),('BAT','Bat'),('BUTTERFLY','Butterfly'),
 ('CRAB','Crab'),('DEEP_CRAB','Deep Crab'),('SHARK','Shark'),('CYPHER','Cypher'),
 ('FIVE_ZERO','5-0'),('THREE_DRIVES','Three Drives')]
# These experimental classifiers are *not* production-ready, never used by D6/D7.
EXPERIMENTAL = {
 'BROADENING_TOP','BROADENING_BOTTOM','RIGHT_ANGLED_ASC_BROADENING',
 'RIGHT_ANGLED_DESC_BROADENING','ASC_BROADENING_WEDGE','DESC_BROADENING_WEDGE',
 'ASC_PRICE_CHANNEL','DESC_PRICE_CHANNEL','MEASURED_MOVE_UP','MEASURED_MOVE_DOWN'
}
CATALOG = ([{'code':c,'name':n,'group':g,'stage':'S8 hiện có','engine':'D3 hiện có'} for c,n,g in CORE]
 + [{'code':c,'name':n,'group':g,'stage':'Mở rộng cổ điển',
     'engine':'Xem thử — chưa xác nhận' if c in EXPERIMENTAL else 'Nghiên cứu — chưa có thuật toán'} for c,n,g in ADDED]
 + [{'code':c,'name':n,'group':'Nâng cao','stage':'Nâng cao','engine':'Nghiên cứu — chưa có thuật toán'} for c,n in ADVANCED]
 + [{'code':c,'name':n,'group':'Harmonic','stage':'Harmonic','engine':'Nghiên cứu — chưa có thuật toán'} for c,n in HARMONIC])
assert len(CORE)==19 and len(ADDED)==24 and len(ADVANCED)==15 and len(HARMONIC)==10
assert len(CATALOG)==68 and len({r['code'] for r in CATALOG})==68


def _line(a,b,x):
    return a['price']+(b['price']-a['price'])*(x-a['idx'])/(b['idx']-a['idx'])


def _rate(a,b,mid):
    return (b['price']-a['price'])/(b['idx']-a['idx'])/mid


def _base_pivot(p):
    return {'idx':int(p['idx']),'available':int(p['available']),
            'side':str(p['side']),'price':float(p['price'])}


def _valid_sequence(q, asof, min_span, max_span):
    if not all(p['available']<=asof for p in q):return False
    if any(p['price']<=0 or not math.isfinite(p['price']) for p in q):return False
    if any(b['idx']<=a['idx'] or b['idx']-a['idx']<3 for a,b in zip(q,q[1:])):return False
    span=q[-1]['idx']-q[0]['idx']
    return min_span<=span<=max_span


def detect_candidates_from_pivots(pivots, asof, *, closes=None, min_span=14, max_span=250):
    """Preview only. Each candidate's recognition_date is no earlier than pivot confirmation.

    The detector uses 4 or 6 alternating, confirmed pivots. No future bars are read.
    Four-pivot broadening structures are extremely preliminary; no breakout claim.
    """
    ps=sorted((_base_pivot(p) for p in pivots if p['side'] in ('HIGH','LOW')),
              key=lambda z:(z['idx'],z['available']))
    output={}
    for end in range(3,len(ps)):
        q=ps[end-3:end+1]
        if not _valid_sequence(q,asof,min_span,max_span):continue
        hs=[z for z in q if z['side']=='HIGH']; ls=[z for z in q if z['side']=='LOW']
        if len(hs)!=2 or len(ls)!=2:continue
        if any(a['side']==b['side'] for a,b in zip(q,q[1:])):continue
        mid=float(np.mean([z['price'] for z in q]))
        if mid<=0:continue
        hu=_rate(*hs,mid);ld=_rate(*ls,mid)
        left=q[0]['idx'];right=q[-1]['idx']
        w0=_line(*hs,left)-_line(*ls,left)
        w1=_line(*hs,right)-_line(*ls,right)
        if min(w0,w1)<=0 or not(.025<=w0/mid<=.55 and .025<=w1/mid<=.55):continue
        kind=None
        # Normalized price slope per bar. Margins are research starting points.
        flat=.00085; slope_min=.0013
        wide=w1>w0*1.18
        parallel=abs(hu-ld)<.0008 and abs(w1-w0)/w0<.2
        if wide:
            if hu>slope_min and ld<-slope_min and closes is not None and left>=20:
                # Context, not first-pivot parity, determines candidate top/bottom.
                prev=float(closes[left-1])/float(closes[left-20])-1 if float(closes[left-20])>0 else 0
                if prev>=.04:kind='BROADENING_TOP'
                elif prev<=-.04:kind='BROADENING_BOTTOM'
            elif hu>slope_min and abs(ld)<flat:
                kind='RIGHT_ANGLED_ASC_BROADENING'
            elif abs(hu)<flat and ld<-slope_min:
                kind='RIGHT_ANGLED_DESC_BROADENING'
            elif hu>slope_min and ld>slope_min and hu>ld+flat:
                kind='ASC_BROADENING_WEDGE'
            elif hu<-slope_min and ld<-slope_min and hu>ld+flat:
                kind='DESC_BROADENING_WEDGE'
        elif parallel and abs(hu)>slope_min:
            kind='ASC_PRICE_CHANNEL' if hu>0 else 'DESC_PRICE_CHANNEL'
        if kind:
            available=max(p['available'] for p in q)
            key=(kind,q[-1]['idx'])
            output[key]={'code':kind,'start_idx':left,'end_idx':right,
                'available_idx':available,'status':'CANDIDATE_RESEARCH',
                'upper_points':[[h['idx'],h['price']] for h in hs],
                'lower_points':[[l['idx'],l['price']] for l in ls],
                'anchors':[dict(index=p['idx'],price=p['price'],role=p['side'],
                                label=('Đỉnh' if p['side']=='HIGH' else 'Đáy')) for p in q],
                'slope_upper':round(hu,6),'slope_lower':round(ld,6),
                'note':'Ứng viên hình học; chưa kiểm tra đủ số lần chạm, xu hướng, phá vỡ hay hiệu quả.'}
    # Measured moves use 5 alternating points. This is descriptive geometry, not confirmed trend.
    for end in range(4,len(ps)):
        q=ps[end-4:end+1]
        if not _valid_sequence(q,asof,max(min_span,20),max_span):continue
        if any(a['side']==b['side'] for a,b in zip(q,q[1:])):continue
        if q[0]['side'] != q[2]['side'] or q[2]['side'] != q[4]['side']:continue
        # Two disjoint directional impulses q0->q1 and q2->q3, separated by corrections.
        # Bullish move: LOW-HIGH-LOW-HIGH-LOW; bearish symmetric.
        up=q[0]['side']=='LOW'
        m1=(q[1]['price']-q[0]['price']) if up else (q[0]['price']-q[1]['price'])
        m2=(q[3]['price']-q[2]['price']) if up else (q[2]['price']-q[3]['price'])
        mid=float(np.mean([p['price'] for p in q]));r=m2/m1 if m1>0 else 0
        if m1/mid<.06 or not (.72<=r<=1.32):continue
        if up and not (q[3]['price']>q[1]['price'] and q[2]['price']>q[0]['price']):continue
        if not up and not (q[3]['price']<q[1]['price'] and q[2]['price']<q[0]['price']):continue
        kind='MEASURED_MOVE_UP' if up else 'MEASURED_MOVE_DOWN'
        key=(kind,q[-1]['idx']);output[key]={
            'code':kind,'start_idx':q[0]['idx'],'end_idx':q[-1]['idx'],
            'available_idx':max(p['available'] for p in q),
            'status':'CANDIDATE_RESEARCH','ratio':round(r,3),
            'anchors':[dict(index=p['idx'],price=p['price'],role=p['side'],
                            label=f'Nhịp {i+1}') for i,p in enumerate(q)],
            'note':'Nhịp đo lường sơ bộ; KHÔNG dùng làm điểm vào lệnh.'}
    return sorted(output.values(),key=lambda r:(r['available_idx'],r['code']))


def preview_symbol(db: str | Path,symbol:str,limit=200):
    """Only reads SSI-derived daily_bars and previously confirmed pivot_events."""
    path=Path(db).resolve()
    with sqlite3.connect(f'file:{path.as_posix()}?mode=ro',uri=True) as con:
        bars=pd.read_sql_query('SELECT trading_date,close FROM daily_bars WHERE symbol=? ORDER BY trading_date',con,params=(symbol,))
        if len(bars)<40:return {'symbol':symbol,'bars':len(bars),'candidates':[],'notice':'Chưa đủ dữ liệu.'}
        dt={str(v):i for i,v in enumerate(bars.trading_date)}
        rows=con.execute('SELECT pivot_date,confirmed_date,direction,price FROM pivot_events WHERE symbol=? ORDER BY pivot_date',(symbol,)).fetchall()
    pivots=[]
    for day,confirmed,side,price in rows:
        if str(day) not in dt or str(confirmed) not in dt or side not in ('HIGH','LOW'):continue
        if price is None or not math.isfinite(float(price)):continue
        pivots.append(dict(idx=dt[str(day)],available=dt[str(confirmed)],side=side,price=float(price)))
    events=detect_candidates_from_pivots(pivots,len(bars)-1,closes=bars.close.to_numpy(float))
    # Present only events whose anchors and prices are observable at their own recognition dates.
    for e in events:
        e['start_date']=str(bars.trading_date.iloc[e['start_idx']]);e['end_date']=str(bars.trading_date.iloc[e['end_idx']]);e['available_date']=str(bars.trading_date.iloc[e['available_idx']])
    return {'symbol':symbol,'bars':len(bars),'candidates':events[-limit:],
            'notice':'Nghiên cứu hình học, không ghi D3 hoặc tạo khuyến nghị.'}


def main():
    p=argparse.ArgumentParser(description='SSI-only S8 read-only extended pattern preview')
    p.add_argument('--db',default='data/smartsignal.db')
    p.add_argument('--symbol',default='FPT')
    p.add_argument('--catalog',action='store_true')
    p.add_argument('--limit',type=int,default=15)
    args=p.parse_args()
    if args.catalog:
        print(json.dumps(CATALOG,ensure_ascii=False,indent=2));return
    result=preview_symbol(args.db,args.symbol,args.limit)
    print(json.dumps(result,ensure_ascii=False,indent=2))

if __name__=='__main__': main()
