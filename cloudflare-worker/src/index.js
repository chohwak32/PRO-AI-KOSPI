const STREAMLIT_APP = "https://chohwak32-pro-ai-kospi-app-ovo39e.streamlit.app";
const ADS_TXT = "google.com, pub-5984522447573948, DIRECT, f08c47fec0942fa0\\n";

const pages = {
  "/": {
    title: "PICKSTOCK AI | 국내 주식 데이터와 기술적 분석 학습",
    description: "국내 주식시장 데이터와 기술적 지표를 이해하기 위한 독립적인 정보·교육 사이트입니다.",
    body: `
      <section class="hero">
        <p class="eyebrow">KOREAN STOCK MARKET · DATA LITERACY</p>
        <h1>주식 데이터를 읽는 방법,<br>근거부터 차근차근.</h1>
        <p>PICKSTOCK AI는 국내 주식시장 공개 데이터와 기술적 지표의 의미를 설명하는 정보·교육 서비스입니다. 종목의 가격 흐름을 비교하고 데이터의 한계까지 함께 이해할 수 있도록 돕습니다.</p>
        <a class="primary" href="${STREAMLIT_APP}" target="_blank" rel="noopener noreferrer">분석 서비스 열기 <span aria-hidden="true">↗</span></a>
        <p class="small">분석 서비스는 별도의 Streamlit 웹 앱에서 제공됩니다.</p>
      </section>
      <section>
        <h2>이 사이트에서 확인할 수 있는 내용</h2>
        <div class="cards">
          <article><h3>기술적 지표 이해</h3><p>이동평균선, 거래량, RSI, MACD, 거래대금의 계산 방식과 해석상 주의점을 설명합니다.</p><a href="/guide">투자 학습 가이드 읽기 →</a></article>
          <article><h3>분석 방법과 데이터 기준</h3><p>분석 점수의 구성, 데이터 기준 시점, 외국인·기관 수급 데이터의 범위와 한계를 공개합니다.</p><a href="/method">분석 방법 확인 →</a></article>
          <article><h3>운영 정보와 정책</h3><p>서비스 운영 주체의 문의처, 개인정보 처리, 이용 조건 및 투자 위험 안내를 확인할 수 있습니다.</p><a href="/about">서비스 운영정보 →</a></article>
        </div>
      </section>
      <section>
        <h2>기술적 지표는 무엇을 알려줄까요?</h2>
        <p>이동평균선은 일정 기간 종가의 평균으로 가격 추세를 요약합니다. 거래량은 해당 기간에 체결된 주식 수를 나타내며, RSI는 최근 상승폭과 하락폭의 상대적 크기를 0~100으로 표현합니다. MACD는 두 지수이동평균의 차이를 이용해 추세와 모멘텀의 변화를 살펴봅니다.</p>
        <p>어떤 지표도 미래 가격이나 수익을 보장하지 않습니다. 횡보장에서는 오신호가 발생할 수 있고, 과거 가격을 이용하는 지표는 시장 변화보다 늦게 반응할 수 있습니다. 지표의 의미와 한계를 함께 이해하는 것이 중요합니다.</p>
        <a href="/guide">기초 개념 자세히 보기 →</a>
      </section>
      <section class="notice"><h2>투자 유의사항</h2><p>이 사이트와 PICKSTOCK AI 분석 앱은 일반 정보 및 교육 목적의 자료를 제공합니다. 투자자문이나 매수·매도 권유가 아니며, 점수와 순위는 수익률 또는 상승 가능성을 보장하지 않습니다. 투자 원금 손실이 발생할 수 있으므로 투자 전 기업 공시와 재무정보, 본인의 위험 감수 수준을 확인하세요.</p><a href="/risk">투자위험고지 읽기 →</a></section>`
  },
  "/guide": {
    title: "투자 학습 가이드 | PICKSTOCK AI",
    description: "이동평균선, 거래량, RSI, MACD와 거래대금의 기본 개념 및 한계.",
    body: `
      <section class="pagehead"><p class="eyebrow">LEARNING CENTER</p><h1>기술적 지표 기초 가이드</h1><p>차트에 표시되는 숫자와 선이 무엇을 뜻하는지 이해하기 위한 기초 자료입니다.</p></section>
      <article class="prose">
        <h2>1. 이동평균선</h2><p>이동평균선은 일정 기간의 종가를 평균한 값입니다. 5일선은 최근 5거래일, 20일선은 최근 20거래일의 평균 종가를 나타냅니다. 단기선과 장기선의 위치를 비교해 가격 흐름을 살펴볼 수 있지만, 과거 가격을 이용하므로 후행 지표라는 한계가 있습니다.</p>
        <h2>2. 거래량과 거래대금</h2><p>거래량은 일정 기간 체결된 주식 수이고 거래대금은 거래 가격을 반영한 거래 금액입니다. 거래량 증가는 참여가 활발해졌음을 나타낼 수 있지만 매수세만 늘었다는 뜻은 아닙니다. 매수와 매도 거래가 함께 반영되므로 가격 방향과 공시 등 배경 정보를 확인해야 합니다.</p>
        <h2>3. RSI</h2><p>RSI(상대강도지수)는 최근 상승폭과 하락폭의 상대적인 크기를 0~100으로 나타내는 모멘텀 지표입니다. 흔히 70 이상과 30 이하를 과열·침체 가능성을 살피는 참고 구간으로 사용하지만, 강한 추세에서는 해당 구간에 오래 머물 수 있습니다.</p>
        <h2>4. MACD</h2><p>MACD는 단기 지수이동평균과 장기 지수이동평균의 차이를 이용해 추세와 모멘텀을 살펴봅니다. MACD선과 시그널선의 교차는 참고 신호일 뿐이며, 횡보장에서는 잦은 교차와 오신호가 발생할 수 있습니다.</p>
        <h2>5. 여러 지표를 함께 읽기</h2><p>하나의 지표만으로 투자 결정을 내리기보다 가격 추세, 거래량, 모멘텀, 유동성, 기업의 재무상태와 공시를 함께 확인하는 것이 바람직합니다. 데이터 기준일과 공급원도 비교 전에 확인해야 합니다.</p>
        <h2>6. 기록과 위험 관리</h2><p>투자 전에는 투자 기간과 감당 가능한 손실 범위를 생각하고, 판단의 근거와 반대 근거를 기록해 두세요. 신용·미수·레버리지는 손실을 확대할 수 있습니다.</p>
        <p class="notice">이 자료는 일반 교육 자료이며 개인별 재무 상황을 고려한 조언이 아닙니다.</p>
      </article>`
  },
  "/method": {
    title: "분석 방법과 데이터 기준 | PICKSTOCK AI",
    description: "PICKSTOCK AI 기술적 스크리닝 점수와 데이터 범위에 대한 설명.",
    body: `
      <section class="pagehead"><p class="eyebrow">METHODOLOGY</p><h1>분석 방법과 데이터 기준</h1><p>분석 결과를 해석할 때 필요한 계산 항목과 데이터의 범위를 공개합니다.</p></section>
      <article class="prose">
        <h2>기술적 스크리닝 항목</h2><p>현재 분석 앱은 이동평균 추세(원점수 최대 20점), 거래량(20점), RSI(15점), MACD(15점), 거래대금(5점)을 이용합니다. 원점수 최대 75점을 비교 편의를 위해 100점 기준으로 환산해 표시합니다.</p>
        <h2>외국인·기관 수급</h2><p>데이터가 연결된 경우 KRX 기반 최근 5거래일 확정 순매수 방향을 최대 ±2점의 보조 점수로 제한 반영합니다. 이는 장중 실시간 추정 수급이 아닙니다. 수급 데이터가 없거나 확인되지 않으면 임의의 값으로 채우지 않습니다.</p>
        <h2>데이터 시점과 한계</h2><p>국내 종목의 일별 데이터와 한국투자증권 API 현재가 스냅샷은 기준 시점이 다를 수 있습니다. 휴장일, 공급원 장애, 수정주가 및 API 제한으로 값이 지연되거나 누락될 수 있습니다. 데모 모드 데이터는 가상 예시이며 실제 시세가 아닙니다.</p>
        <h2>점수의 의미</h2><p>점수와 순위는 선택한 기술적 조건을 비교하기 위한 스크리닝 값입니다. 목표 수익률, 상승 확률, 미래 가격 예측치가 아니며 실제 투자 성과가 검증되었다는 의미도 아닙니다.</p>
        <p><a href="${STREAMLIT_APP}" target="_blank" rel="noopener noreferrer">분석 웹 앱 열기 ↗</a></p>
      </article>`
  },
  "/about": {
    title: "서비스 소개 및 운영정보 | PICKSTOCK AI",
    description: "PICKSTOCK AI 서비스 목적, 운영 형태 및 문의 정보.",
    body: `
      <section class="pagehead"><p class="eyebrow">ABOUT</p><h1>서비스 소개 및 운영정보</h1></section>
      <article class="prose"><h2>서비스 소개</h2><p>PICKSTOCK AI는 국내 주식시장 공개 데이터와 기술적 지표를 이해하고 종목별 가격 흐름을 비교하도록 만든 정보·교육 서비스입니다. 이동평균선, 거래량, RSI, MACD, 거래대금 및 일부 확정 수급 데이터를 분석 앱에서 확인할 수 있습니다.</p>
      <h2>운영 정보</h2><ul><li>서비스명: PICKSTOCK AI</li><li>서비스 분야: 국내 주식시장 정보·기술적 지표 교육 및 커뮤니티</li><li>운영 형태: Cloudflare Pages/Workers 안내 사이트 및 Streamlit 웹 애플리케이션</li><li>문의 이메일: <a href="mailto:bluse323@gmail.com">bluse323@gmail.com</a></li></ul>
      <h2>문의</h2><p>서비스 기능, 오류, 개인정보 처리 관련 문의는 <a href="mailto:bluse323@gmail.com">bluse323@gmail.com</a>으로 보내 주세요. 이메일에 비밀번호, 인증 토큰, API 비밀키 등 비밀정보를 포함하지 마세요.</p>
      <p>사업자명·사업장 주소·대표 전화 등 별도 사업자 정보는 현재 확인되지 않아 임의로 기재하지 않았습니다.</p></article>`
  },
  "/risk": {
    title: "투자위험고지 | PICKSTOCK AI",
    description: "투자 손실 위험, 기술적 지표 및 데이터의 한계에 관한 안내.",
    body: `
      <section class="pagehead"><p class="eyebrow">RISK DISCLOSURE</p><h1>투자위험고지</h1></section>
      <article class="prose"><p class="notice"><strong>주식 투자는 원금 손실이 발생할 수 있으며 경우에 따라 투자 원금 전부를 잃을 수 있습니다.</strong></p>
      <ol><li>이 서비스는 일반 정보·교육 목적이며 투자자문, 투자일임, 금융상품 중개 또는 주문 실행 서비스를 제공하지 않습니다.</li><li>점수, 순위, 신호 및 설명은 매수·매도 권유가 아니며 수익을 보장하지 않습니다.</li><li>시장 데이터는 지연·누락·오류가 발생할 수 있고 공급원 및 기준 시점에 따라 값이 다를 수 있습니다.</li><li>이동평균선, RSI, MACD 등 기술적 지표는 과거 데이터에 기반하며 후행하거나 오신호를 낼 수 있습니다.</li><li>외국인·기관 수급과 일부 거시 지표가 모든 분석 점수에 반영되는 것은 아닙니다.</li><li>호가 스프레드, 거래량 부족, 가격 급변, 수수료 및 세금은 실제 투자 결과에 영향을 줍니다.</li><li>특정 종목·업종에 집중하거나 신용·미수·레버리지를 이용하면 손실이 커질 수 있습니다.</li><li>투자 전 기업 공시, 재무정보, 상품 구조와 본인의 투자 목적·기간·위험 감수 수준을 확인하세요.</li></ol>
      <p>데모 모드 데이터는 실제 시세가 아닌 가상 예시입니다. 데모 데이터에 근거해 실제 주문을 내리지 마세요.</p></article>`
  },
  "/privacy": {
    title: "개인정보처리방침 | PICKSTOCK AI",
    description: "PICKSTOCK AI 개인정보 처리 목적, 항목, 보유기간 및 문의 방법.",
    body: `
      <section class="pagehead"><p class="eyebrow">PRIVACY</p><h1>개인정보처리방침</h1><p>게시일: 2026년 12월 21일</p></section>
      <article class="prose"><h2>1. 처리 정보와 목적</h2><p>회원 인증 기능 이용 시 이메일 주소, 인증 식별자 및 로그인 세션 정보가 회원가입·로그인·계정 보호를 위해 처리될 수 있습니다. 이용자가 입력한 닉네임, 게시글, 댓글 및 작성 시각은 프로필 표시와 커뮤니티 운영에 사용됩니다.</p>
      <h2>2. 이용하는 외부 서비스</h2><p>웹 안내 페이지 제공에 Cloudflare, 분석 앱 호스팅에 Streamlit Community Cloud, 회원 인증 및 게시판 저장에 Supabase를 사용할 수 있습니다. 시장 데이터 조회에는 설정에 따라 KRX 관련 데이터 서비스, FinanceDataReader 및 한국투자증권 API 등이 사용될 수 있습니다. 각 사업자의 처리 방식은 해당 사업자의 공식 정책과 서비스 설정을 따릅니다.</p>
      <h2>3. 보유 및 이용 기간</h2><p>회원 정보와 게시판 데이터는 서비스 운영 목적 및 각 저장소 설정에 따라 보유됩니다. 계정 또는 게시물 삭제 요청은 운영자가 확인 가능한 범위에서 처리합니다. 법령상 보존 의무가 적용되는 경우 해당 기간 동안 보관될 수 있습니다.</p>
      <h2>4. 제3자 제공 및 처리 위탁</h2><p>서비스는 법적 근거나 이용자 동의 없이 개인정보를 임의로 판매하지 않습니다. 호스팅, 인증, 데이터 조회 등 운영에 필요한 외부 사업자가 정보를 처리할 수 있습니다.</p>
      <h2>5. 쿠키 및 광고</h2><p>외부 호스팅·인증 서비스는 보안, 세션 유지 및 서비스 제공을 위해 쿠키 또는 유사 기술을 사용할 수 있습니다. Google AdSense 등 광고 서비스를 도입하는 경우 광고 쿠키, 맞춤형 광고 선택권 및 제3자 사업자 관련 내용을 확인해 본 방침을 갱신합니다.</p>
      <h2>6. 이용자의 권리</h2><p>이용자는 본인 정보의 열람, 정정, 삭제 및 처리 관련 문의를 요청할 수 있습니다. 본인 확인이 필요할 수 있으며 법령 또는 보안상 제한 사유가 있는 경우 그 사유를 안내합니다.</p>
      <h2>7. 아동의 개인정보</h2><p>서비스는 미성년자를 대상으로 설계된 서비스가 아닙니다. 보호자 동의가 필요한 정보 처리 상황이 확인되면 관련 법령에 따라 조치합니다.</p>
      <h2>8. 방침 변경 및 문의</h2><p>서비스 기능, 데이터 처리 방식 또는 관련 법령이 변경되면 이 페이지를 갱신합니다. 개인정보 관련 문의는 <a href="mailto:bluse323@gmail.com">bluse323@gmail.com</a>으로 보내 주세요.</p></article>`
  },
  "/terms": {
    title: "이용약관 | PICKSTOCK AI",
    description: "PICKSTOCK AI 서비스 이용 조건 및 책임 범위.",
    body: `
      <section class="pagehead"><p class="eyebrow">TERMS</p><h1>서비스 이용약관</h1><p>게시일: 2026년 12월 21일</p></section>
      <article class="prose"><h2>제1조 목적</h2><p>본 약관은 PICKSTOCK AI가 제공하는 국내 주식시장 정보, 기술적 지표 교육 및 커뮤니티 기능의 이용에 관한 기본 사항을 정합니다.</p>
      <h2>제2조 서비스의 성격</h2><p>서비스는 일반 정보·교육 목적의 도구입니다. 투자자문업, 투자일임업, 금융상품 중개 또는 주문 실행 서비스를 제공하지 않습니다. 점수·순위·신호는 자동 계산 결과이며 특정 금융상품의 매수·매도 권유가 아닙니다.</p>
      <h2>제3조 회원 및 계정</h2><p>회원 기능 이용자는 정확한 정보를 입력하고 계정 접근 정보를 안전하게 관리해야 합니다. 계정을 타인과 공유하거나 타인의 계정을 무단 이용해서는 안 됩니다.</p>
      <h2>제4조 이용자 준수사항</h2><p>이용자는 관련 법령과 약관을 준수해야 하며 타인의 권리 침해, 허위 정보 유포, 사기 홍보, 스팸·도배, 악성코드 배포 및 서비스 운영 방해 행위를 해서는 안 됩니다.</p>
      <h2>제5조 게시물 관리</h2><p>게시물과 댓글의 책임은 작성자에게 있습니다. 운영자는 불법·권리침해·광고 도배·개인정보 노출 등 부적절한 게시물을 관리할 수 있습니다.</p>
      <h2>제6조 데이터와 책임</h2><p>시장 데이터는 외부 공급원과 네트워크 상태에 따라 지연·누락·오류가 발생할 수 있습니다. 운영자는 합리적인 주의를 기울여 정보를 제공하지만 완전성, 정확성, 적시성 또는 특정 목적 적합성을 보증하지 않습니다. 법령상 허용되는 범위에서 이용자의 투자 결정과 결과에 대한 책임은 이용자에게 있습니다.</p>
      <h2>제7조 문의</h2><p>약관 관련 문의는 <a href="mailto:bluse323@gmail.com">bluse323@gmail.com</a>으로 보내 주세요.</p></article>`
  }
};

