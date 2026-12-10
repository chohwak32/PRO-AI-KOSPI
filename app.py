import streamlit as st
import pandas as pd
import altair as alt
from datetime import datetime
from zoneinfo import ZoneInfo
from engine.market_data import get_market_snapshot, get_history, get_live_quotes
from engine.scoring import rank_stocks
from engine.storage import init_db, save_recommendations, load_latest_recommendations
from engine.config import get_settings
from engine.research_sources import load_public_research
from engine.board import CATEGORIES, list_posts, get_post, create_post, list_comments, create_comment, delete_post, delete_comment
from engine.auth import get_supabase_client, current_user, sign_up, sign_in, sign_out, send_password_reset, is_admin, get_supabase_admin_client, list_members, update_member_profile, set_member_ban, delete_member

st.set_page_config(page_title="PICKSTOCK AI | 한국 주식 인텔리전스",page_icon="✦",layout="wide")
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;600;700;800&family=Noto+Sans+KR:wght@400;600;700;800&display=swap');
html,body,[class*="css"]{font-family:'DM Sans','Noto Sans KR',sans-serif}
.stApp{background:radial-gradient(ellipse at 70% -10%,#1b3150 0%,#080d18 45%);color:#f4f7fc}
.block-container{max-width:1440px;padding-top:1.5rem}
[data-testid="stSidebar"]{background:#0d1524}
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
with st.sidebar:
    st.markdown("---")
    st.markdown("### 회원 서비스")
    if auth_client is None:
        st.warning("회원가입 기능을 활성화하려면 Streamlit 앱 설정 → Secrets에 SUPABASE_URL과 SUPABASE_ANON_KEY를 등록하세요.")
    elif user:
        st.success("로그인: " + str(user.get("display_name") or user.get("email")))
        st.caption(str(user.get("email", "")))
        if is_admin(user):
            st.success("관리자 권한 활성화")
        if st.button("로그아웃", key="auth_logout", use_container_width=True):
            sign_out(auth_client)
            st.rerun()
    else:
        auth_tab, signup_tab, reset_tab = st.tabs(["로그인", "회원가입", "비밀번호 재설정"])
        with auth_tab:
            with st.form("login_form"):
                login_email = st.text_input("이메일", key="login_email")
                login_password = st.text_input("비밀번호", type="password", key="login_password")
                login_submit = st.form_submit_button("로그인", use_container_width=True)
            if login_submit:
                try:
                    if sign_in(auth_client, login_email.strip(), login_password):
                        st.rerun()
                except Exception as exc:
                    st.error("로그인에 실패했습니다. 이메일과 비밀번호를 확인해 주세요.")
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

with st.sidebar:
    st.markdown("## ✦ PICKSTOCK AI")
    st.caption("KOREA STOCK INTELLIGENCE")
    pages=["오늘의 발견","오늘의 추천주 TOP 3","커뮤니티 게시판","통합 인텔리전스","AI 종목 랭킹","종목 딥다이브","추천 성과","서비스 안내"]
    if is_admin(user):
        pages.insert(0, "관리자")
    page=st.radio("메뉴",pages)
    st.divider()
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
            st.markdown("1. [KRX 정보데이터시스템](https://data.krx.co.kr)에 회원가입합니다.\n2. Streamlit Cloud → 앱 → Settings → Secrets에 아래 두 항목을 추가합니다.\n3. 저장 후 앱을 재부팅합니다.")
            st.code('KRX_ID = "KRX_로그인_ID"\nKRX_PW = "KRX_로그인_비밀번호"', language="toml")
            st.caption("KRX 비밀번호는 GitHub 코드나 채팅에 입력하지 말고 Streamlit Secrets에만 저장하세요.")
    if st.button("데이터 다시 분석",use_container_width=True):
        st.cache_data.clear()
        st.rerun()

if auth_client is not None and user is None and page != "커뮤니티 게시판":
    st.markdown('<div class="hero"><div class="eyebrow">✦ MEMBER ACCESS</div><h1>회원 전용 투자 인텔리전스</h1><p>로그인하거나 무료 회원가입 후 PICKSTOCK AI를 이용하세요.</p></div>', unsafe_allow_html=True)
    st.info("게시판은 비회원도 읽을 수 있습니다. 나머지 투자 분석 기능은 로그인 후 이용해 주세요.")
    st.stop()
elif auth_client is None:
    st.info("회원가입·로그인 기능은 Supabase 연결 후 활성화됩니다. 현재는 공개 미리보기 모드.")

if page != "커뮤니티 게시판":
    st.markdown('<div class="hero"><div class="eyebrow">✦ DAILY MARKET INTELLIGENCE</div><h1>시장의 다음 장면을<br>한발 먼저 발견하세요.</h1><p>5·20·60·120일 이동평균, 거래량, RSI, MACD, 거래대금을 종합해 관심 종목을 스크리닝합니다.<br>외국인·기관 수급과 금리·환율 등 거시지표는 검증된 데이터 연결 전까지 점수에 포함하지 않습니다. 점수는 수익을 예측하거나 보장하지 않습니다.</p></div>',unsafe_allow_html=True)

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
if page == "커뮤니티 게시판":
    ranked, note = pd.DataFrame(), "커뮤니티 게시판"
else:
    with st.spinner("시장 데이터를 수집하고 분석하고 있습니다..."):
        ranked,note=load_ranked(asof,count,demo)
    if ranked.empty:
        st.error("분석 데이터를 불러오지 못했습니다. 데모 데이터를 켜거나 데이터 연결을 확인해 주세요.")
        st.error(note)
        st.stop()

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
if page != "커뮤니티 게시판":
    ranked = ranked[ranked["rank"] <= 10].copy()
top = ranked.head(10).copy()

if page != "커뮤니티 게시판":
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

                st.markdown("#### 회원 영구 삭제")
                if chosen_email.strip().lower() == "bluse323@gmail.com" or chosen_email.strip().lower() == str(user.get("email", "")).strip().lower():
                    st.info("관리자 계정 및 현재 로그인한 계정은 삭제할 수 없습니다.")
                else:
                    st.warning("영구 삭제하면 Supabase Auth 회원 계정이 삭제되며 되돌릴 수 없습니다. 관련 사용자 데이터가 별도 테이블에 있다면 별도 정리 정책이 필요합니다.")
                    confirm_delete = st.checkbox(
                        f"{chosen_email} 회원 계정을 영구 삭제하는 것에 동의합니다.",
                        key="confirm_delete_" + str(chosen_id)
                    )
                    if st.button("회원 계정 영구 삭제", key="admin_delete_member", type="primary", disabled=not confirm_delete):
                        try:
                            delete_member(admin_client, chosen_id)
                            st.success("회원 계정을 영구 삭제했습니다.")
                            st.rerun()
                        except Exception as exc:
                            st.error("회원 삭제 실패: " + str(exc)[:240])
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
        st.info("외국인·기관 순매수와 기준금리·환율·물가·PMI 데이터는 현재 앱에 검증 가능한 종목별/시점별 원천 데이터가 연결되어 있지 않아 점수에서 제외했습니다. 해당 항목을 임의의 값으로 채우지 않습니다.")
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
else:
    st.subheader("PICKSTOCK AI 소개")
    st.write("한국 주식시장의 공개 일별 데이터와 기술적 지표를 활용해 관심 종목을 탐색하는 정보 분석 서비스입니다.")
    st.markdown("- 거래량: 최근 평균 대비 거래 활성도\n- 추세: 단기·중기 이동평균 관계\n- RSI: 상대강도지수\n- MACD: 모멘텀 지표\n- 거래대금: 유동성 참고 지표")
    st.warning("본 서비스는 투자자문 또는 매매 권유가 아닙니다. 점수와 신호는 미래 수익을 보장하지 않습니다. 투자 판단과 손익 책임은 이용자에게 있습니다.")
with st.expander("📘 참고 지표 안내 · 점수 산정 방식과 해석 방법", expanded=False):
    st.markdown("""
    ### 1. 이동평균선 (5·20·60·120일) · 25점
    최근 5·20·60·120거래일의 종가 평균으로 주가의 단기·중기·장기 추세를 살펴봅니다.
    일반적으로 주가가 이동평균선 위에 있고 단기선이 장기선보다 높은 배열이면 상승 추세로 해석하는 경우가 많습니다.
    다만 이동평균선은 과거 가격을 바탕으로 하는 후행 지표이므로 신호가 늦을 수 있습니다.

    ### 2. 거래량 · 15점
    최근 거래량을 최근 20거래일 평균 거래량과 비교합니다.
    평균보다 거래량이 늘면 시장 참여가 활발해졌을 가능성을 보여주지만, 거래량 증가만으로 주가 상승을 단정할 수는 없습니다.
    일시적인 뉴스·공시·테마에 따른 급증인지도 함께 확인해야 합니다.

    ### 3. RSI (상대강도지수) · 10점
    최근 상승폭과 하락폭의 상대적인 크기를 0~100으로 나타내는 모멘텀 지표입니다.
    통상 70 이상은 과매수·과열 가능성, 30 이하는 과매도 가능성을 살피는 참고 구간입니다.
    이 서비스는 추격 매수 위험을 줄이기 위해 RSI 70 이상을 감점하며, 80 이상은 더 크게 감점합니다.
    단, 강한 추세에서는 70 이상 또는 30 이하가 한동안 지속될 수 있습니다.

    ### 4. MACD · 15점
    단기 지수이동평균과 장기 지수이동평균의 차이로 추세와 모멘텀 변화를 살펴봅니다.
    MACD선이 시그널선을 아래에서 위로 돌파하면 골든크로스, 위에서 아래로 돌파하면 데드크로스로 부릅니다.
    횡보장에서는 교차 신호가 반복되거나 빗나갈 수 있으므로 다른 지표와 함께 확인해야 합니다.

    ### 5. 거래대금 · 5점
    일정 기간 동안 실제 거래된 금액으로, 이 서비스는 분석 대상 종목의 거래대금을 유동성 참고 요소로 사용합니다.
    거래대금이 크면 상대적으로 거래가 활발할 수 있지만, 매매 체결 가격이나 손실 가능성을 보장하지 않습니다.

    ### 점수 읽는 법
    위 다섯 항목은 원점수 기준 총 70점이며, 화면에는 비교하기 쉽도록 100점 만점으로 환산해 표시합니다.
    점수는 종목 간 기술적 조건을 비교하기 위한 스크리닝 값이지 목표 수익률이나 상승 확률이 아닙니다.

    ### 현재 점수에 포함되지 않는 항목
    외국인·기관 순매수, 기준금리, 환율, 물가, PMI 등 거시·수급 지표는 현재 검증된 종목별·시점별 데이터 연결이 없어 점수에 반영하지 않습니다.
    데이터가 연결되기 전까지 해당 항목을 임의 추정하거나 기술적 점수에 섞지 않습니다.

    ### 데이터와 이용 시 유의사항
    분석은 연결된 KRX 또는 대체 일봉 데이터 기준으로 수행되며, KIS 현재가는 연결된 경우 별도의 REST 시세 스냅샷으로 표시합니다.
    시세·거래량 데이터의 기준 시점과 공급원에 따라 값이 다를 수 있습니다. 과거 데이터로 계산한 지표는 실시간 체결 신호와 같지 않습니다.
    본 자료는 교육·정보 제공 목적이며 투자자문이나 매수·매도 권유가 아닙니다. 투자 전 공시, 재무상태, 업종 환경, 시장 위험과 본인의 투자 기간·위험 감수 수준을 함께 확인하세요.
    """)
st.divider()
st.caption("PICKSTOCK AI · KOSPI & KOSDAQ · 정보 제공 목적")
