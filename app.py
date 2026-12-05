import streamlit as st
import pandas as pd
from datetime import datetime
from zoneinfo import ZoneInfo

from engine.market_data import get_market_snapshot, get_history, get_live_quotes
from engine.scoring import rank_stocks
from engine.storage import init_db, save_recommendations, load_latest_recommendations, save_snapshot
from engine.config import get_settings

KST = ZoneInfo("Asia/Seoul")
st.set_page_config(page_title="STOCK AI | 한국 주식 분석", page_icon="📈", layout="wide")

st.markdown("""
<style>
.block-container {padding-top: 1.5rem; max-width: 1450px;}
[data-testid="stMetric"] {background: rgba(120,130,150,.08); padding: 14px; border-radius: 12px;}
.stock-title {font-size:2rem;font-weight:800;letter-spacing:-.04em;}
.subtle {color:#8b95a5;font-size:.88rem;}
div[data-testid="stDataFrame"] {border:1px solid rgba(128,128,128,.18);border-radius:12px;}
</style>
""", unsafe_allow_html=True)

settings = get_settings()
init_db()

with st.sidebar:
    st.markdown("## 🧠 STOCK AI")
    st.caption("KOREA STOCK INTELLIGENCE")
    page = st.radio("메뉴", [
        "대시보드", "AI 오늘의 추천주", "종목 상세 분석",
        "추천 성과 기록", "설정 및 데이터"
    ])
    st.divider()
    st.caption("시장: KOSPI · KOSDAQ")
    st.caption("분석 기준: 기술적 지표 + 거래 활성도")
    st.caption("초기 버전 · 투자 참고 정보")

@st.cache_data(ttl=300, show_spinner=False)
def load_ranked(asof: str, max_symbols: int, use_demo: bool):
    snap, source_note = get_market_snapshot(asof=asof, use_demo=use_demo)
    if snap.empty:
        return snap, source_note
    frames = []
    progress = st.progress(0, text="종목별 지표 계산 중...")
    symbols = snap.head(max_symbols)
    for i, (_, row) in enumerate(symbols.iterrows()):
        hist = get_history(str(row["ticker"]), asof=asof, use_demo=use_demo)
        if hist is not None and not hist.empty:
            frames.append(rank_stocks(row, hist))
        progress.progress((i + 1) / max(1, len(symbols)), text=f"분석 중: {i+1}/{len(symbols)}")
    progress.empty()
    if not frames:
        return pd.DataFrame(), source_note
    ranked = pd.DataFrame(frames).sort_values("score", ascending=False).reset_index(drop=True)
    return ranked, source_note

now = datetime.now(KST)
market_open = now.weekday() < 5 and (now.hour, now.minute) >= (9, 0) and (now.hour, now.minute) < (15, 31)
with st.sidebar:
    demo_mode = st.toggle("데모 데이터 사용", value=not settings["kis_ready"], help="실제 데이터 연결 전 화면 확인용입니다. 데모 데이터는 실제 종목 추천이 아닙니다.")
    scan_count = st.select_slider("분석 대상 규모", options=[30, 50, 80, 120], value=50)
    refresh = st.button("지금 다시 분석", use_container_width=True)
    if refresh:
        st.cache_data.clear()
        st.rerun()

st.markdown('<div class="stock-title">오늘의 시장, AI가 먼저 분석합니다.</div>', unsafe_allow_html=True)
st.markdown('<div class="subtle">코스피·코스닥 통합 종목 스크리닝 · 당일 투자 후보 분석</div>', unsafe_allow_html=True)

if page == "설정 및 데이터":
    st.subheader("데이터 연결 상태")
    st.write("KIS API 연결:", "설정됨" if settings["kis_ready"] else "미설정")
    st.write("현재 데이터 모드:", "데모" if demo_mode else "실제 KRX 일별 데이터")
    st.info("실제 데이터는 KRX 일별 데이터 기반이며, KIS API 키를 설정하면 추천 상위 종목의 현재가를 추가 조회합니다. 장중 전 종목 실시간 스캔은 이 MVP의 범위가 아닙니다.")
    st.markdown("### API 설정")
    st.code("KIS_APP_KEY=발급받은_APP_KEY\nKIS_APP_SECRET=발급받은_APP_SECRET\nKIS_BASE_URL=https://openapi.koreainvestment.com:9443", language="bash")
    st.markdown("### 데이터 정책")
    st.write("- 08:30 추천은 직전 거래일까지 확보된 데이터로 산출합니다.")
    st.write("- 장중 갱신은 앱 세션이 활성화된 동안 주기적으로 수행됩니다.")
    st.write("- KRX/증권사 데이터의 재배포·상업적 이용 가능 여부는 제공기관 약관을 확인해야 합니다.")
    st.stop()