function escapeHtml(value) {
  return String(value).replace(/[&<>"']/g, (ch) => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"
  })[ch]);
}

function renderPage(path) {
  const page = pages[path];
  if (!page) return null;
  const nav = [
    ["/", "홈"], ["/guide", "투자 학습 가이드"],
    ["/method", "분석 방법"], ["/about", "서비스 소개"]
  ];
  const navHtml = nav.map(([href, label]) =>
    `<a href="${href}"${href === path ? ' aria-current="page"' : ""}>${label}</a>`
  ).join("");
  const footer = `
    <footer><div class="footer-inner">
      <strong>PICKSTOCK AI</strong>
      <p>국내 주식시장 정보와 기술적 지표 교육</p>
      <nav aria-label="정책 및 운영정보">
        <a href="/about">서비스 소개·문의</a><a href="/privacy">개인정보처리방침</a>
        <a href="/terms">이용약관</a><a href="/risk">투자위험고지</a>
      </nav>
      <small>© 2026 PICKSTOCK AI. 정보 제공 및 교육 목적의 서비스입니다.</small>
    </div></footer>`;
  const html = `<!doctype html><html lang="ko"><head>
    <meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
    <title>${escapeHtml(page.title)}</title><meta name="description" content="${escapeHtml(page.description)}">
    <meta name="robots" content="index,follow"><meta name="theme-color" content="#0b1423">
    <link rel="canonical" href="https://pickstockai.com.de${path}">
    <style>
      :root{color-scheme:dark}*{box-sizing:border-box}body{margin:0;background:#0b1423;color:#eaf0f8;font-family:Arial,"Noto Sans KR",sans-serif;line-height:1.75}
      a{color:#75d9bd;text-decoration:underline;text-underline-offset:3px}a:hover{color:#b4f2df}
      header{border-bottom:1px solid #26364b;background:#0e1a2b} .navwrap{max-width:1040px;margin:auto;padding:14px 22px;display:flex;align-items:center;justify-content:space-between;gap:18px}
      .brand{font-weight:800;color:#fff;text-decoration:none;font-size:20px;letter-spacing:.03em}.nav{display:flex;gap:18px;flex-wrap:wrap}.nav a{font-size:14px;color:#c8d4e3}
      main{max-width:1000px;margin:0 auto;padding:34px 22px 70px}.hero,.pagehead{padding:34px;border:1px solid #2a405b;border-radius:20px;background:linear-gradient(120deg,#172d46,#101c2e);margin-bottom:28px}
      .eyebrow{font-size:12px;letter-spacing:.16em;font-weight:800;color:#62dcb8}.hero h1,.pagehead h1{font-size:clamp(30px,5vw,46px);line-height:1.25;margin:12px 0;color:#fff}.hero p,.pagehead p{color:#bfccdc}
      .primary{display:inline-block;margin-top:12px;padding:11px 18px;border-radius:9px;background:#6ee0bc;color:#092018;text-decoration:none;font-weight:800}.small{font-size:13px!important}
      section{margin:30px 0}.cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:16px}.cards article{padding:20px;border:1px solid #293b53;border-radius:14px;background:#111f32}.cards h3{margin-top:0;color:#fff}
      h2{font-size:24px;color:#fff;margin:28px 0 10px}h3{font-size:19px}.prose{max-width:820px}.prose h2{font-size:21px;margin-top:30px}.prose p,.prose li,section p{color:#c7d2e0}
      .notice{padding:20px;border-left:3px solid #e7bf69;background:#182437;border-radius:8px}.notice h2{margin-top:0}
      footer{border-top:1px solid #26364b;background:#09111e}.footer-inner{max-width:1000px;margin:auto;padding:28px 22px;color:#aebdd0}.footer-inner nav{display:flex;gap:16px;flex-wrap:wrap;margin:12px 0}.footer-inner nav a{font-size:14px}.footer-inner small{font-size:12px}
      @media(max-width:650px){.navwrap{align-items:flex-start;flex-direction:column}.nav{gap:10px 15px}.hero,.pagehead{padding:24px}main{padding-top:22px}}
    </style></head><body><header><div class="navwrap"><a class="brand" href="/">✦ PICKSTOCK AI</a><nav class="nav" aria-label="주요 메뉴">${navHtml}</nav></div></header>
    <main>${page.body}</main>${footer}</body></html>`;
  return new Response(html, {status:200,headers:{
    "content-type":"text/html; charset=utf-8",
    "cache-control":"public, max-age=300",
    "x-content-type-options":"nosniff",
    "referrer-policy":"strict-origin-when-cross-origin"
  }});
}

export default {
  async fetch(request) {
    const url = new URL(request.url);
    if (request.method !== "GET" && request.method !== "HEAD") {
      return new Response("Method Not Allowed", {status:405,headers:{"allow":"GET, HEAD"}});
    }
    if (url.pathname === "/ads.txt") {
      return new Response(ADS_TXT, {status:200,headers:{
        "content-type":"text/plain; charset=utf-8",
        "cache-control":"public, max-age=3600",
        "x-content-type-options":"nosniff"
      }});
    }
    const response = renderPage(url.pathname.replace(/\\/$/, "") || "/");
    if (response) {
      if (request.method === "HEAD") return new Response(null,{status:200,headers:response.headers});
      return response;
    }
    return new Response("페이지를 찾을 수 없습니다. <a href='/'>홈으로 이동</a>",{
      status:404,headers:{"content-type":"text/html; charset=utf-8","x-content-type-options":"nosniff"}
    });
  }
};
