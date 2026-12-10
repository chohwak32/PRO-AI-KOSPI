import pandas as pd


def rank_stocks(snapshot_row, history, research_entries=None):
    """Technical screening blended with matched, public 3PROTV video metadata."""
    h = history.copy().sort_values("date")
    h["close"] = pd.to_numeric(h["close"], errors="coerce")
    h["volume"] = pd.to_numeric(h["volume"], errors="coerce")
    h = h.dropna(subset=["close"]).copy()
    if len(h) < 25:
        raise ValueError("분석에 필요한 과거 데이터가 부족합니다.")

    for period in (5, 20, 60, 120):
        h[f"ma{period}"] = h["close"].rolling(period).mean()

    delta = h["close"].diff()
    gain = delta.clip(lower=0).rolling(14).mean()
    loss = (-delta.clip(upper=0)).rolling(14).mean()
    rs = gain / loss.replace(0, float("nan"))
    h["rsi"] = 100 - (100 / (1 + rs))

    ema12 = h["close"].ewm(span=12, adjust=False).mean()
    ema26 = h["close"].ewm(span=26, adjust=False).mean()
    h["macd"] = ema12 - ema26
    h["signal_line"] = h["macd"].ewm(span=9, adjust=False).mean()

    last, prev = h.iloc[-1], h.iloc[-2]
    close = float(last["close"])
    ma5, ma20, ma60, ma120 = last["ma5"], last["ma20"], last["ma60"], last["ma120"]
    available_mas = [v for v in (ma5, ma20, ma60, ma120) if pd.notna(v)]
    above_count = sum(close > float(v) for v in available_mas)
    bullish_pairs = sum(
        float(a) > float(b)
        for a, b in ((ma5, ma20), (ma20, ma60), (ma60, ma120))
        if pd.notna(a) and pd.notna(b)
    )
    trend_score = min(25.0, above_count * 4.0 + bullish_pairs * 3.0)

    avg_vol = h["volume"].tail(20).mean()
    vol_ratio = float(last["volume"] / avg_vol) if pd.notna(avg_vol) and avg_vol > 0 else 1.0
    volume_score = min(15.0, max(0.0, 7.5 + (vol_ratio - 1.0) * 5.0))

    rsi = float(last["rsi"]) if pd.notna(last["rsi"]) else 50.0
    if 45 <= rsi <= 65:
        rsi_score = 10.0
    elif 35 <= rsi < 45 or 65 < rsi < 70:
        rsi_score = 7.0
    elif 30 <= rsi < 35:
        rsi_score = 5.0
    elif 70 <= rsi < 80:
        rsi_score = 3.0
    elif rsi >= 80:
        rsi_score = 1.0
    else:
        rsi_score = 4.0

    macd_bull = bool(last["macd"] > last["signal_line"])
    golden_cross = macd_bull and bool(prev["macd"] <= prev["signal_line"])
    death_cross = (not macd_bull) and bool(prev["macd"] >= prev["signal_line"])
    macd_score = 15.0 if golden_cross else (11.0 if macd_bull else (1.0 if death_cross else 4.0))

    value = float(snapshot_row.get("trading_value", 0) or 0)
    value_score = min(5.0, max(0.0, value / 20_000_000_000 * 5.0))
    raw_score = trend_score + volume_score + rsi_score + macd_score + value_score
    technical_score = raw_score / 70.0 * 100.0

    # Score only explicit company/ticker mentions in public 삼프로TV RSS metadata.
    matched_news = []
    company_terms = {str(snapshot_row.get("name", "")).strip().lower(), str(snapshot_row.get("ticker", "")).strip().lower()}
    company_terms = {term for term in company_terms if term and term != "nan"}
    positive_terms = ("수혜", "호실적", "실적 개선", "성장", "상향", "강세", "매수", "긍정", "기대")
    negative_terms = ("부진", "하향", "적자", "악화", "급락", "리스크", "우려", "매도", "약세")
    for entry in (research_entries or []):
        if entry.get("출처") != "삼프로TV":
            continue
        text = (str(entry.get("제목", "")) + " " + str(entry.get("요약", ""))).lower()
        if any(term in text for term in company_terms):
            matched_news.append(text)
    news_score = 7.5
    news_label = "삼프로TV 공개자료 미언급"
    if matched_news:
        pos = sum(any(term in text for term in positive_terms) for text in matched_news)
        neg = sum(any(term in text for term in negative_terms) for text in matched_news)
        news_score = max(0.0, min(15.0, 7.5 + (pos - neg) * 2.5))
        news_label = f"삼프로TV 공개영상 {len(matched_news)}건 언급 · " + ("긍정 키워드" if pos > neg else ("부정 키워드" if neg > pos else "중립")) + " 기준"
    score = round(technical_score * 0.85 + (news_score / 15.0 * 100.0) * 0.15, 1)

    signal = "강한 관심" if score >= 75 else ("관심" if score >= 60 else "관찰")
    ma_text = "상승 정렬" if bullish_pairs == 3 else f"이평 정렬 {bullish_pairs}/3"
    macd_text = "골든크로스" if golden_cross else ("MACD 강세" if macd_bull else ("데드크로스" if death_cross else "MACD 약세"))
    reason = " · ".join([
        ma_text, f"거래량 {vol_ratio:.1f}배",
        f"RSI {rsi:.0f}" + (" 과열" if rsi >= 70 else ""), macd_text,
    ])

    return {
        "ticker": str(snapshot_row["ticker"]).zfill(6),
        "name": snapshot_row["name"], "market": snapshot_row["market"],
        "close": float(snapshot_row["close"]),
        "change_pct": float(snapshot_row.get("change_pct", 0) or 0),
        "volume": int(snapshot_row.get("volume", 0) or 0),
        "trading_value": value, "score": score, "signal": signal,
        "volume_score": round(volume_score, 1), "trend_score": round(trend_score, 1),
        "rsi_score": round(rsi_score, 1), "macd_score": round(macd_score, 1),
        "value_score": round(value_score, 1), "reason": reason + " · " + news_label,
        "rsi_value": round(rsi, 1), "volume_ratio": round(vol_ratio, 2),
        "ma5_value": round(float(ma5), 1) if pd.notna(ma5) else None,
        "ma20_value": round(float(ma20), 1) if pd.notna(ma20) else None,
        "ma60_value": round(float(ma60), 1) if pd.notna(ma60) else None,
        "ma120_value": round(float(ma120), 1) if pd.notna(ma120) else None,
        "ma_alignment": ma_text, "macd_signal": macd_text,
        "flow_score": None, "macro_score": None,
        "score_coverage": "기술적 지표 85% + 삼프로TV 공개자료 15%",
        "technical_score": round(technical_score, 1), "threepro_score": round(news_score, 1),
        "threepro_mentions": len(matched_news), "threepro_basis": news_label,
    }