if page == "추천 성과 기록":
    st.subheader("추천 성과 기록")
    perf = load_latest_recommendations(limit=300)
    if perf.empty:
        st.info("아직 저장된 추천 기록이 없습니다. 먼저 추천주 분석을 실행해 주세요.")
    else:
        st.dataframe(perf, use_container_width=True, hide_index=True)
        st.caption("초기 버전은 추천 시점 기록만 저장합니다. 실제 수익률 검증은 향후 종가·체결가 기준 성과 추적 모듈로 확장해야 합니다.")
    st.stop()

# Active session refresh. Streamlit fragments rerun only while a visitor session is open.
@st.fragment(run_every="5m" if market_open else None)
def market_view():
    asof = datetime.now(KST).strftime("%Y%m%d")
    with st.spinner("시장 데이터 수집 및 종목 분석 중..."):
        ranked, note = load_ranked(asof, scan_count, demo_mode)

    if ranked.empty:
        st.error("분석 데이터를 가져오지 못했습니다. 데모 모드를 켜거나 데이터 연결을 확인해 주세요.")
        st.caption(note)
        return

    if not demo_mode and settings["kis_ready"] and market_open:
        try:
            quotes = get_live_quotes(ranked.head(10)["ticker"].tolist())
            if not quotes.empty:
                ranked = ranked.merge(quotes, on="ticker", how="left")
        except Exception as e:
            st.warning(f"현재가 조회를 건너뛰었습니다: {e}")

    save_recommendations(ranked.head(10))
    save_snapshot(ranked.head(10))
    st.caption(f"데이터 기준: {note} · 화면 갱신: {datetime.now(KST):%Y-%m-%d %H:%M:%S} KST")

    top = ranked.head(10).copy()
    avg_score = round(float(top["score"].mean()), 1) if len(top) else 0
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("분석 시장", "KOSPI + KOSDAQ")
    c2.metric("분석 종목", f"{len(ranked):,}개")
    c3.metric("추천 후보", f"{len(top)}개")
    c4.metric("TOP 10 평균 점수", f"{avg_score}점")

    if page == "대시보드":
        st.subheader("AI 추천 후보 TOP 10")
        st.dataframe(top[["rank", "name", "ticker", "market", "score", "signal", "reason"]], use_container_width=True, hide_index=True)
        st.subheader("점수 분포")
        st.bar_chart(top.set_index("name")["score"])
        st.info("점수는 규칙 기반 스크리닝 점수이며 수익 확률이나 매수 권유가 아닙니다.")
    elif page == "AI 오늘의 추천주":
        st.subheader("AI 오늘의 추천주 TOP 10")
        st.caption("종목을 선택하면 점수 구성과 분석 근거를 확인할 수 있습니다.")
        st.dataframe(top[["rank", "name", "ticker", "market", "score", "signal", "reason", "close", "change_pct", "volume"]], use_container_width=True, hide_index=True)
        names = {f'{r["name"]} ({r["ticker"]})': r for _, r in top.iterrows()}
        selected = st.selectbox("상세 분석 종목", list(names.keys()))
        row = names[selected]
        st.metric("종합 점수", f'{row["score"]:.1f} / 100', row["signal"])
        parts = pd.DataFrame({"항목": ["거래량", "추세", "RSI", "MACD", "거래대금"], "점수": [row["volume_score"], row["trend_score"], row["rsi_score"], row["macd_score"], row["value_score"]]})
        st.bar_chart(parts.set_index("항목"))
        st.write("**분석 근거:**", row["reason"])
    elif page == "종목 상세 분석":
        st.subheader("종목 상세 분석")
        names = {f'{r["name"]} ({r["ticker"]})': r for _, r in ranked.iterrows()}
        selected = st.selectbox("분석 종목", list(names.keys()))
        row = names[selected]
        hist = get_history(row["ticker"], asof=asof, use_demo=demo_mode)
        st.metric("최근 종가", f'{row["close"]:,.0f}원', f'{row["change_pct"]:+.2f}%')
        st.write(f'**AI 점수:** {row["score"]:.1f}점 · **신호:** {row["signal"]}')
        if hist is not None and not hist.empty:
            st.line_chart(hist.set_index("date")[["close", "ma5", "ma20"]].tail(90))
        st.write("**분석 근거:**", row["reason"])
    else:
        st.subheader("시장 데이터")
        st.dataframe(ranked[["rank", "name", "ticker", "market", "close", "change_pct", "volume", "trading_value", "score"]], use_container_width=True, hide_index=True)

market_view()
st.divider()
st.caption("투자 유의: 본 서비스는 공개된 시장 데이터와 규칙 기반 지표를 이용한 정보 제공 도구입니다. 투자자문 또는 매매 권유가 아니며, 투자 판단과 손익 책임은 이용자에게 있습니다.")
