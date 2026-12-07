# PICKSTOCK AI — 한국 주식 인텔리전스

Streamlit Community Cloud 공개 데모용 애플리케이션입니다.

## 기능
- KOSPI/KOSDAQ KRX 일별 데이터 조회 (pykrx) 및 데모 모드
- 거래량·추세·RSI·MACD·거래대금 기반 스크리닝
- 오늘의 발견, AI 종목 랭킹, 종목 딥다이브
- Supabase 이메일/비밀번호 회원가입 및 로그인
- 이메일 인증 설정을 사용하는 가입 흐름
- 비밀번호 재설정 이메일 요청
- 관리자 회원 목록 조회, 닉네임 수정, 로그인 정지/해제 (서버 전용 service_role secret 필요)
- 로그인 세션 기반 회원 접근 제어
- 추천 분석 기록 (SQLite; 배포 환경에서 영속성 보장 안 됨)

## Streamlit Community Cloud 배포
1. 이 저장소를 Streamlit Community Cloud에 연결합니다.
2. Main file path는 `app.py`로 지정합니다.
3. App settings → Secrets에 아래 설정을 추가합니다.

```toml
SUPABASE_URL = "https://YOUR_PROJECT_REF.supabase.co"
SUPABASE_ANON_KEY = "YOUR_SUPABASE_PUBLISHABLE_OR_ANON_KEY"
# Required only for server-side administrator member management
SUPABASE_SERVICE_ROLE_KEY = "YOUR_SUPABASE_SERVICE_ROLE_SECRET"
```

4. Supabase 대시보드 → Authentication → URL Configuration에서 Site URL을 배포된 Streamlit 앱 주소로 설정합니다.
5. Authentication → Providers → Email에서 이메일 가입 및 이메일 확인 정책을 설정합니다.
6. Supabase Authentication의 이메일 템플릿과 SMTP 설정을 운영 환경에 맞게 구성합니다.

키 주의사항:
- 일반 로그인에는 Supabase publishable/anon key를 사용합니다.
- 관리자 회원 관리 화면을 활성화하려면 service_role secret을 Streamlit Cloud의 서버 전용 Secrets에 SUPABASE_SERVICE_ROLE_KEY로 추가합니다.
- service_role secret은 GitHub 코드, 브라우저, 채팅, 공개 문서에 절대 커밋하거나 노출하지 마세요. 이 키는 관리자 서버 코드에서만 사용합니다.
- 비밀번호는 애플리케이션 DB에 저장하지 않습니다. Supabase Auth가 인증을 처리합니다.

## 실데이터 설정 (선택)
KIS API를 사용하려면 Secrets에 아래 항목을 추가합니다.

```toml
KIS_APP_KEY = "..."
KIS_APP_SECRET = "..."
KIS_BASE_URL = "https://openapi.koreainvestment.com:9443"
```

KIS 키가 없으면 데모 모드로 실행할 수 있습니다. 데모 데이터는 실제 시세가 아닙니다.

## 현재 회원/결제 범위
- 무료 회원가입, 로그인, 로그아웃, 비밀번호 재설정 요청은 Supabase 연결 후 활성화됩니다.
- 현재 구현은 기본 무료 회원 인증입니다. 유료 PRO 권한과 결제는 아직 활성화하지 않았습니다.
- 유료 구독 운영에는 별도 subscriptions 테이블, RLS 정책, 결제 제공자 웹훅(서버 검증), 취소/환불/만료 동기화가 필요합니다.
- SQLite 추천 이력은 Streamlit Cloud에서 영속 저장소가 아닙니다. 상용 운영 전 외부 PostgreSQL로 이전해야 합니다.

## 로컬 실행
```bash
pip install -r requirements.txt
streamlit run app.py
```

투자 유의: 이 서비스는 기술적 지표 기반 정보 제공 도구이며 투자자문·매매 권유·수익 보장을 제공하지 않습니다. 데모 모드 데이터는 가상 데이터입니다.
