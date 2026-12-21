import streamlit as st
import pandas as pd
import altair as alt
from datetime import datetime
from zoneinfo import ZoneInfo
from engine.market_data import get_market_snapshot, get_history, get_live_quotes
from engine.scoring import rank_stocks
from engine.storage import init_db, save_recommendations, load_latest_recommendations
from engine.config import get_settings
from engine.investor_macro import get_investor_flows, get_investor_flow_history
from engine.research_sources import load_public_research
from engine.board import CATEGORIES, list_posts, get_post, create_post, list_comments, create_comment, delete_post, delete_comment
from engine.auth import get_supabase_client, current_user, sign_up, sign_in, sign_out, send_password_reset, is_admin, get_supabase_admin_client, list_members, update_member_profile, set_member_ban
from engine.privacy_deletion import get_member_data_summary, delete_member_and_data, run_privacy_deletion_self_test

st.set_page_config(page_title="PICKSTOCK AI | 한국 주식 인텔리전스",page_icon="✦",layout="wide",initial_sidebar_state="collapsed")
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;600;700;800&family=Noto+Sans+KR:wght@400;600;700;800&display=swap');
html,body,[class*="css"]{font-family:'DM Sans','Noto Sans KR',sans-serif}
.stApp{background:radial-gradient(ellipse at 70% -10%,#1b3150 0%,#080d18 45%);color:#f4f7fc}
.block-container{max-width:1440px;padding-top:1.5rem}
[data-testid="stSidebar"]{background:#0d1524}
/* Hide the empty Streamlit sidebar and its expand/collapse controls on mobile. */
@media(max-width:768px){
 [data-testid="stSidebar"],[data-testid="stSidebarCollapsedControl"],
 [data-testid="collapsedControl"],button[kind="header"]{display:none!important}
 section[data-testid="stMain"]{margin-left:0!important}
}

.top-nav-label{color:#57e3b0;font-size:12px;letter-spacing:.12em;font-weight:800;margin:0 0 6px}
div[role="radiogroup"][aria-label="페이지 메뉴"]{gap:6px;flex-wrap:wrap}
div[role="radiogroup"][aria-label="페이지 메뉴"] label{border:1px solid #2a3d57;border-radius:999px;padding:5px 12px;background:#101c2c}
@media(max-width:768px){
 .block-container{padding:0.55rem 0.75rem 2rem}
 .hero{padding:18px 16px;border-radius:15px}
 .hero h1{font-size:27px}
 div[data-testid="stForm"]{padding:10px!important;margin:0!important}
 div[data-testid="stForm"] input{min-height:38px}
 div[data-testid="stTabs"] button{font-size:13px;padding:7px 8px}
 div[role="radiogroup"][aria-label="페이지 메뉴"]{display:flex;flex-wrap:wrap;gap:5px}
 div[role="radiogroup"][aria-label="페이지 메뉴"] label{padding:4px 9px;font-size:12px}
 div[data-testid="stVerticalBlockBorderWrapper"]{padding:10px!important}
}

[data-testid="stMetric"]{background:#111a2b;border:1px solid #243149;padding:15px;border-radius:15px}
.hero{padding:30px;border:1px solid #2b3d58;border-radius:22px;background:linear-gradient(115deg,#182b43,#0d1829);margin-bottom:20px}
.eyebrow{color:#57e3b0;font-size:12px;letter-spacing:.15em;font-weight:800}
.hero h1{font-size:clamp(30px,4vw,46px);line-height:1.2;margin:12px 0;color:#fff;font-weight:900}

.hero p{color:#aab8cc;line-height:1.7;margin:0}
.board-hero{padding:28px 30px;border:1px solid #2b405b;border-radius:20px;background:linear-gradient(120deg,#142b43,#101c2e 65%,#122438);margin:0 0 22px;box-shadow:0 12px 32px rgba(0,0,0,.18)}
.board-kicker{color:#59d8ae;font-size:11px;letter-spacing:.16em;font-weight:800}
.board-hero h1{font-size:clamp(25px,3vw,36px);font-weight:850;color:#f5f8ff;margin:10px 0 7px}
.board-hero p{color:#aebed2;margin:0;line-height:1.65}
[data-testid="stMetric"]{background:linear-gradient(145deg,#142238,#101a2a);border:1px solid #293b55;border-radius:13px}
[data-testid="stExpander"]{border-color:#2a3d57!important;border-radius:12px!important;background:rgba(15,27,44,.55)}
[data-testid="stVerticalBlockBorderWrapper"]{border-color:#2a3d57!important;background:rgba(17,29,46,.62)}
div[data-testid="stForm"]{border:1px solid #2a3d57;border-radius:14px;padding:16px;background:#101c2c}

</style>
""",unsafe_allow_html=True)

settings=get_settings()
init_db()

def mts_style(frame, change_col, price_cols=()):
    """Hide all non-rank values for ranks 1-3 in tables outside the TOP 3 page."""
    # Use object dtype so hidden empty strings never collide with numeric columns.
    display_frame = frame.copy().astype(object)
    rank_col = "순위" if "순위" in display_frame.columns else ("rank" if "rank" in display_frame.columns else None)
    if rank_col:
        ranks = pd.to_numeric(display_frame[rank_col], errors="coerce")
        # Ranks 1-3 are exclusive to the dedicated TOP 3 page.
        display_frame = display_frame.loc[ranks.ge(4)].copy()
    def paint_row(row):
        try:
            change = float(row.get(change_col, 0) or 0)
        except (TypeError, ValueError):
            change = 0
        color = "#ff5252" if change > 0 else ("#4f9bff" if change < 0 else "#c5ccd6")
        return [
            f"color: {color}; font-weight: 700;" if col in price_cols or col == change_col else ""
            for col in row.index
        ]
    styled = display_frame.style.apply(paint_row, axis=1)
    price_labels = {"현재가", "전일 대비", "KRX 종가", "종가", "시가", "고가", "저가", "live_price", "live_change", "close", "open", "high", "low"}
    # A callable formatter safely handles both numeric values and masked empty cells.
    formats = {
        col: (lambda value: "" if value == "" or pd.isna(value) else f"{float(value):,.0f}")
        for col in display_frame.columns if col in price_labels
    }
    if formats:
        styled = styled.format(formats, na_rep="-")
    return styled

# Supabase email/password authentication
auth_client = get_supabase_client()
user = current_user()

# Safe defaults for visitors who are not logged in.
demo = bool(not settings["kis_ready"])
count = 30

# Keep member settings in the sidebar; primary navigation and login are placed
# in the main page so they remain visible and usable on mobile screens.
with st.sidebar:
    if user is not None:
        st.markdown("### 회원 서비스")
        st.success("로그인: " + str(user.get("display_name") or user.get("email")))
        st.caption(str(user.get("email", "")))
        if is_admin(user):
            st.success("관리자 권한 활성화")
        if st.button("로그아웃", key="auth_logout", use_container_width=True):
            sign_out(auth_client)
            st.session_state["menu_page"] = "서비스 안내"
            st.rerun()
        demo=bool(not settings["kis_ready"])
        count=30
        demo=st.toggle("데모 데이터 사용",value=not settings["kis_ready"],help="데모 데이터는 실제 시세가 아닌 가상 예시입니다.")
        count=st.select_slider("분석 범위",options=[20,30,50,80,120],value=30)
        if settings["kis_ready"] and not demo:
            st.success("한국투자증권 API 키 설정 확인")
            st.caption("API 환경: " + ("모의투자" if settings.get("kis_env") in {"demo","paper","virtual","모의"} else "실전투자"))
            if st.button("실시간 현재가 새로고침", use_container_width=True):
                get_live_quotes.clear()
                st.rerun()
        elif not settings["kis_ready"]:
            st.warning("KIS 실시간 시세 API 미설정")
        if settings.get("krx_ready"):
            st.success("KRX 로그인 정보 설정 확인")
        else:
            st.warning("KRX_ID / KRX_PW 미설정: 실제 종목 분석 데이터를 불러오려면 KRX 회원 로그인 정보가 필요합니다.")
            with st.expander("KRX 데이터 연결 설정 방법"):
                st.markdown("1. [KRX 정보데이터시스템](https://data.krx.co.kr)에 회원가입합니다.\\n2. Streamlit Cloud → 앱 → Settings → Secrets에 아래 두 항목을 추가합니다.\\n3. 저장 후 앱을 재부팅합니다.")
                st.code('KRX_ID = "KRX_로그인_ID"\\nKRX_PW = "KRX_로그인_비밀번호"', language="toml")
                st.caption("KRX 비밀번호는 GitHub 코드나 채팅에 입력하지 말고 Streamlit Secrets에만 저장하세요.")
        if st.button("데이터 다시 분석",use_container_width=True):
            st.cache_data.clear()
            st.rerun()
    else:
        st.caption("회원 로그인 및 데이터 설정은 화면 상단에서 이용할 수 있습니다.")

pages=["통합 인텔리전스","오늘의 추천주 TOP 3","오늘의 발견","AI 종목 랭킹","종목 딥다이브","추천 성과","수급 분석","커뮤니티 게시판","문의 및 운영정보","이용약관","서비스 안내","투자 학습 가이드","개인정보처리방침","투자위험고지"]
if is_admin(user):
    pages.insert(0, "관리자")
if user is None:
    pages = [p for p in pages if p in {
        "커뮤니티 게시판", "문의 및 운영정보", "이용약관",
        "서비스 안내", "투자 학습 가이드", "개인정보처리방침", "투자위험고지"
    }]
default_page = "통합 인텔리전스" if user else "서비스 안내"
if default_page not in pages:
    default_page = pages[0]
# Apply navigation changes requested by a successful login/signup on the next
# run, before the keyed radio widget is instantiated.
pending_page = st.session_state.pop("menu_page_pending", None)
if pending_page in pages:
    st.session_state["menu_page"] = pending_page
if st.session_state.get("menu_page") not in pages:
    st.session_state["menu_page"] = default_page

# A compact horizontal navigation bar is easier to discover than a hidden
# mobile sidebar. Streamlit wraps the choices on narrow screens.
st.markdown('<div class="top-nav-label">PICKSTOCK AI · 메뉴</div>', unsafe_allow_html=True)
page=st.radio("페이지 메뉴",pages,key="menu_page",horizontal=True,label_visibility="collapsed")

# Defense in depth: even if a stale or manipulated session selects this page,
# non-admin users are stopped before any administrator UI or data is rendered.
if page == "관리자" and not is_admin(user):
    st.error("관리자 권한이 필요합니다. 일반 회원은 관리자 페이지에 접근할 수 없습니다.")
    st.stop()

if auth_client is None:
    st.info("회원 기능은 Supabase 연결 후 활성화됩니다.")
elif user is None:
    with st.container(border=True):
        st.markdown("#### 회원 로그인")
        st.caption("로그인 후 시장 분석 및 종목별 기능을 이용할 수 있습니다.")
        auth_tab, signup_tab, reset_tab = st.tabs(["로그인", "회원가입", "비밀번호 재설정"])
        with auth_tab:
            with st.form("login_form", clear_on_submit=False):
                login_email = st.text_input("이메일", key="login_email")
                login_password = st.text_input("비밀번호", type="password", key="login_password")
                login_submit = st.form_submit_button("로그인", use_container_width=True)
            if login_submit:
                try:
                    if sign_in(auth_client, login_email.strip(), login_password):
                        st.session_state["menu_page_pending"] = "통합 인텔리전스"
                        st.rerun()
                except Exception as exc:
                    error_text = str(exc).strip()
                    error_lower = error_text.lower()
                    if "email not confirmed" in error_lower or "email_not_confirmed" in error_lower:
                        st.error("이메일 인증이 완료되지 않았습니다. 가입한 이메일의 인증 링크를 먼저 확인해 주세요.")
                    elif "invalid login credentials" in error_lower or "invalid_credentials" in error_lower:
                        st.error("이메일 또는 비밀번호가 올바르지 않습니다. 비밀번호 재설정도 이용할 수 있습니다.")
                    elif "too many requests" in error_lower or "rate limit" in error_lower:
                        st.error("로그인 시도가 너무 많습니다. 잠시 후 다시 시도해 주세요.")
                    else:
                        st.error("로그인 처리 중 오류가 발생했습니다. 아래 오류 내용을 운영자에게 전달해 주세요.")
                        st.code(error_text[:500] if error_text else "상세 오류 메시지가 반환되지 않았습니다.")
        with signup_tab:
            with st.form("signup_form"):
                signup_name = st.text_input("닉네임", max_chars=40)
                signup_email = st.text_input("이메일", key="signup_email")
                signup_password = st.text_input("비밀번호 (8자 이상)", type="password", key="signup_password")
                signup_password2 = st.text_input("비밀번호 확인", type="password")
                signup_submit = st.form_submit_button("무료 회원가입", use_container_width=True)
            if signup_submit:
                if not signup_name.strip() or not signup_email.strip():
                    st.error("닉네임과 이메일을 입력해 주세요.")
                elif len(signup_password) < 8:
                    st.error("비밀번호는 8자 이상이어야 합니다.")
                elif signup_password != signup_password2:
                    st.error("비밀번호가 일치하지 않습니다.")
                else:
                    try:
                        created_session = sign_up(auth_client, signup_email.strip(), signup_password, signup_name.strip())
                        if created_session:
                            st.success("회원가입 및 로그인이 완료되었습니다.")
                            st.session_state["menu_page_pending"] = "통합 인텔리전스"
                            st.rerun()
                        else:
                            st.success("가입 요청이 접수되었습니다. 이메일 인증 링크를 확인한 뒤 로그인해 주세요.")
                    except Exception:
                        st.error("회원가입에 실패했습니다. 이미 가입된 이메일인지 또는 입력값을 확인해 주세요.")
        with reset_tab:
            with st.form("reset_form"):
                reset_email = st.text_input("가입한 이메일", key="reset_email")
                reset_submit = st.form_submit_button("재설정 이메일 보내기", use_container_width=True)
            if reset_submit:
                try:
                    send_password_reset(auth_client, reset_email.strip())
                    st.success("비밀번호 재설정 안내 이메일을 확인해 주세요.")
                except Exception:
                    st.error("메일 발송에 실패했습니다. 이메일 주소와 Supabase 설정을 확인해 주세요.")

# 게시판과 공개 안내 메뉴는 비회원 열람을 허용하고, 분석 메뉴는 로그인 후 이용합니다.
public_pages = {
    "커뮤니티 게시판",
    "문의 및 운영정보",
    "이용약관",
    "서비스 안내",
    "투자 학습 가이드",
    "개인정보처리방침",
    "투자위험고지",
}

def _go_to(target_page):
    """Switch navigation safely; never route non-admin users to the admin page."""
    if target_page == "관리자" and not is_admin(user):
        target_page = "서비스 안내"
    st.session_state["menu_page"] = target_page


if auth_client is None:
    st.sidebar.caption("회원 기능은 Supabase 연결 후 활성화됩니다.")
elif user is None and page not in public_pages:
    st.markdown(
        '<div class="hero"><div class="eyebrow">✦ MEMBER ACCESS</div>'
        '<h1>로그인 후 이용할 수 있는 메뉴입니다.</h1>'
        '<p>커뮤니티 게시판과 공개 안내 페이지는 비회원도 열람할 수 있습니다. '
        '시장 분석 및 종목 관련 메뉴는 로그인 후 이용해 주세요.</p></div>',
        unsafe_allow_html=True,
    )
    st.info("화면 상단의 회원 로그인 영역에서 로그인하거나 회원가입해 주세요.")
    st.markdown("#### 로그인 없이 바로 볼 수 있는 페이지")
    gate_cols = st.columns(3)
    with gate_cols[0]:
        st.button("서비스 안내 보기", key="gate_service", on_click=_go_to, args=("서비스 안내",), use_container_width=True)
    with gate_cols[1]:
        st.button("투자 학습 가이드 보기", key="gate_guide", on_click=_go_to, args=("투자 학습 가이드",), use_container_width=True)
    with gate_cols[2]:
        st.button("커뮤니티 게시판 보기", key="gate_board", on_click=_go_to, args=("커뮤니티 게시판",), use_container_width=True)
    st.stop()

if page != "커뮤니티 게시판" and not (page == "서비스 안내" and user is None):
    st.markdown('<div class="hero"><div class="eyebrow">✦ DAILY MARKET INTELLIGENCE</div><h1>시장의 다음 장면을<br>한발 먼저 발견하세요.</h1><p>5·20·60·120일 이동평균, 거래량, RSI, MACD, 거래대금을 종합해 관심 종목을 스크리닝합니다.<br>외국인·기관의 최근 확정 수급을 보조 점수에 제한 반영하며,  점수는 수익을 예측하거나 보장하지 않습니다.</p></div>',unsafe_allow_html=True)

@st.cache_data(ttl=300,show_spinner=False)
def load_ranked(asof,max_symbols,use_demo):
    snap,note=get_market_snapshot(asof=asof,use_demo=use_demo)
    if snap.empty:return pd.DataFrame(),note
    rows=[]
    for _,item in snap.head(max_symbols).iterrows():
        hist=get_history(str(item["ticker"]),asof=asof,use_demo=use_demo)
        if hist is not None and not hist.empty:
            try: rows.append(rank_stocks(item,hist))
            except (ValueError,KeyError,TypeError): pass
    if not rows:return pd.DataFrame(),note
    result=pd.DataFrame(rows).sort_values("score",ascending=False).reset_index(drop=True)
    result.insert(0,"rank",range(1,len(result)+1))
    return result,note

asof=datetime.now(ZoneInfo("Asia/Seoul")).strftime("%Y%m%d")
public_info_pages = {"서비스 안내", "투자 학습 가이드", "개인정보처리방침", "이용약관", "투자위험고지", "문의 및 운영정보"}
if page == "커뮤니티 게시판" or page in public_info_pages:
    ranked, note = pd.DataFrame(), "공개 안내 콘텐츠"
else:
    with st.spinner("시장 데이터를 수집하고 분석하고 있습니다..."):
        ranked,note=load_ranked(asof,count,demo)
    if ranked.empty:
        st.error("분석 데이터를 불러오지 못했습니다. 데모 데이터를 켜거나 데이터 연결을 확인해 주세요.")
        st.error(note)
        st.info("데이터 조회에 실패해도 서비스 안내, 투자 학습 가이드, 개인정보처리방침 등 공개 안내 페이지는 메뉴에서 확인할 수 있습니다.")

# KRX 최근 확정 수급을 보조 점수에 제한적으로 반영합니다(장중 실시간 수급 아님).
if not ranked.empty and not demo:
    try:
        flow_scores = get_investor_flows(tuple(ranked["ticker"].astype(str).tolist()), asof)
        if not flow_scores.empty:
            ranked = ranked.merge(flow_scores, left_on="ticker", right_on="종목코드", how="left")
            def _flow_adjust(row):
                foreign = pd.to_numeric(row.get("외국인 5일 순매수"), errors="coerce")
                institution = pd.to_numeric(row.get("기관 5일 순매수"), errors="coerce")
                if pd.isna(foreign) or pd.isna(institution):
                    return 0.0
                if foreign > 0 and institution > 0:
                    return 2.0
                if foreign < 0 and institution < 0:
                    return -2.0
                if foreign > 0 or institution > 0:
                    return 0.5
                if foreign < 0 or institution < 0:
                    return -0.5
                return 0.0
            ranked["수급 점수 조정"] = ranked.apply(_flow_adjust, axis=1)
            ranked["score"] = (pd.to_numeric(ranked["score"], errors="coerce") + ranked["수급 점수 조정"]).clip(0, 100).round(1)
            ranked = ranked.sort_values("score", ascending=False).reset_index(drop=True)
            ranked["rank"] = range(1, len(ranked) + 1)
    except Exception:
        pass

if not ranked.empty:
    save_recommendations(ranked.head(10))
top=ranked.head(10).copy()

live_quotes = pd.DataFrame()
live_quote_error = ""
if settings["kis_ready"] and not demo and not ranked.empty:
    try:
        # Quote snapshots are fetched for the visible analysis universe and cached for 10 seconds.
        live_quotes = get_live_quotes(tuple(ranked.head(count)["ticker"].astype(str).tolist()))
        if not live_quotes.empty:
            ranked = ranked.merge(live_quotes, on="ticker", how="left")
            top = ranked.head(10).copy()
    except Exception as exc:
        live_quote_error = str(exc)
# Keep the full universe for market-wide calculations, but restrict visible stock rows.
analysis_universe = ranked.copy()

if page == "수급 분석":
    st.subheader("외국인·기관 수급 분석")
    st.caption("KRX 기반 최근 확정 일별 데이터이며 장중 실시간 추정치가 아닙니다.")
    try:
        flow_board = get_investor_flows(tuple(analysis_universe.head(30)["ticker"].astype(str).tolist()), asof)
    except Exception as exc:
        flow_board = pd.DataFrame()
        st.warning("투자자 수급을 조회하지 못했습니다: " + str(exc)[:220])
    c1, c2 = st.columns(2)
    if not flow_board.empty:
        c1.metric("외국인 순매수 · 최근 5거래일", f'{flow_board["외국인 5일 순매수"].sum()/100000000:,.1f}억원')
        c2.metric("기관 순매수 · 최근 5거래일", f'{flow_board["기관 5일 순매수"].sum()/100000000:,.1f}억원')
        st.subheader("최근 20거래일 일별 순매수 추이")
        try:
            flow_history = get_investor_flow_history(tuple(analysis_universe.head(30)["ticker"].astype(str).tolist()), asof)
            if not flow_history.empty:
                chart_data = flow_history.set_index("일자")[["외국인 순매수(억원)", "기관 순매수(억원)"]]
                st.line_chart(chart_data, use_container_width=True)
                st.caption("분석 대상 상위 30개 종목의 일별 순매수 합계입니다. 양수는 순매수, 음수는 순매도를 뜻합니다.")
            else:
                st.info("선그래프를 표시할 수 있는 일별 수급 데이터가 없습니다.")
        except Exception as exc:
            st.warning("수급 추이 그래프를 불러오지 못했습니다: " + str(exc)[:180])
        st.dataframe(flow_board, use_container_width=True, hide_index=True)
    else:
        c1.metric("외국인 순매수", "데이터 없음")
        c2.metric("기관 순매수", "데이터 없음")
        st.warning("KRX에서 조회된 수급 데이터가 없습니다. 장중 실시간 추정 수급은 별도 데이터 공급 계약이 필요합니다.")
    st.caption("종목 랭킹에는 최근 5거래일 외국인·기관 순매수 방향을 최대 ±2점의 보조 점수로 반영합니다. 장중 실시간 추정치가 아니며, 성과 검증 전의 초기 가중치입니다.")

if page != "커뮤니티 게시판" and page not in public_info_pages and not ranked.empty and "rank" in ranked.columns:
    ranked = ranked[pd.to_numeric(ranked["rank"], errors="coerce") <= 10].copy()
top = ranked.head(10).copy()

if page != "커뮤니티 게시판" and page not in public_info_pages:
    if demo:
        st.warning("데모 모드: 표시되는 종목 가격 및 분석 데이터는 가상 데이터입니다. 실제 시장 데이터나 투자 추천이 아닙니다.")
    else:
        st.caption("데이터 기준: " + str(note) + " · 화면 생성: " + datetime.now(ZoneInfo("Asia/Seoul")).strftime("%Y-%m-%d %H:%M:%S KST"))
    if page != "커뮤니티 게시판":
        if not settings["kis_ready"]:
            st.warning("실시간 현재가 미연결: Streamlit Cloud Secrets에 KIS_APP_KEY와 KIS_APP_SECRET을 확인해 주세요.")
        elif live_quotes.empty:
            st.error("한국투자증권 현재가를 가져오지 못했습니다: " + (live_quote_error or "API 응답에 현재가 데이터가 없습니다."))
            st.caption("KIS_ENV가 실전/모의투자 키와 일치하는지, API 신청 및 시세 조회 권한을 확인해 주세요.")
        else:
            st.success(f"한국투자증권 시세 연결 정상 · {len(live_quotes)}개 종목 조회")
            if live_quotes.attrs.get("errors"):
                st.warning("일부 종목 조회 실패: " + " | ".join(live_quotes.attrs["errors"][:3]))
        now_kst = datetime.now(ZoneInfo("Asia/Seoul"))
        if now_kst.weekday() >= 5 or now_kst.hour < 9 or now_kst.hour >= 16:
            st.caption("현재는 정규장 운영 시간이 아닙니다. 표시되는 KIS 가격은 API가 반환하는 마지막 시세이며, 체결 중인 실시간 가격은 아닙니다.")
    
if page=="관리자":
    if not is_admin(user):
        st.error("관리자 권한이 필요합니다.")
        st.stop()
    st.subheader("PICKSTOCK AI 관리자")
    st.success("관리자 인증 완료")
    st.write("관리자 이메일: " + str(user.get("email", "")))
    st.caption("회원 계정 조회·프로필 수정·로그인 정지/해제를 관리합니다. 비밀번호는 조회하거나 표시하지 않습니다.")

    admin_client = get_supabase_admin_client()
    if admin_client is None:
        st.error("회원 관리 기능을 사용하려면 Streamlit Cloud → Settings → Secrets에 SUPABASE_SERVICE_ROLE_KEY를 서버 비밀값으로 추가해야 합니다.")
        st.code('SUPABASE_SERVICE_ROLE_KEY = "Supabase Dashboard → Project Settings → API Keys → service_role (secret)"', language="toml")
        st.warning("이 키는 관리자 서버 기능 전용입니다. 채팅, GitHub 코드, 브라우저 코드에 입력하거나 공개하지 마세요.")
    else:
        st.markdown('#### 개인정보 삭제 기능 자체 테스트')
        st.caption('실제 회원과 분리된 임시 Auth 계정·게시글·댓글을 생성한 뒤 즉시 삭제하고, Supabase에서 삭제 여부를 확인합니다.')
        st.warning('테스트 실행 중에는 임시 계정과 테스트 게시글·댓글이 생성됩니다. 실제 회원 데이터는 대상으로 삼지 않습니다.')
        if st.button('임시 테스트 계정 생성 및 삭제 검증', key='privacy_deletion_self_test', type='secondary'):
            try:
                with st.spinner('임시 테스트 데이터를 생성하고 삭제·검증하고 있습니다...'):
                    test_result = run_privacy_deletion_self_test(admin_client)
                st.success('자체 테스트 통과 — 임시 게시글 ' + str(test_result['posts_deleted']) + '개, 댓글 ' + str(test_result['comments_deleted']) + '개 및 Auth 계정 삭제 확인')
                st.caption('테스트 계정 이메일: ' + test_result['email'])
            except Exception as exc:
                st.error('자체 테스트를 완료하지 못했습니다. Supabase의 Auth·board_posts·board_comments 상태를 확인하세요.')
                st.code(str(exc)[:500])

        try:
            members = list_members(admin_client)
            st.metric("전체 가입 회원", len(members))
            rows = []
            for member in members:
                metadata = getattr(member, "user_metadata", None) or {}
                rows.append({
                    "이메일": getattr(member, "email", "") or "",
                    "닉네임": metadata.get("display_name", ""),
                    "가입일": str(getattr(member, "created_at", "") or ""),
                    "최근 로그인": str(getattr(member, "last_sign_in_at", "") or ""),
                    "이메일 인증": "완료" if getattr(member, "email_confirmed_at", None) else "미인증",
                    "계정 상태": "정지" if getattr(member, "banned_until", None) else "정상",
                    "회원 ID": getattr(member, "id", ""),
                })
            st.dataframe(pd.DataFrame(rows).drop(columns=["회원 ID"]), use_container_width=True, hide_index=True)
            if members:
                options = {
                    f'{getattr(m, "email", "")} · {getattr(m, "id", "")}': m
                    for m in members
                }
                chosen_label = st.selectbox("관리할 회원", list(options.keys()))
                chosen = options[chosen_label]
                chosen_id = getattr(chosen, "id", "")
                chosen_email = getattr(chosen, "email", "") or ""
                chosen_meta = getattr(chosen, "user_metadata", None) or {}
                st.markdown("#### 회원 프로필")
                st.write("선택 회원: " + chosen_email)
                with st.form("admin_member_profile_form"):
                    new_display_name = st.text_input("닉네임", value=chosen_meta.get("display_name", ""))
                    save_profile = st.form_submit_button("닉네임 저장")
                if save_profile:
                    try:
                        update_member_profile(admin_client, chosen_id, new_display_name.strip())
                        st.success("회원 프로필을 수정했습니다.")
                        st.rerun()
                    except Exception:
                        st.error("프로필 수정에 실패했습니다. Supabase 권한과 로그를 확인해 주세요.")
                if chosen_email.strip().lower() == "bluse323@gmail.com":
                    st.info("관리자 본인 계정은 실수로 잠그지 않도록 정지 기능을 비활성화했습니다.")
                else:
                    currently_banned = bool(getattr(chosen, "banned_until", None))
                    if currently_banned:
                        if st.button("회원 로그인 정지 해제", key="admin_unban_member"):
                            try:
                                set_member_ban(admin_client, chosen_id, False)
                                st.success("회원 로그인을 다시 허용했습니다.")
                                st.rerun()
                            except Exception:
                                st.error("정지 해제에 실패했습니다.")
                    else:
                        if st.button("회원 로그인 정지", key="admin_ban_member", type="secondary"):
                            try:
                                set_member_ban(admin_client, chosen_id, True)
                                st.success("회원 로그인을 정지했습니다.")
                                st.rerun()
                            except Exception:
                                st.error("회원 정지에 실패했습니다.")

                st.markdown("#### 회원 및 관련 데이터 영구 삭제")
                if chosen_email.strip().lower() == "bluse323@gmail.com" or chosen_email.strip().lower() == str(user.get("email", "")).strip().lower():
                    st.info("관리자 계정 및 현재 로그인한 계정은 삭제할 수 없습니다.")
                else:
                    st.warning("주의: 삭제는 되돌릴 수 없습니다. 선택 회원이 작성한 게시글과 댓글을 삭제한 뒤 Supabase Auth 계정을 삭제합니다. 삭제된 게시글에 다른 회원의 댓글이 연결되어 있어 게시글 삭제가 거부되면 계정 삭제는 진행되지 않으며, 먼저 데이터 관계를 확인해야 합니다.")
                    try:
                        deletion_summary = get_member_data_summary(admin_client, chosen_id)
                        st.write(
                            f"삭제 예정 데이터 — 게시글: **{deletion_summary['posts']}개**, "
                            f"본인 댓글: **{deletion_summary['comments']}개**, "
                            f"게시글에 연결된 다른 회원 댓글: **{deletion_summary['other_comments_on_posts']}개**"
                        )
                        if deletion_summary["other_comments_on_posts"]:
                            st.warning("선택 회원의 게시글에 다른 회원의 댓글이 연결되어 있습니다. 제3자 댓글 보호를 위해 자동 삭제가 차단됩니다. 먼저 게시글·댓글 관계를 수동 검토해야 합니다.")
                        typed_email = st.text_input(
                            "실행 확인을 위해 선택 회원 이메일을 그대로 입력하세요.",
                            key="privacy_delete_email_" + str(chosen_id),
                            placeholder=chosen_email
                        )
                        confirm_delete = st.checkbox(
                            "게시글·댓글 및 Supabase Auth 계정의 영구 삭제를 확인했습니다.",
                            key="privacy_delete_confirm_" + str(chosen_id)
                        )
                        can_delete = (
                            typed_email.strip().lower() == chosen_email.strip().lower()
                            and confirm_delete
                        )
                        if st.button(
                            "관련 데이터와 회원 계정 영구 삭제",
                            key="admin_delete_member_and_data",
                            type="primary",
                            disabled=not can_delete
                        ):
                            try:
                                result = delete_member_and_data(admin_client, chosen_id)
                                st.success(
                                    "삭제 처리 완료 — 게시글 "
                                    f"{result['posts']}개, 댓글 {result['comments']}개 및 회원 계정을 삭제했습니다."
                                )
                                st.rerun()
                            except Exception as exc:
                                st.error(
                                    "삭제 작업이 완료되지 않았습니다. 일부 데이터가 이미 삭제되었을 수 있습니다. "
                                    "Supabase의 게시글·댓글 관계와 Auth 계정 상태를 확인한 뒤 재처리하세요. "
                                    + str(exc)[:240]
                                )
                    except Exception as exc:
                        st.error("삭제 대상 데이터를 조회하지 못해 삭제를 중단했습니다: " + str(exc)[:240])
            else:
                st.info("아직 가입한 회원이 없습니다.")
        except Exception:
            st.error("회원 목록을 불러오지 못했습니다. service_role 키가 정확한지, Supabase Auth API 접근이 가능한지 확인해 주세요.")
elif page=="통합 인텔리전스":
    st.subheader("KRX × 삼프로TV × 미국주식 통합 인텔리전스")
    st.caption("시장 수치는 KRX 일별 데이터 기반이며, 콘텐츠 피드는 공개적으로 접근 가능한 자료만 표시합니다.")
    left, middle, right = st.columns(3)
    left.metric("분석 대상", f"{len(analysis_universe):,}개 종목")
    middle.metric("상승 종목 비중", f"{analysis_universe.change_pct.gt(0).mean()*100:.1f}%")
    right.metric("평균 등락률", f"{analysis_universe.change_pct.mean():+.1f}%")
    st.markdown("#### KRX 시장 데이터")
    st.caption(str(note) + " · 화면 분석 시각 " + datetime.now(ZoneInfo("Asia/Seoul")).strftime("%Y-%m-%d %H:%M:%S KST"))
    market_view = ranked.head(10)[["rank","name","ticker","market","close","change_pct","volume","score","signal","reason"]].copy()
    if not demo and not live_quotes.empty:
        market_view = market_view.merge(
            live_quotes[["ticker","live_price","live_change","live_change_pct","live_volume","live_trade_time"]],
            on="ticker", how="left"
        )
        st.success("한국투자증권 현재가 조회 성공 · REST 시세 스냅샷")
        if live_quotes.attrs.get("errors"):
            st.warning("일부 종목 조회 실패: " + " | ".join(live_quotes.attrs["errors"][:3]))
        display = market_view.rename(columns={
            "rank":"순위","name":"종목","ticker":"종목코드","market":"시장",
            "live_price":"현재가","live_change":"전일 대비","live_change_pct":"등락률(%)",
            "live_volume":"당일 거래량","live_trade_time":"체결시각",
            "close":"KRX 종가","change_pct":"KRX 등락률(%)",
            "score":"AI 점수","signal":"신호","reason":"기술적 분석 근거"
        })
        st.dataframe(
            mts_style(display[["순위","종목","종목코드","시장","현재가","전일 대비","등락률(%)","당일 거래량","체결시각","KRX 종가","AI 점수","신호","기술적 분석 근거"]],
                      "등락률(%)", ["현재가","전일 대비"]),
            use_container_width=True, hide_index=True
        )
    else:
        if demo:
            st.warning("데모 모드에서는 실제 시세를 표시하지 않습니다. 현재 데이터는 가상 데이터입니다.")
        elif live_quote_error:
            st.error("실시간 현재가 조회 실패: " + live_quote_error)
            st.info("KIS_APP_KEY / KIS_APP_SECRET, 실전·모의 URL, API 사용 신청 및 호출 권한을 확인해 주세요.")
        else:
            st.info("현재가 조회 결과가 없습니다. KIS API 설정과 장 운영 상태를 확인해 주세요.")
        display = market_view.rename(columns={
            "rank":"순위","name":"종목","ticker":"종목코드","market":"시장",
            "close":"KRX 종가","change_pct":"등락률(%)","volume":"거래량",
            "score":"AI 점수","signal":"신호","reason":"기술적 분석 근거"
        })
        st.dataframe(
            mts_style(display, "등락률(%)", ["KRX 종가"]),
            use_container_width=True, hide_index=True
        )
    st.caption("한국투자증권 REST 조회는 호출 시점의 현재가 스냅샷입니다. MTS 실시간 체결 스트리밍과 동일한 초단위 보장은 웹소켓 연결이 필요합니다.")
    st.markdown("#### 공개 콘텐츠 모니터링")
    with st.spinner("공개 콘텐츠 피드를 확인하고 있습니다..."):
        items, source_status, collected_at = load_public_research()
    for status in source_status:
        if "실패" in status:
            st.warning(status)
        elif "미설정" in status:
            st.info(status)
        else:
            st.success(status)
    if items:
        for item in items:
            with st.expander("[" + item["출처"] + "] " + item["제목"]):
                if item["게시 시각"]:
                    st.caption("게시 시각: " + item["게시 시각"])
                if item["요약"]:
                    st.write(item["요약"])
                st.markdown("[원문 열기](" + item["링크"] + ")")
    else:
        st.info("현재 표시할 공개 콘텐츠가 없습니다. 피드 연결 상태와 공개 여부를 확인해 주세요.")
    st.caption("피드 수집 확인 시각(UTC): " + collected_at)
    st.warning("콘텐츠 제목·요약은 투자 의견의 사실성을 보증하지 않습니다. 영상 전체 분석 및 삼프로TV 로그인/유료 자료는 이 공개 피드 기능에 포함되지 않습니다.")
elif page=="오늘의 추천주 TOP 3":
    st.subheader("오늘의 추천주 TOP 3")
    now_kst = datetime.now(ZoneInfo("Asia/Seoul"))
    today_label = now_kst.strftime("%Y년 %m월 %d일")
    st.caption(today_label + " · 분석 화면 생성 시각 " + now_kst.strftime("%H:%M:%S KST"))
    st.info("08:30 장전 후보는 전일 종가와 공개 시장자료를 중심으로, 14:00 장중 후보는 당일 시세 확인을 전제로 보는 메뉴입니다. 현재 앱은 접속 시점에 분석하므로 과거 시각의 추천 결과를 소급 재현하거나 자동으로 저장·발송하지 않습니다.")

    slot = st.radio(
        "추천 시간대",
        ["08:30 장전 추천", "14:00 장중 추천"],
        horizontal=True,
        index=0 if now_kst.hour < 11 else 1,
        key="daily_pick_slot",
    )
    if slot.startswith("08:30"):
        st.markdown("#### 장전 전략 · 전일 데이터 기반")
        st.write("전일 국내시장 기술적 흐름과 거래량·거래대금 지표를 기준으로 장 시작 전 관찰할 후보를 추립니다.")
        price_label = "전일 기준가"
    else:
        st.markdown("#### 장중 전략 · 당일 시세 확인")
        st.write("당일 KIS 현재가가 연결되면 현재가와 등락률을 함께 표시합니다. KIS 연결 실패 시 기준 종가를 대신 표시합니다.")
        price_label = "현재가 / 기준 종가"

    picks = ranked.head(3).copy()
    if picks.empty:
        st.warning("추천 후보를 계산할 수 없습니다. 시장 데이터 연결을 확인해 주세요.")
    else:
        if not demo and not live_quotes.empty:
            picks = picks.merge(
                live_quotes[["ticker", "live_price", "live_change_pct"]],
                on="ticker", how="left"
            )
        st.caption("추천 기준: 5·20·60·120일 이동평균(25점) · 거래량(15점) · RSI(10점) · MACD(15점) · 거래대금(5점)을 100점으로 환산한 기술적 스크리닝")
        st.info("외국인·기관 순매수와 기준금리·물가·PMI 데이터는 현재 앱에 검증 가능한 종목별/시점별 원천 데이터가 연결되어 있지 않아 점수에서 제외했습니다. 해당 항목을 임의의 값으로 채우지 않습니다.")
        cards = st.columns(3)
        for idx, (_, item) in enumerate(picks.iterrows()):
            with cards[idx % 3]:
                rank_no = int(item["rank"])
                st.markdown(f"### {rank_no}위. {item['name']}")
                st.caption(str(item["ticker"]) + " · " + str(item["market"]))
                live_price = item.get("live_price", float("nan"))
                has_live = pd.notna(live_price) and float(live_price) > 0
                shown_price = float(live_price) if has_live else float(item["close"])
                shown_change = item.get("live_change_pct", float("nan")) if has_live else item.get("change_pct", 0)
                st.metric(price_label, f"{shown_price:,.0f}원", f"{float(shown_change):+.2f}%")
                st.metric("AI 스크리닝 점수", f"{float(item['score']):.1f}점", str(item["signal"]))
                st.write("**선정 근거**")
                st.write(str(item["reason"]))
                st.caption(
                    f"이평: {item.get('ma_alignment', '확인 불가')} · "
                    f"거래량 {float(item['volume_ratio']):.2f}배 · "
                    f"RSI {float(item['rsi_value']):.1f} · "
                    f"{item.get('macd_signal', 'MACD 확인 불가')}"
                )
                st.caption(f"거래대금 {float(item['trading_value']) / 100000000:,.1f}억원 · 수급/거시 점수 미반영")
        st.divider()
        st.markdown("#### 추천에 반영된 자료")
        st.write("- 국내 종목·일봉: " + str(note))
        st.write("- 한국투자증권: " + ("현재가 스냅샷 연결" if not live_quotes.empty else "현재가 미연결 또는 데모 모드"))
        st.write("- 에디 미국주식 채널: 통합 인텔리전스의 공개 YouTube RSS 제목·요약 참고")
        st.write("- KOSPI LAB 및 야간선물: 공식 API·허가된 데이터 연동이 확인되지 않아 현재 점수에 직접 반영하지 않음")
        st.warning("이 TOP 3는 기술적 지표 기반 관심 후보이며 매수 권유가 아닙니다. RSI 70 이상은 과열 가능성으로 감점합니다. 외국인·기관 수급과 거시경제 항목은 미반영이며, KIS 현재가가 연결되지 않으면 기준 종가를 표시합니다. 손절가·목표가를 임의로 산출하지 않습니다.")
elif page=="커뮤니티 게시판":
    st.markdown("""
    <div class="board-hero">
      <div class="board-kicker">PICKSTOCK AI · INVESTOR COMMUNITY</div>
      <h1>투자자의 생각이 모이는 곳</h1>
      <p>시장 흐름을 나누고, 종목을 토론하고, AI 분석을 함께 검증하세요.</p>
    </div>
    """, unsafe_allow_html=True)
    if auth_client is None:
        st.warning("게시판을 사용하려면 Supabase 연결이 필요합니다. Streamlit Cloud Secrets에 SUPABASE_URL과 SUPABASE_ANON_KEY를 등록해 주세요.")
        st.stop()

    board_client = auth_client
    is_member = bool(user and user.get("id"))
    is_board_admin = is_admin(user)
    try:
        posts = list_posts(board_client, "전체", "", limit=200)
    except Exception as exc:
        st.error("게시글을 불러오지 못했습니다. Supabase 테이블 권한과 RLS 설정을 확인해 주세요.")
        st.code(str(exc)[:500])
        st.stop()

    total_posts = len(posts)
    total_categories = len(CATEGORIES)
    active_posts = sum(1 for p in posts if p.get("category") in CATEGORIES)
    latest_time = str(posts[0].get("created_at") or "")[:16].replace("T", " ") if posts else "-"
    metric_cols = st.columns(4)
    metric_cols[0].metric("전체 게시글", f"{total_posts:,}건")
    metric_cols[1].metric("게시판", f"{total_categories}개")
    metric_cols[2].metric("최근 등록", latest_time.split(" ")[0] if latest_time != "-" else "-")
    metric_cols[3].metric("참여 권한", "회원 작성" if is_member else "읽기 전용")

    top_left, top_right = st.columns([3, 1])
    with top_left:
        board_keyword = st.text_input("게시글 검색", placeholder="제목에서 종목명 또는 키워드 검색", key="board_keyword_all")
    with top_right:
        st.write("")
        st.write("")
        if is_member:
            write_label = "✍️ 글쓰기"
        else:
            write_label = "🔒 로그인 후 글쓰기"
            st.caption("비회원은 읽기만 가능합니다.")

    if is_member:
        with st.expander("✍️ 새 게시글 작성", expanded=False):
            allowed_categories = CATEGORIES if is_board_admin else [x for x in CATEGORIES if x != "공지사항"]
            with st.form("board_create_post_form", clear_on_submit=True):
                new_category = st.selectbox("게시판", allowed_categories)
                new_title = st.text_input("제목", max_chars=120)
                stock_col1, stock_col2 = st.columns(2)
                with stock_col1:
                    new_stock_name = st.text_input("종목명 (선택)", max_chars=60)
                with stock_col2:
                    new_ticker = st.text_input("종목코드 (선택)", max_chars=12, placeholder="예: 005930")
                new_content = st.text_area("내용", height=180, max_chars=10000)
                submit_post = st.form_submit_button("게시글 등록", use_container_width=True)
            if submit_post:
                try:
                    create_post(board_client, user, new_category, new_title, new_content, new_ticker, new_stock_name)
                    st.success("게시글을 등록했습니다.")
                    st.rerun()
                except Exception as exc:
                    st.error("게시글 등록 실패: " + str(exc)[:240])

    if not is_member:
        st.info("게시글과 댓글은 누구나 볼 수 있습니다. 글쓰기와 댓글 참여는 로그인 회원에게 제공됩니다. 왼쪽 회원 서비스에서 로그인하거나 가입해 주세요.")

    filtered_posts = posts
    if board_keyword.strip():
        q = board_keyword.strip().lower()
        filtered_posts = [p for p in posts if q in str(p.get("title", "")).lower() or q in str(p.get("stock_name", "")).lower() or q in str(p.get("ticker", "")).lower() or q in str(p.get("content", "")).lower()]

    st.markdown("### 전체 게시판")
    st.caption("6개 게시판의 최신 글을 분류별로 모두 표시합니다. 게시판을 접거나 펼쳐 글을 확인할 수 있습니다.")
    for category in CATEGORIES:
        category_posts = [p for p in filtered_posts if p.get("category") == category]
        st.markdown(f"#### {category}  ·  {len(category_posts)}건")
        if not category_posts:
            st.caption("아직 등록된 게시글이 없습니다." if not board_keyword.strip() else "검색 결과가 없습니다.")
            st.divider()
            continue
        for post in category_posts:
            post_id = post.get("id")
            created = str(post.get("created_at") or "")[:16].replace("T", " ")
            stock = str(post.get("stock_name") or "")
            ticker = str(post.get("ticker") or "")
            stock_label = f"{stock} ({ticker})" if stock and ticker else (stock or ticker)
            title_label = str(post.get("title", "제목 없음"))
            with st.expander(title_label + (f"  ·  {stock_label}" if stock_label else "") + f"  ·  {created}", expanded=False):
                meta_cols = st.columns([3, 2, 2])
                meta_cols[0].caption("작성자")
                meta_cols[0].write(str(post.get("author_name", "회원")))
                meta_cols[1].caption("종목")
                meta_cols[1].write(stock_label or "-")
                meta_cols[2].caption("등록일")
                meta_cols[2].write(created)
                st.write(str(post.get("content", "")))
                if is_board_admin:
                    admin_board_client = get_supabase_admin_client()
                    if st.button("관리자: 게시글 삭제", key=f"board_delete_post_{post_id}", type="secondary"):
                        try:
                            delete_post(admin_board_client, post_id)
                            st.success("게시글을 삭제했습니다.")
                            st.rerun()
                        except Exception as exc:
                            st.error("게시글 삭제 실패: " + str(exc)[:200])
                st.markdown("**댓글**")
                try:
                    comments = list_comments(board_client, post_id)
                except Exception as exc:
                    comments = []
                    st.warning("댓글을 불러오지 못했습니다: " + str(exc)[:160])
                if not comments:
                    st.caption("아직 댓글이 없습니다.")
                for comment in comments:
                    c1, c2 = st.columns([8, 1])
                    with c1:
                        st.markdown("**" + str(comment.get("author_name", "회원")) + "**  ·  " + str(comment.get("created_at", ""))[:16].replace("T", " "))
                        st.write(str(comment.get("content", "")))
                    with c2:
                        if is_board_admin and st.button("삭제", key=f"board_delete_comment_{comment['id']}"):
                            try:
                                delete_comment(get_supabase_admin_client(), comment["id"])
                                st.rerun()
                            except Exception as exc:
                                st.error("댓글 삭제 실패: " + str(exc)[:160])
                if is_member:
                    with st.form(f"board_comment_form_{post_id}", clear_on_submit=True):
                        comment_text = st.text_area("댓글 작성", max_chars=2000, height=80, key=f"board_comment_text_{post_id}")
                        submit_comment = st.form_submit_button("댓글 등록")
                    if submit_comment:
                        try:
                            create_comment(board_client, user, post_id, comment_text)
                            st.success("댓글을 등록했습니다.")
                            st.rerun()
                        except Exception as exc:
                            st.error("댓글 등록 실패: " + str(exc)[:200])
                else:
                    st.caption("댓글을 작성하려면 로그인해 주세요.")
        st.divider()

elif page=="오늘의 발견":
    a,b,c,d=st.columns(4)
    a.metric("분석 종목",str(len(analysis_universe))+"개")
    b.metric("표시 후보",str(len(top))+"개")
    c.metric("TOP 10 평균 점수",f"{top.score.mean():.1f}점")
    d.metric("상승 종목 비중",f"{analysis_universe.change_pct.gt(0).mean()*100:.0f}%")
    st.subheader("오늘의 AI 발견 TOP 10")
    if "live_price" in top.columns and top["live_price"].notna().any():
        display=top[["rank","name","ticker","market","live_price","live_change_pct","score","signal","reason"]].rename(columns={"rank":"순위","name":"종목","ticker":"코드","market":"시장","live_price":"현재가","live_change_pct":"등락률(%)","score":"AI 점수","signal":"신호","reason":"분석 근거"})
        st.dataframe(mts_style(display,"등락률(%)",["현재가"]),use_container_width=True,hide_index=True)
    else:
        display=top[["rank","name","ticker","market","score","signal","change_pct","reason"]].rename(columns={"rank":"순위","name":"종목","ticker":"코드","market":"시장","score":"AI 점수","signal":"신호","change_pct":"등락률(%)","reason":"분석 근거"})
        st.dataframe(mts_style(display,"등락률(%)",[]),use_container_width=True,hide_index=True)
    st.subheader("관심 점수 분포 · 4~10위")
    visible_chart = top.copy()
    visible_chart["_rank_num"] = pd.to_numeric(visible_chart["rank"], errors="coerce")
    visible_chart = visible_chart[visible_chart["_rank_num"].between(4, 10)].sort_values("_rank_num", ascending=True).copy()
    if not visible_chart.empty:
        # Use an explicit categorical sort so chart rendering cannot reorder bars alphabetically.
        visible_chart["_rank_label"] = visible_chart.apply(
            lambda row: f'{int(row["_rank_num"])}위 {row["name"]}', axis=1
        )
        rank_order = visible_chart["_rank_label"].tolist()
        chart = alt.Chart(visible_chart).mark_bar().encode(
            x=alt.X("_rank_label:N", sort=rank_order, title="순위 · 종목"),
            y=alt.Y("score:Q", title="AI 점수"),
            tooltip=[
                alt.Tooltip("_rank_num:Q", title="순위", format=".0f"),
                alt.Tooltip("name:N", title="종목"),
                alt.Tooltip("score:Q", title="AI 점수", format=".1f"),
            ],
        ).properties(height=340)
        st.altair_chart(chart, use_container_width=True)
        first=visible_chart.iloc[0]
        share="PICKSTOCK AI 오늘의 발견\n"+str(first["name"])+" ("+str(first["ticker"])+")\nAI 스크리닝 점수 "+str(round(first["score"],1))+"/100 · "+str(first["signal"])+"\n기술적 지표 기반 참고 정보이며 투자 권유가 아닙니다."
        st.text_area("SNS 공유 문구",share,height=110)
    else:
        st.info("현재 표시할 4~10위 종목이 없습니다.")
elif page=="AI 종목 랭킹":
    q=st.text_input("종목명 또는 종목코드 검색")
    market=st.selectbox("시장",["전체","KOSPI","KOSDAQ"])
    view=ranked.head(10).copy()
    if q:view=view[view.name.astype(str).str.contains(q,case=False)|view.ticker.astype(str).str.contains(q)]
    if market!="전체":view=view[view.market==market]
    if "live_price" in view.columns and view["live_price"].notna().any():
        show = view[["rank","name","ticker","market","live_price","live_change_pct","score","signal","reason"]].rename(columns={"rank":"순위","name":"종목","ticker":"종목코드","market":"시장","live_price":"현재가","live_change_pct":"등락률(%)","score":"AI 점수","signal":"신호","reason":"분석 근거"})
        st.dataframe(mts_style(show,"등락률(%)",["현재가"]),use_container_width=True,hide_index=True)
    else:
        show = view[["rank","name","ticker","market","score","signal","change_pct","close","volume","reason"]].rename(columns={"rank":"순위","name":"종목","ticker":"종목코드","market":"시장","score":"AI 점수","signal":"신호","change_pct":"등락률(%)","close":"KRX 종가","volume":"거래량","reason":"분석 근거"})
        st.dataframe(mts_style(show,"등락률(%)",["KRX 종가"]),use_container_width=True,hide_index=True)
elif page=="종목 딥다이브":
    options={str(r["name"])+" ("+str(r["ticker"])+")":r for _,r in ranked[ranked["rank"] >= 4].head(7).iterrows()}
    selected=st.selectbox("분석 종목",list(options))
    r=options[selected]
    hist=get_history(r["ticker"],asof=asof,use_demo=demo).copy()
    hist["ma5"]=hist.close.rolling(5).mean()
    hist["ma20"]=hist.close.rolling(20).mean()
    x,y,z=st.columns(3)
    x.metric("AI 스크리닝 점수",f'{r["score"]:.1f}/100',r["signal"])
    current_price = r.get("live_price") if pd.notna(r.get("live_price", float("nan"))) else r["close"]
    current_change = r.get("live_change_pct") if pd.notna(r.get("live_change_pct", float("nan"))) else r["change_pct"]
    price_color = "#ff5252" if float(current_change) > 0 else ("#4f9bff" if float(current_change) < 0 else "#c5ccd6")
    y.markdown(f'<div style="padding:12px 4px"><div style="font-size:13px;color:#aab8cc">현재가 · {"한국투자증권" if pd.notna(r.get("live_price", float("nan"))) else "KRX 종가"}</div><div style="font-size:25px;font-weight:800;color:{price_color}">{float(current_price):,.0f}원</div><div style="font-weight:700;color:{price_color}">{float(current_change):+.2f}%</div></div>',unsafe_allow_html=True)
    z.metric("거래량 배수",f'{r["volume_ratio"]:.2f}x')
    st.line_chart(hist.set_index("date")[["close","ma5","ma20"]].tail(90))
    parts=pd.DataFrame({"분석 항목":["거래량","추세","RSI","MACD","거래대금"],"점수":[r["volume_score"],r["trend_score"],r["rsi_score"],r["macd_score"],r["value_score"]]})
    st.bar_chart(parts.set_index("분석 항목"))
    st.info(r["reason"])
elif page=="추천 성과":
    perf=load_latest_recommendations(limit=300)
    if perf.empty:st.info("아직 기록된 분석 결과가 없습니다.")
    else:
        if "rank" in perf.columns:
            perf = perf[pd.to_numeric(perf["rank"], errors="coerce") <= 10]
        st.dataframe(mts_style(perf.head(10).rename(columns={"rank":"순위"}), "등락률(%)" if "등락률(%)" in perf.columns else "change_pct"),use_container_width=True,hide_index=True)
    st.caption("현재는 추천 시점 기록만 저장합니다. 실제 누적 수익률 및 벤치마크 대비 성과 검증은 구현되어 있지 않습니다.")
elif page == "서비스 안내":
    if user is None:
        st.markdown("""
        <div class="board-hero">
          <div class="board-kicker">PICKSTOCK AI · PUBLIC GUIDE</div>
          <h1>회원가입 없이 바로 읽는 한국 주식 인텔리전스</h1>
          <p>PICKSTOCK AI는 KOSPI·KOSDAQ 공개 시세 데이터로 이동평균·거래량·RSI·MACD·거래대금을 계산해 종목의 가격 흐름을 비교하는 정보 제공 서비스입니다. 아래 서비스 소개와 투자 학습 가이드, 커뮤니티 게시판은 로그인 없이 바로 열람할 수 있습니다.</p>
        </div>
        """, unsafe_allow_html=True)
    st.subheader("PICKSTOCK AI | 서비스 소개와 분석 방법")
    st.write("PICKSTOCK AI는 국내 주식시장에 관심이 있는 이용자가 공개 시장 데이터와 기술적 분석의 기초를 이해하고 종목별 가격 흐름을 비교하도록 만든 정보 제공 서비스입니다.")
    st.markdown("""
    ### 제공 기능
    - **시장 스크리닝:** KOSPI·KOSDAQ의 일별 가격 데이터를 바탕으로 기술적 조건을 비교합니다.
    - **지표 해설:** 이동평균선, 거래량, RSI, MACD, 거래대금의 의미와 한계를 설명합니다.
    - **종목별 분석:** 종목 딥다이브에서 가격 흐름과 계산된 지표를 살펴볼 수 있습니다.
    - **커뮤니티:** 이용자가 시장 의견과 질문을 공유합니다. 게시물은 작성자 개인의 의견입니다.
    
    ### 점수 산정 기준
    현재 기술적 점수는 이동평균 추세 20점, 거래량 20점, RSI 15점, MACD 15점, 거래대금 5점으로 구성된 원점수 최대 75점을 100점 기준으로 환산합니다. 외국인·기관 수급은 최근 5거래일 확정 순매수 방향을 최대 ±2점 보조 점수로 제한 반영하며, 금리·물가·PMI는 검증된 시점별 데이터 연결이 없어 점수에서 제외합니다. 누락된 데이터를 임의 추정하지 않습니다. 배점과 계산식은 아래 '지표 해설'에 그대로 공개합니다.
    
    ### 데이터 해석 원칙
    데이터 공급원, 거래일, 장중 여부, 수정주가 반영 여부에 따라 값이 달라질 수 있습니다. 장 종료 후 일봉 지표와 장중 현재가 스냅샷은 서로 다른 기준일 수 있습니다. 종목 비교 시 동일 기간과 동일 데이터 기준인지 확인하세요.
    
    ### 운영 원칙
    데이터 출처와 점수에 포함하지 않은 항목을 공개하고, 기술적 지표의 후행성 및 오신호 가능성도 함께 설명합니다. 데모 모드에서는 가상 예시 데이터임을 표시합니다. 게시판의 광고성·도배성·불법 콘텐츠는 운영 정책에 따라 관리합니다.
    """)
    st.info("처음 방문하셨다면 '투자 학습 가이드'와 '투자위험고지'를 함께 읽어보세요.")
    st.markdown("## 지표 해설: 스크리닝 점수는 이렇게 계산됩니다")
    st.markdown("""
    이 절은 PICKSTOCK AI 화면에 표시되는 이동평균선, 거래량, RSI, MACD, 외국인·기관 수급, 거래대금이 무엇을 뜻하고 어떻게 계산되며 어떤 한계가 있는지 정리한 공개 안내입니다. 특정 종목의 매수·매도를 권하는 내용이 아니라 지표를 스스로 읽기 위한 교육 자료입니다.

    ### 1. 이동평균선 — 추세를 재는 기준선
    이동평균선은 일정 기간의 종가를 평균한 값입니다. 하루하루의 등락을 걷어내고 가격이 어느 방향으로 흘러왔는지 보기 위해 씁니다.

    - **5일 이동평균** = 최근 5거래일 종가의 합계 ÷ 5 (약 1주일의 흐름)
    - **20일 이동평균** = 최근 20거래일 종가의 합계 ÷ 20 (약 한 달의 흐름)
    - 60일·120일 이동평균은 분기·반기 단위의 더 긴 흐름을 볼 때 사용합니다.

    해석의 기본은 가격과 선의 위치입니다. 현재 가격이 20일선 위에 있다는 것은 최근 한 달 평균 종가보다 비싼 값에 거래되고 있다는 뜻이고, 5일선이 20일선보다 위에 있고 가격이 그 위에 있는 배열(정배열)은 단기 흐름이 중기 흐름보다 강하다는 뜻입니다. 반대로 가격이 20일선 아래이고 5일선이 20일선 아래에 있는 배열은 약세 흐름으로 읽습니다.

    한계도 분명합니다. 이동평균은 이미 지나간 가격의 평균이므로 **후행 지표**입니다. 가격이 크게 오른 뒤에야 정배열이 만들어지기도 하고, 횡보 구간에서는 가격이 선을 위아래로 자주 넘나들어 신호가 반복됩니다. 그래서 이 서비스는 이동평균만으로 판단하지 않고 거래량·RSI·MACD를 함께 계산합니다.

    **이 서비스의 배점:** 종가 > 5일선 > 20일선(정배열) 20점 · 종가가 20일선 위 12점 · 그 밖 5점 (최대 20점)

    ### 2. 거래량과 거래량 비율 — 움직임의 크기
    거래량은 하루 동안 체결된 주식 수입니다. 이 서비스는 오늘 거래량을 최근 20거래일 평균 거래량과 비교한 **거래량 비율**을 씁니다.

    - 거래량 비율 = 오늘 거래량 ÷ 최근 20거래일 평균 거래량
    - 1.0배는 평소와 같은 수준, 2.0배는 평소의 두 배가 거래된 상태입니다.

    거래량이 늘었다는 것은 그 가격대에서 사려는 사람과 팔려는 사람이 모두 늘었다는 뜻입니다. 상승을 보장하는 신호가 아니며, 같은 거래량이라도 공시·실적 발표·테마 편입 같은 사건이 있었는지에 따라 의미가 달라집니다. 하루짜리 급증은 다음 날 되돌려지는 경우도 많습니다.

    **이 서비스의 배점:** (거래량 비율 − 0.7) × 12, 0~20점 범위 (평소의 약 2.4배 이상이면 20점)

    ### 3. RSI(상대강도지수) — 과열과 침체의 정도
    RSI는 최근 상승폭과 하락폭의 상대적 크기를 0~100 사이 값으로 나타낸 모멘텀 지표입니다. 1970년대 J. 웰스 와일더가 제안한 계산식이 널리 쓰입니다.

    - RS = 최근 14거래일의 평균 상승폭 ÷ 평균 하락폭
    - RSI = 100 − 100 ÷ (1 + RS)

    값이 클수록 최근 상승이 하락보다 우세했다는 뜻입니다. 통상 70 이상을 과매수, 30 이하를 과매도 참고 구간으로 부르지만 고정된 매매 규칙은 아닙니다. 강한 상승 추세에서는 70 위에 오래 머물고, 약세 추세에서는 30 아래에 머물 수 있기 때문입니다.

    **계산 예시:** 최근 14거래일 평균 상승폭이 2%, 평균 하락폭이 1%라면 RS = 2이고 RSI = 100 − 100 ÷ 3 ≈ 66.7이 됩니다. 상승 우위가 있지만 과열 구간(70)에는 아직 들지 않은 상태로 읽을 수 있습니다.

    **이 서비스의 배점:** RSI 50~68 구간 15점(과열 없이 상승 흐름) · 42~50 또는 68~75 구간 9점 · 그 밖(42 미만 또는 75 초과) 3점. 이미 크게 오른 종목을 뒤늦게 추격하는 위험을 줄이기 위해 과열 구간의 점수를 낮게 둡니다.

    한계는 기간과 데이터입니다. 14일 대신 9일·21일을 쓰면 값이 달라지고, 하루의 급등락이 평균을 크게 흔듭니다. RSI 단독으로는 추세의 방향까지 알 수 없습니다.

    ### 4. MACD — 추세 전환의 모멘텀
    MACD는 단기 지수이동평균과 장기 지수이동평균의 차이로 추세의 힘이 커지는지 줄어드는지를 봅니다. 지수이동평균(EMA)은 단순 평균과 달리 최근 값에 더 큰 가중치를 주어 최근 변화에 빠르게 반응합니다.

    - MACD선 = 12일 EMA − 26일 EMA
    - 시그널선 = MACD선의 9일 EMA
    - 히스토그램 = MACD선 − 시그널선

    MACD선이 시그널선을 아래에서 위로 넘으면 골든크로스, 위에서 아래로 넘으면 데드크로스라고 부릅니다. 히스토그램이 커지는 구간은 상승 모멘텀이 강해지는 구간, 작아지는 구간은 약해지는 구간으로 참고합니다. 다만 MACD 역시 이동평균에서 출발하므로 후행적이고, 횡보장에서는 짧은 교차가 반복되어 신호의 신뢰도가 떨어집니다.

    **이 서비스의 배점:** 골든크로스 발생 15점 · MACD선이 시그널선 위를 유지 11점 · 그 외 4점

    ### 5. 외국인·기관 순매수 — 수급의 방향
    순매수는 매수 금액에서 매도 금액을 뺀 값입니다. 양수면 순매수(산 금액이 판 금액보다 많음), 음수면 순매도입니다. 이 서비스는 KRX 정보데이터시스템의 **최근 5거래일 확정 일별 순매수**를 종목별로 합산해 사용하며, 장중 실시간 추정 수급은 제공하지 않습니다.

    **보조 점수 반영:** 외국인과 기관이 모두 순매수면 +2점, 모두 순매도면 −2점, 한쪽만 순매수면 +0.5점, 한쪽만 순매도면 −0.5점을 100점 환산 점수에 가감하고 0~100 범위로 제한합니다. 순위를 크게 바꾸지 않는 참고 요소로만 두고, 기술적 지표가 만든 점수가 중심입니다.

    해석할 때 알아야 할 점이 있습니다. 기관에는 금융투자, 연기금, 보험, 투자신탁 등 성격이 다른 주체가 함께 들어갑니다. ETF 설정·환매, 프로그램 매매, 선물·옵션 만기, 지수 편입·편출에 따른 기계적 매매도 순매수 숫자에 섞입니다. 그래서 순매수는 '누가 왜 샀는지'가 아니라 '최근 닷새 동안 순매수 금액이 어느 방향이었는지'만 보여줍니다.

    ### 6. 거래대금 — 유동성의 크기
    거래대금은 거래량에 가격을 반영한 금액, 즉 하루 동안 실제로 오간 돈의 규모입니다. 거래대금이 작은 종목은 원하는 가격과 수량에 체결되기 어렵고, 호가 간격이 넓어 체결 가격이 불리해질 수 있습니다.

    **이 서비스의 배점:** 거래대금 40억원당 1점, 200억원 이상이면 5점(상한)

    ### 7. 점수 계산 방식과 신호 구간
    | 항목 | 최대 배점 | 계산 기준 |
    | --- | --- | --- |
    | 이동평균 추세 | 20점 | 종가, 5일선, 20일선의 배열 |
    | 거래량 | 20점 | 오늘 거래량 ÷ 20일 평균 거래량 |
    | RSI | 15점 | 14일 상승폭·하락폭 비율 |
    | MACD | 15점 | 12일·9일·26일 지수이동평균 |
    | 거래대금 | 5점 | 일일 거래대금 규모 |

    원점수 최대 75점을 100점 만점으로 환산하고, 외국인·기관 수급 보조 점수(최대 ±2점)를 가감합니다. 표시 점수가 75점 이상이면 '강한 관심', 60점 이상이면 '관심', 그 밖은 '관찰'로 표시합니다. 계산에는 최소 25거래일의 일별 데이터가 필요하며, 데이터가 부족한 종목은 순위에서 제외합니다.

    ### 8. 이 서비스가 하지 않는 것
    - 목표주가나 매수·매도 지시를 제공하지 않습니다. '오늘의 추천주 TOP 3' 같은 화면 제목과 표시 점수는 기술적 조건이 상위인 종목을 보여 주는 것이며 매수 권유가 아닙니다.
    - 상승 확률이나 수익률을 예측하거나 보장하지 않습니다.
    - 기업 실적, 공시, 재무제표, 업종 환경을 점수에 반영하지 않습니다. 해당 내용은 공시시스템과 증권사 자료에서 직접 확인해야 합니다.
    - 시장 분석·종목 화면(통합 인텔리전스, 오늘의 추천주 TOP 3, AI 종목 랭킹 등)은 무료 회원가입 후 이용할 수 있습니다.
    """)
    st.markdown("### 로그인 없이 볼 수 있는 공개 콘텐츠")
    st.caption("아래 페이지는 회원가입 없이 누구나 열람할 수 있습니다. 시장 분석·종목 화면과 글쓰기는 무료 회원가입 후 이용할 수 있습니다.")
    public_cols = st.columns(3)
    with public_cols[0]:
        st.markdown("**📘 투자 학습 가이드**\n\n이동평균선·거래량·RSI·MACD·거래대금을 스스로 읽는 순서를 7단계로 정리한 교육 자료입니다.")
        st.button("투자 학습 가이드 열기", key="landing_guide", on_click=_go_to, args=("투자 학습 가이드",), use_container_width=True)
    with public_cols[1]:
        st.markdown("**💬 커뮤니티 게시판**\n\n시장 흐름과 종목 의견을 나누는 공개 게시판입니다. 읽기는 로그인 없이 가능하고, 글쓰기는 회원에게 제공됩니다.")
        st.button("커뮤니티 게시판 열기", key="landing_board", on_click=_go_to, args=("커뮤니티 게시판",), use_container_width=True)
    with public_cols[2]:
        st.markdown("**⚠️ 투자위험고지**\n\n이 서비스가 제공하지 않는 것과 투자 판단의 책임 범위를 안내합니다.")
        st.button("투자위험고지 열기", key="landing_risk", on_click=_go_to, args=("투자위험고지",), use_container_width=True)
    legal_cols = st.columns(3)
    with legal_cols[0]:
        st.markdown("**🔒 개인정보처리방침**\n\n수집하는 정보와 처리 목적, 보관 기간, 이용자의 권리를 안내합니다.")
        st.button("개인정보처리방침 열기", key="landing_privacy", on_click=_go_to, args=("개인정보처리방침",), use_container_width=True)
    with legal_cols[1]:
        st.markdown("**📄 이용약관**\n\n서비스 이용 조건과 회원의 의무, 게시물 관리 기준을 안내합니다.")
        st.button("이용약관 열기", key="landing_terms", on_click=_go_to, args=("이용약관",), use_container_width=True)
    with legal_cols[2]:
        st.markdown("**✉️ 문의 및 운영정보**\n\n서비스 분야와 문의 이메일, 개인정보 관련 요청 방법을 안내합니다.")
        st.button("문의 및 운영정보 열기", key="landing_contact", on_click=_go_to, args=("문의 및 운영정보",), use_container_width=True)
    st.caption("위 일곱 개 페이지는 회원가입 없이 열람할 수 있으며, 왼쪽 메뉴에서도 같은 페이지로 이동할 수 있습니다.")
elif page == "투자 학습 가이드":
    st.subheader("투자 학습 가이드 | 기술적 지표를 읽는 순서")
    st.markdown("""
    이 글은 특정 종목의 매수·매도를 권하는 글이 아니라, 주식 차트와 지표를 스스로 검토하기 위한 기초 학습 자료입니다.
    
    ### 1. 가격의 큰 흐름부터 확인하기
    이동평균선은 일정 기간 종가의 평균입니다. 5일선은 단기, 20일선은 약 한 달, 60일선과 120일선은 더 긴 가격 흐름을 살펴볼 때 사용합니다. 단기선이 장기선 위에 놓이는 정배열은 상승 추세의 한 단서일 수 있지만, 이미 가격이 많이 오른 뒤 나타날 수도 있습니다. 이동평균선은 과거 가격을 요약하는 후행 지표입니다.
    
    ### 2. 거래량으로 움직임의 배경 살펴보기
    가격이 움직일 때 거래량이 평소보다 증가했는지 확인하면 시장 참여가 얼마나 활발했는지 가늠할 수 있습니다. 거래량 증가는 매수와 매도 양쪽의 거래가 늘었다는 뜻이지 매수 우위나 상승을 보장하지 않습니다. 공시, 실적 발표, 지수 변경 등 배경도 함께 살펴야 합니다.
    
    ### 3. RSI는 과열의 확정 신호가 아닙니다
    RSI는 최근 상승폭과 하락폭의 상대적 크기를 0~100으로 나타냅니다. 흔히 70 이상을 과매수, 30 이하를 과매도 구간으로 참고하지만 고정된 매매 규칙은 아닙니다. 강한 상승 추세에서는 RSI가 70 위에 오래 머물 수 있고 약세 추세에서는 30 아래에 머물 수 있습니다.
    
    ### 4. MACD로 모멘텀 변화 살펴보기
    MACD는 두 지수이동평균의 차이를 이용해 추세와 모멘텀을 관찰합니다. MACD선과 시그널선의 교차는 참고 신호지만 횡보장에서는 잦은 교차와 오신호가 발생할 수 있습니다. 교차가 발생한 가격 수준과 거래량, 장기 추세를 함께 확인하세요.
    
    ### 5. 거래대금과 유동성 확인하기
    거래대금은 거래량에 가격을 반영한 금액 규모입니다. 거래대금이 작거나 호가 간격이 넓은 종목은 원하는 가격에 거래하기 어려울 수 있습니다. 화면의 거래대금은 유동성 참고값이며 실제 체결 가능 수량이나 슬리피지를 보장하지 않습니다.
    
    ### 6. 기업의 기본 정보도 확인하기
    최근 사업보고서·분기보고서, 주요 공시, 실적 추세, 부채와 현금흐름, 업종 환경, 거래정지·관리종목 여부 등을 확인하세요. 기술적 지표만으로 기업의 가치나 재무 건전성을 판단할 수 없습니다.
    
    ### 7. 위험 관리와 투자 기록
    투자 전에 투자 기간, 감당 가능한 손실 범위, 한 종목에 배분할 비중을 정해두는 것이 좋습니다. 매매 이유와 반대 근거를 기록하고 결과가 예상과 달랐을 때 어떤 가정이 틀렸는지 점검하세요. 신용·미수·레버리지는 손실을 확대할 수 있습니다.
    
    **이 문서는 일반 교육 자료이며 개인별 재무 상황을 고려한 조언이 아닙니다.**
    """)
elif page == "개인정보처리방침":
    st.subheader("개인정보처리방침")
    st.caption("게시일: 2026년 12월 10일")
    st.markdown("""
    PICKSTOCK AI(이하 '서비스')는 서비스 제공에 필요한 범위에서 정보를 처리하며, 이용자가 처리 내용을 이해할 수 있도록 다음 사항을 공개합니다.
    
    ### 1. 처리 정보와 목적
    - **회원 인증 정보:** Supabase 인증 기능 사용 시 이메일 주소, 인증 식별자 및 로그인 세션 관련 정보가 회원가입·로그인·계정 보호를 위해 처리됩니다.
    - **프로필 정보:** 이용자가 입력한 닉네임은 게시판 작성자 표시와 회원 프로필 관리에 사용됩니다.
    - **게시판 정보:** 이용자가 작성한 게시글, 종목 입력값, 댓글 및 작성 시각은 커뮤니티 운영과 게시물 관리에 사용됩니다.
    - **기술 정보:** 호스팅·인증·데이터 제공 사업자가 서비스 운영 과정에서 접속 및 기술 정보를 처리할 수 있으며, 세부 항목과 보유기간은 각 사업자의 정책 및 설정에 따릅니다.
    
    ### 2. 이용하는 외부 서비스
    배포·호스팅에 Streamlit Community Cloud, 회원 인증 및 게시판 저장에 Supabase를 사용할 수 있습니다. 시장 데이터 조회에는 설정에 따라 KRX 관련 데이터 서비스, FinanceDataReader, 한국투자증권 API 등이 사용될 수 있습니다. 외부 서비스의 처리 방식은 각 사업자의 공식 정책을 따릅니다.
    
    ### 3. 보유 및 이용 기간
    회원 정보와 게시판 데이터는 서비스 운영 목적 및 각 저장소 설정에 따라 보유됩니다. 계정 또는 게시물 삭제 요청은 운영자가 확인 가능한 범위에서 처리합니다. 법령상 보존 의무가 적용되는 경우 해당 기간 동안 보관될 수 있습니다. 현재 일률적인 보유기간을 확정해 고지하지 않으므로 구체적인 보유·삭제 여부는 문의를 통해 확인해 주세요.
    
    ### 4. 제3자 제공 및 처리 위탁
    서비스는 법적 근거나 이용자 동의 없이 개인정보를 임의로 판매하지 않습니다. 호스팅, 인증, 데이터 조회 등 서비스 운영에 필요한 외부 사업자가 정보를 처리할 수 있습니다. 각 사업자의 최신 처리 조건은 공식 정책을 확인해 주세요.
    
    ### 5. 쿠키 및 광고
    로그인 세션 유지 등 외부 서비스가 쿠키 또는 유사 기술을 사용할 수 있습니다. 현재 이 페이지는 Google AdSense 광고가 실제 게재 중이라고 안내하지 않습니다. 향후 AdSense 등 광고 서비스를 도입하는 경우 광고 쿠키, 맞춤형 광고 선택권, 제3자 사업자 및 관련 개인정보 처리 내용을 확인해 이 방침을 갱신한 뒤 광고를 적용해야 합니다.
    
    ### 6. 이용자의 권리
    이용자는 본인 정보의 열람, 정정, 삭제 및 처리 관련 문의를 요청할 수 있습니다. 요청 시 본인 확인이 필요할 수 있으며 법령 또는 보안상 제한 사유가 있는 경우 그 사유를 안내합니다.
    
    ### 7. 아동의 개인정보
    서비스는 미성년자를 대상으로 설계된 서비스가 아닙니다. 보호자 동의가 필요한 정보 처리 상황이 확인되면 관련 법령에 따라 조치합니다.
    
    ### 8. 방침 변경
    서비스 기능, 데이터 처리 방식 또는 관련 법령이 변경되면 이 페이지의 내용을 수정하고 변경 사항을 안내합니다.
    
    ### 9. 문의
    개인정보 관련 요청 및 본 방침에 관한 문의는 bluse323@gmail.com 으로 보내 주세요. 이메일에는 비밀번호, 인증 토큰, API 비밀키 등 비밀정보를 포함하지 마세요.
    """)
elif page == "이용약관":
    st.subheader("서비스 이용약관")
    st.caption("게시일: 2026년 12월 10일")
    st.markdown("""
    ### 제1조 목적
    본 약관은 PICKSTOCK AI가 제공하는 국내 주식시장 정보, 기술적 지표 분석, 교육 자료 및 커뮤니티 기능의 이용에 관한 기본 사항을 정합니다.
    
    ### 제2조 서비스의 성격
    서비스는 일반 정보·교육 목적의 도구입니다. 투자자문업, 투자일임업, 금융상품 중개 또는 주문 실행 서비스를 제공하지 않습니다. 점수·순위·신호는 자동 계산 결과이며 특정 금융상품의 매수·매도 권유가 아닙니다.
    
    ### 제3조 회원 및 계정
    회원 기능이 활성화된 경우 이용자는 정확한 정보를 입력하고 계정 접근 정보를 안전하게 관리해야 합니다. 계정을 타인과 공유하거나 타인의 계정을 무단 이용해서는 안 됩니다.
    
    ### 제4조 이용자의 준수사항
    이용자는 관련 법령과 약관을 준수해야 하며 타인의 권리 침해, 허위 정보 유포, 불법 리딩·사기 홍보, 스팸·도배, 악성코드 배포 및 서비스 운영 방해 행위를 해서는 안 됩니다.
    
    ### 제5조 게시물 관리
    게시물과 댓글의 책임은 작성자에게 있습니다. 운영자는 불법·권리침해·광고 도배·개인정보 노출 등 부적절한 게시물을 숨기거나 삭제할 수 있습니다. 게시물은 운영자의 사실 확인이나 투자 의견을 의미하지 않습니다.
    
    ### 제6조 데이터 및 서비스 변경
    시장 데이터는 외부 공급원과 네트워크 상태에 따라 지연·누락·오류가 발생할 수 있습니다. 운영자는 기능 개선, 공급원 변경, 보안 또는 운영상 필요에 따라 서비스 일부를 변경하거나 중단할 수 있습니다.
    
    ### 제7조 지식재산권
    서비스의 자체 작성 설명, 화면 구성 및 소프트웨어 권리는 관련 법령과 별도 라이선스에 따릅니다. 외부 데이터·상표·콘텐츠의 권리는 각 권리자에게 있습니다. 허가 없이 콘텐츠를 대량 복제·재배포해서는 안 됩니다.
    
    ### 제8조 책임의 한계
    운영자는 합리적인 주의를 기울여 정보를 제공하지만 데이터의 완전성, 정확성, 적시성 또는 특정 목적 적합성을 보증하지 않습니다. 법령상 허용되는 범위에서 이용자의 투자 결정과 결과에 대한 책임은 이용자에게 있습니다. 고의 또는 중대한 과실 등 법령상 면책할 수 없는 책임은 제외되지 않습니다.
    
    ### 제9조 약관 변경 및 문의
    약관은 관련 법령에 반하지 않는 범위에서 변경될 수 있으며 변경 시 서비스 내에 게시합니다. 문의는 로그인 후 커뮤니티 게시판을 이용해 주세요.
    """)
elif page == "투자위험고지":
    st.subheader("투자위험고지 및 면책 안내")
    st.markdown("""
    **주식 투자는 원금 손실이 발생할 수 있으며 경우에 따라 투자 원금 전부를 잃을 수 있습니다.**
    
    1. **투자자문이 아닙니다.** 점수, 순위, 종목 설명, 게시물 및 교육 자료는 일반 정보이며 개인별 매수·매도 지시가 아닙니다.
    2. **수익을 보장하지 않습니다.** 과거 가격과 기술적 지표는 미래 수익률이나 상승 확률을 보장하지 않습니다.
    3. **데이터 지연·오류 가능성:** 휴장일, 장중·장마감 시점, 수정주가, 공급원 장애 및 API 제한으로 값이 누락되거나 달라질 수 있습니다.
    4. **후행·오신호 위험:** 이동평균선은 과거 가격을 요약하며 RSI·MACD는 강한 추세나 횡보장에서 잘못된 신호를 줄 수 있습니다.
    5. **미반영 정보:** 외국인·기관 수급, 금리, 물가, PMI, 기업 재무제표와 공시를 현재 종합 점수에 모두 반영하지 않습니다. 별도 확인이 필요합니다.
    6. **유동성과 비용:** 호가 스프레드, 거래량 부족, 가격 급변, 수수료 및 세금은 실제 결과에 영향을 줍니다.
    7. **집중·레버리지 위험:** 특정 종목·업종에 집중하거나 신용·미수·레버리지를 이용하면 손실이 커질 수 있습니다.
    8. **최종 판단:** 투자 전 기업 공시, 재무정보, 상품 구조와 본인의 투자 목적·기간·위험 감수 수준을 확인하세요.
    
    데모 모드 데이터는 실제 시세가 아닌 가상 예시입니다. 데모 데이터에 근거해 실제 주문을 내리지 마세요.
    """)
elif page == "문의 및 운영정보":
    st.subheader("문의 및 운영정보")
    st.markdown("""
    - **서비스명:** PICKSTOCK AI
    - **서비스 분야:** 국내 주식시장 정보·기술적 지표 교육 및 커뮤니티
    - **운영 형태:** Streamlit Community Cloud 기반 웹 애플리케이션
    - **문의 이메일:** bluse323@gmail.com
    - **개인정보 관련 요청:** 이메일 제목에 개인정보 문의라고 표시해 주세요.
    - **보안 안내:** 비밀번호, 인증 토큰, API 키 등 비밀정보를 게시판이나 공개 저장소에 올리지 마세요.
    
    사업자명·사업장 주소·대표 전화 등 별도 사업자 정보는 현재 확인되지 않아 임의로 기재하지 않았습니다.
    """)

with st.expander("📘 참고 지표 안내 · 점수 산정 방식과 해석 방법", expanded=False):
    st.markdown("""
    ### 1. 이동평균선 (5일·20일 기준) · 20점
    최근 5·20거래일의 종가 평균으로 단기·중기 추세를 살펴봅니다. 60일·120일선은 더 긴 흐름을 볼 때 화면에서 참고합니다.
    일반적으로 주가가 이동평균선 위에 있고 단기선이 장기선보다 높은 배열이면 상승 추세로 해석하는 경우가 많습니다.
    다만 이동평균선은 과거 가격을 바탕으로 하는 후행 지표이므로 신호가 늦을 수 있습니다.
    배점: 정배열 20점, 종가가 20일선 위 12점, 그 밖 5점.

    ### 2. 거래량 · 20점
    최근 거래량을 최근 20거래일 평균 거래량과 비교합니다.
    평균보다 거래량이 늘면 시장 참여가 활발해졌을 가능성을 보여주지만, 거래량 증가만으로 주가 상승을 단정할 수는 없습니다.
    일시적인 뉴스·공시·테마에 따른 급증인지도 함께 확인해야 합니다.
    배점: (거래량 비율 − 0.7) × 12, 0~20점 (평균의 약 2.4배 이상이면 20점).

    ### 3. RSI (상대강도지수) · 15점
    최근 상승폭과 하락폭의 상대적인 크기를 0~100으로 나타내는 모멘텀 지표입니다.
    통상 70 이상은 과매수·과열 가능성, 30 이하는 과매도 가능성을 살피는 참고 구간입니다.
    이 서비스는 RSI 50~68 구간을 15점, 42~50 또는 68~75 구간을 9점, 그 밖(42 미만 또는 75 초과)을 3점으로 반영해 추격 매수 위험을 낮춥니다.
    단, 강한 추세에서는 70 이상 또는 30 이하가 한동안 지속될 수 있습니다.

    ### 4. MACD · 15점
    단기 지수이동평균과 장기 지수이동평균의 차이로 추세와 모멘텀 변화를 살펴봅니다.
    MACD선이 시그널선을 아래에서 위로 돌파하면 골든크로스, 위에서 아래로 돌파하면 데드크로스로 부릅니다.
    횡보장에서는 교차 신호가 반복되거나 빗나갈 수 있으므로 다른 지표와 함께 확인해야 합니다.

    ### 5. 거래대금 · 5점
    일정 기간 동안 실제 거래된 금액으로, 이 서비스는 분석 대상 종목의 거래대금을 유동성 참고 요소로 사용합니다.
    거래대금이 크면 상대적으로 거래가 활발할 수 있지만, 매매 체결 가격이나 손실 가능성을 보장하지 않습니다.

    ### 점수 읽는 법
    위 다섯 항목은 원점수 기준 총 75점(20+20+15+15+5)이며, 화면에는 비교하기 쉽도록 100점 만점으로 환산해 표시합니다.
    외국인·기관 5거래일 순매수 방향은 최대 ±2점 보조 점수로만 더해집니다.
    점수는 종목 간 기술적 조건을 비교하기 위한 스크리닝 값이지 목표 수익률이나 상승 확률이 아닙니다.

    ### 현재 점수에 포함되는 수급·거시 지표
    외국인·기관 수급은 KRX 최근 5거래일 확정 순매수 방향을 최대 ±2점 보조 점수로 제한 반영합니다. 장중 실시간 추정 수급은 아닙니다.
    금리 지표는 아직 점수에 반영하지 않습니다.

    ### 데이터와 이용 시 유의사항
    분석은 연결된 KRX 또는 대체 일봉 데이터 기준으로 수행되며, KIS 현재가는 연결된 경우 별도의 REST 시세 스냅샷으로 표시합니다.
    시세·거래량 데이터의 기준 시점과 공급원에 따라 값이 다를 수 있습니다. 과거 데이터로 계산한 지표는 실시간 체결 신호와 같지 않습니다.
    본 자료는 교육·정보 제공 목적이며 투자자문이나 매수·매도 권유가 아닙니다. 투자 전 공시, 재무상태, 업종 환경, 시장 위험과 본인의 투자 기간·위험 감수 수준을 함께 확인하세요.
    """)
st.divider()
st.caption("PICKSTOCK AI · KOSPI & KOSDAQ · 정보 제공 목적")
