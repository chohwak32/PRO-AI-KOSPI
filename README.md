# PICKSTOCK AI — 한국 주식 인텔리전스

Streamlit Community Cloud 공개 데모용 애플리케이션입니다.

## 기능
- KOSPI/KOSDAQ KRX 일별 데이터 조회 (pykrx)
- 데모 데이터 모드
- 거래량·추세·RSI·MACD·거래대금 기반 100점 스크리닝
- 오늘의 발견 대시보드 및 AI 종목 랭킹
- 종목 딥다이브와 지표 시각화
- 추천 분석 기록 (SQLite)

## Streamlit Community Cloud 배포
1. 이 저장소를 Streamlit Community Cloud에 연결합니다.
2. Main file path는 app.py로 지정합니다.
3. 배포 후 데모 모드로 화면을 먼저 확인합니다.
4. 실데이터를 사용하려면 App settings → Secrets에 다음을 설정합니다.

KIS_APP_KEY = "..."
KIS_APP_SECRET = "..."
KIS_BASE_URL = "https://openapi.koreainvestment.com:9443"

KIS 키가 없으면 데모 모드로 실행할 수 있습니다. 데모 데이터는 실제 시세가 아닙니다.

## 중요 제한
- 이 공개 버전은 회원가입/유료 구독/Stripe 결제를 활성화하지 않았습니다.
- 이전 멤버십 MVP의 SQLite 계정 데이터는 Streamlit 무료 인스턴스에서 영속성이 보장되지 않아 공개 배포에 포함하지 않았습니다.
- 실제 회원제 운영 전에는 외부 PostgreSQL/Supabase 등 영속 DB, 인증 보안, 별도 HTTPS Stripe webhook 서버를 구성해야 합니다.
- KRX/KIS 데이터의 재배포 및 상업적 이용 약관을 확인해야 합니다.
- 추천 기록은 저장 시점 기록이며 검증된 투자 성과가 아닙니다.

## 로컬 실행
pip install -r requirements.txt
streamlit run app.py

투자 유의: 기술적 지표 기반 정보 제공 도구이며 투자자문·매매 권유·수익 보장을 제공하지 않습니다.
