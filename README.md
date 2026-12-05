# STOCK AI — 한국 주식 분석 MVP

코스피·코스닥 종목을 스크리닝하고 기술적 지표 기반 점수로 TOP 10 후보를 보여주는 Streamlit 앱입니다.

## 기능
- KRX 일별 시장 스냅샷에서 거래대금 상위 종목 후보 추출
- 종목별 과거 OHLCV로 이동평균, RSI, MACD 계산
- 거래량·추세·RSI·MACD·거래대금 기반 100점 스크리닝
- TOP 10 분석 및 SQLite 추천 기록
- 데모 데이터 모드
- 선택적으로 한국투자증권 KIS API로 TOP 후보 현재가 조회
- 장중 활성 브라우저 세션에서 5분 단위 화면 재실행

> 주의: 현재 MVP는 모든 종목의 실시간 스캔 시스템이 아닙니다. 시장 전체 후보는 KRX 일별 데이터로 구성하고, KIS API는 상위 후보의 현재가 보조 조회에 사용합니다. 실제 서비스 전 데이터 지연, API 호출 한도, 재배포/상업적 이용 약관을 확인해야 합니다.

## 1. 로컬 실행

Python 3.10~3.12 권장.

```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS / Linux
source .venv/bin/activate

pip install -r requirements.txt
streamlit run app.py
```

브라우저에서 `http://localhost:8501` 접속.

## 2. 데모 모드
사이드바의 `데모 데이터 사용`을 켜면 가상 데이터로 화면을 확인합니다. 가상 데이터는 실제 시세나 실제 추천이 아닙니다.

## 3. 실제 데이터
- KRX 데이터 수집은 `pykrx`를 사용합니다. 네트워크, KRX 응답 정책, 휴장일, 데이터 제공 시점에 따라 실패하거나 지연될 수 있습니다.
- KIS Developers에서 App Key와 App Secret을 발급받습니다.
- 로컬 실행 시 `.streamlit/secrets.toml`을 만들고 아래 내용을 넣습니다.

```toml
KIS_APP_KEY = "발급받은_APP_KEY"
KIS_APP_SECRET = "발급받은_APP_SECRET"
KIS_BASE_URL = "https://openapi.koreainvestment.com:9443"
```

실전 API 사용 전 KIS 개발자 포털에서 최신 TR_ID, 파라미터, 호출 한도를 재확인하세요. 이 앱은 조회 전용이며 주문 API는 포함하지 않습니다.

## 4. Streamlit Community Cloud 배포
1. GitHub에 새 저장소를 만듭니다.
2. 이 프로젝트 파일을 저장소 루트에 업로드합니다.
3. `https://share.streamlit.io`에서 GitHub로 로그인합니다.
4. Create app을 누르고 저장소, 브랜치, `app.py`를 선택해 배포합니다.
5. 앱의 Settings → Secrets에 KIS 키를 등록합니다.
6. 재배포 후 데모 모드를 끄고 실제 데이터 연결을 확인합니다.

무료 배포는 프로토타입/테스트 용도입니다. 장중 상시 자동 실행, SLA, 회원제 결제, 개인정보 보안, 대량 동시접속을 보장하지 않습니다.

## 5. 08:30 및 장중 갱신 설계
- 08:30: 직전 거래일 데이터로 프리마켓 후보를 계산하도록 운영 스케줄러를 별도로 두는 것이 권장됩니다.
- 장중: 이 MVP는 사용자가 앱을 열어둔 활성 세션에서 5분마다 UI를 다시 실행합니다.
- Streamlit 세션이 닫히면 실행이 중단될 수 있으므로 서버 측 자동 수집은 GitHub Actions, 별도 VPS/클라우드 스케줄러와 DB로 분리해야 합니다.

## 6. 다음 상용화 단계
- PostgreSQL 등 서버 DB로 이전
- 사용자 인증 및 권한 관리
- 결제/구독 관리와 접근 제어
- 서버 측 스케줄러 및 데이터 파이프라인
- 추천 시점별 가격 스냅샷, 슬리피지/수수료 포함 백테스트
- 감사 로그, 개인정보 처리방침, 이용약관, 보안 점검
- 금융투자 관련 규제 및 데이터 재배포 라이선스 검토

## 투자 유의
본 프로그램은 기술적 지표 기반 정보 분석 도구이며 투자자문, 매매 권유, 수익 보장을 제공하지 않습니다. 실제 투자 판단은 이용자 책임입니다.
