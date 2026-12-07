import pandas as pd

def rank_stocks(snapshot_row, history):
    h=history.copy().sort_values("date")
    h["close"]=pd.to_numeric(h["close"],errors="coerce")
    h["volume"]=pd.to_numeric(h["volume"],errors="coerce")
    h=h.dropna(subset=["close"]).copy()
    if len(h)<25: raise ValueError("분석에 필요한 과거 데이터가 부족합니다.")
    h["ma5"]=h["close"].rolling(5).mean()
    h["ma20"]=h["close"].rolling(20).mean()
    delta=h["close"].diff()
    gain=delta.clip(lower=0).rolling(14).mean()
    loss=(-delta.clip(upper=0)).rolling(14).mean()
    rs=gain/loss.replace(0,float("nan"))
    h["rsi"]=100-(100/(1+rs))
    ema12=h["close"].ewm(span=12,adjust=False).mean()
    ema26=h["close"].ewm(span=26,adjust=False).mean()
    h["macd"]=ema12-ema26
    h["signal_line"]=h["macd"].ewm(span=9,adjust=False).mean()
    last,prev=h.iloc[-1],h.iloc[-2]
    avg_vol=h["volume"].tail(20).mean()
    vol_ratio=float(last["volume"]/avg_vol) if pd.notna(avg_vol) and avg_vol>0 else 1.0
    volume_score=min(20,max(0,(vol_ratio-0.7)*12))
    trend_score=20 if last["close"]>last["ma5"]>last["ma20"] else (12 if last["close"]>last["ma20"] else 5)
    rsi=float(last["rsi"]) if pd.notna(last["rsi"]) else 50
    rsi_score=15 if 50<=rsi<=68 else (9 if 42<=rsi<50 or 68<rsi<=75 else 3)
    macd_score=15 if last["macd"]>last["signal_line"] and prev["macd"]<=prev["signal_line"] else (11 if last["macd"]>last["signal_line"] else 4)
    value=float(snapshot_row.get("trading_value",0) or 0)
    value_score=min(5,max(0,value/20000000000*5))
    score=round((volume_score+trend_score+rsi_score+macd_score+value_score)/75*100,1)
    signal="강한 관심" if score>=75 else ("관심" if score>=60 else "관찰")
    reason=" · ".join([f"거래량 {vol_ratio:.1f}배" if vol_ratio>=1.3 else "거래량 보통","20일선 위" if last["close"]>last["ma20"] else "20일선 아래",f"RSI {rsi:.0f}","MACD 강세" if last["macd"]>last["signal_line"] else "MACD 약세"])
    return {"ticker":str(snapshot_row["ticker"]).zfill(6),"name":snapshot_row["name"],"market":snapshot_row["market"],
      "close":float(snapshot_row["close"]),"change_pct":float(snapshot_row.get("change_pct",0) or 0),
      "volume":int(snapshot_row.get("volume",0) or 0),"trading_value":value,"score":score,"signal":signal,
      "volume_score":round(volume_score,1),"trend_score":round(trend_score,1),"rsi_score":round(rsi_score,1),
      "macd_score":round(macd_score,1),"value_score":round(value_score,1),"reason":reason,
      "rsi_value":round(rsi,1),"volume_ratio":round(vol_ratio,2)}
