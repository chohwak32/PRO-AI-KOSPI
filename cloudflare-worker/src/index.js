const STREAMLIT_APP = "https://chohwak32-pro-ai-kospi-app-ovo39e.streamlit.app";
const ADS_TXT = "google.com, pub-5984522447573948, DIRECT, f08c47fec0942fa0\n";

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
      <section>
        <h2>주식 투자 학습 자료</h2>
        <p>지표 이름을 아는 것에서 한 걸음 더 나아가 계산 원리와 실제 해석의 한계를 확인해 보세요. RSI, MACD, 이동평균선, 거래량, 투자자별 수급 등 주제를 독립적인 학습 글로 정리했습니다.</p>
        <div class="cards">
          <article><h3>RSI 지표란?</h3><p>상대강도지수의 계산과 70·30 기준을 이해합니다.</p><a href="/learn/rsi">RSI 자세히 읽기 →</a></article>
          <article><h3>MACD 보는 방법</h3><p>MACD선과 시그널선, 히스토그램을 알아봅니다.</p><a href="/learn/macd">MACD 자세히 읽기 →</a></article>
          <article><h3>외국인·기관 수급</h3><p>투자자별 매매 동향과 데이터 시점을 확인합니다.</p><a href="/learn/foreign-flow">수급 자료 읽기 →</a></article>
        </div>
        <p><a href="/learn">전체 투자 학습 자료 보기 →</a></p>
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
        <h2>6. 지표를 함께 해석하는 가상 사례</h2><p>아래는 지표를 읽는 순서를 설명하기 위한 가상 예시이며 실제 종목이나 과거 수익 사례가 아닙니다. 어떤 종목의 종가가 5일 이동평균선과 20일 이동평균선 위에 있고 두 선이 상승 중이라면 단기·중기 가격 흐름이 강해졌는지 살펴볼 수 있습니다. 같은 기간 거래량이 평소보다 늘었다면 시장 참여가 활발해졌을 가능성을 확인하되, 거래량만으로 매수 우위라고 단정하지 않습니다.</p><p>이때 RSI가 70을 넘었다면 강한 상승 모멘텀과 단기 과열 가능성을 함께 고려합니다. MACD가 시그널선 위에 있더라도 횡보장에서는 신호가 반복해서 바뀔 수 있습니다. 마지막으로 기업 공시, 실적, 업종 흐름과 데이터 기준일을 확인해야 합니다. 서로 다른 지표가 같은 방향을 가리켜도 미래 가격을 보장하지 않습니다.</p>
        <h2>7. 분석 결과를 확인하는 체크리스트</h2><ul><li>데이터가 어느 거래일 기준인지 확인합니다.</li><li>가격 추세와 거래량이 같은 방향인지 살펴봅니다.</li><li>RSI·MACD는 단독 신호가 아닌 보조 정보로 해석합니다.</li><li>기업 공시와 재무정보, 거래정지·관리종목 여부 등 별도 위험 요인을 확인합니다.</li><li>투자 기간과 감당 가능한 손실 범위를 미리 정하고 판단 근거를 기록합니다.</li></ul>
        <h2>8. 기록과 위험 관리</h2><p>투자 전에는 투자 기간과 감당 가능한 손실 범위를 생각하고, 판단의 근거와 반대 근거를 기록해 두세요. 신용·미수·레버리지는 손실을 확대할 수 있습니다.</p>
        <p class="notice">이 자료는 일반 교육 자료이며 개인별 재무 상황을 고려한 조언이 아닙니다. 예시는 학습용 가상 상황으로 실제 투자 성과를 나타내지 않습니다.</p>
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
        <h2>가상 점수 계산 예시</h2><p>계산 구조를 설명하기 위한 가상 예시입니다. 한 종목이 이동평균 추세 20점 만점 중 16점, 거래량 20점 중 12점, RSI 15점 중 9점, MACD 15점 중 10점, 거래대금 5점 중 4점을 받았다고 가정하면 원점수 합계는 51점/75점입니다. 이를 100점 기준으로 환산하면 68점입니다. 수급 보조 점수가 적용되는 경우에도 제한된 보정값일 뿐이며, 실제 앱의 해당 시점 데이터나 특정 종목의 평가 결과를 뜻하지 않습니다.</p><p>점수는 입력 데이터와 계산 조건에 따라 달라질 수 있습니다. 결측 데이터, 거래일 차이, 시장 급변, 데이터 공급원 변경은 결과에 영향을 줄 수 있으므로 점수만으로 투자 결정을 내리지 마세요.</p>
        <h2>결과를 확인할 때 유의할 점</h2><ul><li>분석 기준일과 현재 시세의 시점이 일치하는지 확인합니다.</li><li>데모 모드 여부와 데이터 누락 여부를 확인합니다.</li><li>점수 구성 항목과 각 항목의 배점을 함께 읽습니다.</li><li>공시·재무정보·시장 상황 등 점수에 포함되지 않은 요인을 별도로 확인합니다.</li></ul>
        <p><a href="${STREAMLIT_APP}" target="_blank" rel="noopener noreferrer">분석 웹 앱 열기 ↗</a></p>
      </article>`
  },

  "/learn": {
    title: "주식 투자 학습 자료 모음 | PICKSTOCK AI",
    description: "RSI, MACD, 이동평균선, 거래량, 거래대금과 투자 위험 관리에 관한 주식 학습 자료.",
    body: `
      <section class="pagehead"><p class="eyebrow">STOCK LEARNING LIBRARY</p><h1>주식 데이터 학습 자료</h1><p>주식시장과 기술적 지표를 이해하기 위한 독립적인 학습 콘텐츠입니다. 각 주제의 개념, 계산 원리, 활용 예시와 한계를 함께 설명합니다.</p></section>
      <section><h2>기술적 지표와 시장 데이터</h2><div class="cards">
        <article><h3>RSI 지표 이해하기</h3><p>상대강도지수의 계산 원리와 과매수·과매도 구간의 해석상 주의점을 알아봅니다.</p><a href="/learn/rsi">RSI 학습하기 →</a></article>
        <article><h3>MACD 보는 방법</h3><p>MACD선, 시그널선, 히스토그램과 교차 신호를 이해합니다.</p><a href="/learn/macd">MACD 학습하기 →</a></article>
        <article><h3>이동평균선 읽기</h3><p>5일·20일·60일 이동평균선의 의미와 추세 해석 방법을 설명합니다.</p><a href="/learn/moving-average">이동평균선 학습하기 →</a></article>
        <article><h3>거래량 분석</h3><p>거래량의 의미와 가격 변화에 따른 해석 방법을 살펴봅니다.</p><a href="/learn/volume">거래량 학습하기 →</a></article>
        <article><h3>외국인 순매수</h3><p>투자자별 순매수 데이터의 의미와 집계 시점을 알아봅니다.</p><a href="/learn/foreign-flow">외국인 수급 학습하기 →</a></article>
        <article><h3>기관 순매수</h3><p>기관 투자자별 매매 흐름과 데이터 해석 시 유의점을 살펴봅니다.</p><a href="/learn/institution-flow">기관 수급 학습하기 →</a></article>
        <article><h3>거래대금 이해하기</h3><p>거래량과 거래대금의 차이, 유동성 판단의 기초를 알아봅니다.</p><a href="/learn/trading-value">거래대금 학습하기 →</a></article>
        <article><h3>골든크로스란?</h3><p>이동평균선 교차의 의미와 후행 신호의 한계를 설명합니다.</p><a href="/learn/golden-cross">골든크로스 학습하기 →</a></article>
        <article><h3>코스피와 코스닥</h3><p>두 시장의 구성과 시장 지표를 비교하는 기초를 익힙니다.</p><a href="/learn/kospi-kosdaq">시장 구분 학습하기 →</a></article>
        <article><h3>기술적 분석의 한계</h3><p>오신호, 데이터 지연, 변동성 및 위험 관리의 중요성을 살펴봅니다.</p><a href="/learn/technical-analysis-risk">분석의 한계 학습하기 →</a></article>
      </div></section>
      <section class="notice"><h2>학습 자료 이용 안내</h2><p>이 콘텐츠는 일반적인 금융·투자 교육을 위한 자료이며 개인별 투자 조언이나 특정 종목의 매수·매도 권유가 아닙니다. 실제 투자 전에는 기업 공시, 재무정보, 거래 비용과 본인의 위험 감수 수준을 확인하세요.</p><a href="/risk">투자위험고지 읽기 →</a></section>`
  },
  "/learn/rsi": {
    title: "RSI 지표란? 계산과 해석 방법 | PICKSTOCK AI",
    description: "RSI 상대강도지수의 계산 개념, 70·30 기준의 의미와 추세장에서의 한계를 설명합니다.",
    body: `
      <section class="pagehead"><p class="eyebrow">TECHNICAL INDICATORS</p><h1>RSI 지표란? 계산과 해석 방법</h1><p>RSI(Relative Strength Index)는 일정 기간의 상승폭과 하락폭을 비교해 가격 움직임의 상대적 강도를 0에서 100 사이 값으로 나타내는 모멘텀 지표입니다.</p></section>
      <article class="prose">
        <h2>RSI가 측정하는 것</h2><p>RSI는 최근 가격 변화에서 평균 상승폭이 평균 하락폭에 비해 얼마나 큰지를 요약합니다. 일반적으로 14기간 설정이 널리 사용되지만, 기간을 짧게 설정하면 변화에 민감해지고 길게 설정하면 움직임이 완만해질 수 있습니다.</p>
        <h2>계산의 기본 개념</h2><p>상대강도(RS)는 평균 상승폭을 평균 하락폭으로 나눈 값입니다. RSI는 100에서 100을 1+RS로 나눈 값을 빼는 방식으로 산출합니다. 실제 차트 서비스는 초기 평균값과 이후 갱신에 평활화 방식을 사용할 수 있으므로 플랫폼별 계산값이 조금 다를 수 있습니다.</p>
        <h2>70과 30은 절대적인 매매 기준이 아닙니다</h2><p>RSI 70 이상은 과매수 가능성, 30 이하는 과매도 가능성을 살펴보는 관행적인 참고 구간입니다. 그러나 과매수는 가격이 반드시 하락한다는 뜻이 아니며 과매도 역시 반드시 반등한다는 의미가 아닙니다. 강한 상승 추세에서는 RSI가 높은 수준을 유지할 수 있고, 하락 추세에서는 낮은 수준에 오래 머물 수 있습니다.</p>
        <h2>다른 정보와 함께 해석하기</h2><p>RSI를 읽을 때는 가격 추세, 거래량, 지지·저항 구간, 기업 공시와 시장 상황을 함께 확인합니다. RSI가 상승하더라도 주가가 하락 중일 수 있으며, 지표의 움직임과 가격의 방향이 어긋나는 다이버전스도 단독으로 추세 전환을 확정하지 않습니다.</p>
        <h2>간단한 학습 예시</h2><p>가상의 종목에서 RSI가 75로 표시되었다고 가정해 보겠습니다. 이 값은 최근 상승 모멘텀이 강했음을 나타낼 수 있지만, 매도 신호로 단정할 수 없습니다. 가격이 장기 상승 추세인지, 거래량이 동반되는지, 실적 발표나 공시가 있었는지 추가로 살펴야 합니다.</p>
        <h2>확인 체크리스트</h2><ul><li>RSI 계산 기간과 데이터 기준일을 확인합니다.</li><li>현재 시장이 상승·하락·횡보 중 어느 국면인지 살펴봅니다.</li><li>70·30 구간을 자동 매매 신호로 취급하지 않습니다.</li><li>거래량과 기업·시장 정보를 함께 검토합니다.</li></ul>
        <p class="notice">이 글은 지표 교육을 위한 설명이며 특정 종목에 대한 투자 조언이 아닙니다. RSI는 과거 가격을 기반으로 하며 미래 수익을 보장하지 않습니다.</p><p><a href="/learn">다른 학습 자료 보기 →</a></p>
      </article>`
  },
  "/learn/macd": {
    title: "MACD 보는 방법과 골든크로스 해석 | PICKSTOCK AI",
    description: "MACD선, 시그널선, 히스토그램의 의미와 교차 신호의 활용상 한계를 설명합니다.",
    body: `
      <section class="pagehead"><p class="eyebrow">TECHNICAL INDICATORS</p><h1>MACD 보는 방법</h1><p>MACD는 두 지수이동평균의 차이를 이용해 가격 추세와 모멘텀 변화를 살펴보는 지표입니다.</p></section>
      <article class="prose">
        <h2>MACD의 구성</h2><p>일반적인 MACD는 12기간 지수이동평균에서 26기간 지수이동평균을 뺀 값으로 계산합니다. 시그널선은 MACD의 9기간 지수이동평균이며, 히스토그램은 MACD와 시그널선의 차이를 막대 형태로 나타냅니다. 이 숫자는 널리 쓰이는 기본 설정이며 분석 목적에 따라 달라질 수 있습니다.</p>
        <h2>MACD선과 시그널선</h2><p>MACD선이 시그널선을 위로 통과하는 교차는 상승 모멘텀 변화의 가능성을 살펴보는 신호로, 아래로 통과하는 교차는 하락 모멘텀 가능성을 살펴보는 신호로 해석되곤 합니다. 다만 교차는 과거 가격을 반영한 결과이므로 가격 움직임보다 늦게 나타날 수 있습니다.</p>
        <h2>히스토그램 읽기</h2><p>히스토그램의 막대가 커지는지 작아지는지 살펴보면 두 선 사이의 간격 변화, 즉 모멘텀 변화의 단서를 얻을 수 있습니다. 막대가 줄어든다고 가격이 즉시 반전한다는 뜻은 아닙니다.</p>
        <h2>횡보장에서 발생하는 오신호</h2><p>가격이 좁은 범위에서 오르내리는 횡보장에서는 MACD선과 시그널선이 반복해서 교차할 수 있습니다. 이를 모두 추세 전환으로 해석하면 잦은 거래와 비용이 발생할 수 있습니다. 가격 구조와 거래량, 시장 환경을 함께 확인해야 합니다.</p>
        <h2>가상 해석 사례</h2><p>가상의 종목에서 MACD선이 시그널선을 상향 돌파하고 히스토그램이 음수 영역에서 줄어들고 있다고 가정해 보겠습니다. 이는 하락 모멘텀이 약해지는지 관찰할 단서일 수 있습니다. 실제 판단에서는 주가가 주요 이동평균선 위에 있는지, 거래량과 시장 지수 흐름이 어떤지 함께 검토합니다.</p>
        <h2>확인할 사항</h2><ul><li>차트 주기와 MACD 설정값을 확인합니다.</li><li>교차 신호가 발생한 뒤 가격이 어떻게 움직였는지 살펴봅니다.</li><li>횡보장인지 추세장인지 구분하려고 노력합니다.</li><li>MACD 하나만으로 매수·매도를 결정하지 않습니다.</li></ul>
        <p class="notice">MACD는 과거 가격을 바탕으로 한 보조지표이며 미래 가격을 예측하거나 수익을 보장하지 않습니다.</p><p><a href="/learn">다른 학습 자료 보기 →</a></p>
      </article>`
  },
  "/learn/moving-average": {
    title: "이동평균선 보는 방법: 5일·20일·60일선 | PICKSTOCK AI",
    description: "단기·중기·장기 이동평균선의 계산과 추세 해석, 후행성에 대해 설명합니다.",
    body: `
      <section class="pagehead"><p class="eyebrow">PRICE TREND</p><h1>이동평균선 보는 방법</h1><p>이동평균선은 일정 기간의 종가를 평균해 가격 흐름을 부드럽게 보여주는 대표적인 추세 지표입니다.</p></section>
      <article class="prose">
        <h2>이동평균선의 계산</h2><p>단순 이동평균은 선택한 기간의 종가를 더한 뒤 기간 수로 나눈 값입니다. 매 거래일 새로운 종가가 들어오면 가장 오래된 종가는 계산에서 빠집니다. 지수이동평균은 최근 가격에 더 큰 가중치를 주는 방식입니다.</p>
        <h2>5일·20일·60일선의 일반적 용도</h2><p>5일선은 짧은 기간의 움직임, 20일선은 대략 한 달 거래일의 흐름, 60일선은 중기적인 흐름을 살펴볼 때 자주 사용됩니다. 시장 참여자마다 기간의 의미와 활용 방식은 다를 수 있습니다.</p>
        <h2>선의 기울기와 배열</h2><p>이동평균선의 기울기가 상승하는지 하락하는지, 단기선이 장기선 위에 있는지 등을 관찰해 추세를 요약할 수 있습니다. 그러나 선이 정배열이라고 해서 이후에도 상승이 이어진다고 보장할 수 없으며, 급격한 가격 변화 뒤에는 선이 늦게 반응할 수 있습니다.</p>
        <h2>지지와 저항으로 볼 때의 주의점</h2><p>일부 투자자는 이동평균선을 지지 또는 저항의 참고 구간으로 봅니다. 실제 가격은 선을 일시적으로 돌파하거나 여러 차례 오갈 수 있으므로 한 번의 접촉만으로 매매 결정을 내리는 것은 위험합니다.</p>
        <h2>가상 사례</h2><p>가상의 주가가 20일선 위에서 움직이고 20일선도 완만하게 상승한다고 가정하면 단기 가격이 중기 평균보다 높은 상태라고 설명할 수 있습니다. 이 정보만으로 기업 가치나 적정 주가를 판단할 수는 없습니다. 실적, 재무상태, 공시와 시장 환경도 함께 확인해야 합니다.</p>
        <h2>활용 체크리스트</h2><ul><li>일봉·주봉 등 차트 주기를 확인합니다.</li><li>각 이동평균선의 기간 설정을 확인합니다.</li><li>가격과 선의 위치뿐 아니라 선의 기울기도 관찰합니다.</li><li>이동평균선이 후행 지표라는 점을 기억합니다.</li></ul>
        <p class="notice">이동평균선은 과거 가격의 평균이며 미래 가격이나 투자 성과를 보장하지 않습니다.</p><p><a href="/learn">다른 학습 자료 보기 →</a></p>
      </article>`
  },
  "/learn/volume": {
    title: "주식 거래량 분석 방법과 주의점 | PICKSTOCK AI",
    description: "거래량의 정의, 가격과 거래량의 관계, 평균 거래량 및 해석상 주의점을 설명합니다.",
    body: `
      <section class="pagehead"><p class="eyebrow">MARKET DATA</p><h1>주식 거래량 분석 방법</h1><p>거래량은 일정 기간 동안 체결된 주식 수를 나타내며 시장 참여 정도를 이해하는 데 참고할 수 있습니다.</p></section>
      <article class="prose">
        <h2>거래량이란?</h2><p>거래량은 정해진 시간 동안 매매가 체결된 주식 수의 합계입니다. 매수자와 매도자가 거래를 체결해야 거래량이 기록되므로 거래량 증가만으로 매수세가 우세하다고 단정할 수 없습니다.</p>
        <h2>평균 거래량과 비교하기</h2><p>당일 거래량을 최근 20거래일 평균 등과 비교하면 평소보다 거래가 활발했는지 살펴볼 수 있습니다. 다만 거래일의 경과 시간, 시장 휴장, 기업 이벤트와 종목의 유동성을 고려해야 공정한 비교가 가능합니다.</p>
        <h2>가격 움직임과 함께 보기</h2><p>가격 상승과 거래량 증가가 함께 나타나면 참여가 확대된 상황일 수 있습니다. 가격 하락과 거래량 증가 역시 매도 거래가 활발했을 가능성을 보여줍니다. 그러나 거래량은 체결 규모를 보여줄 뿐 거래 참여자의 의도나 향후 방향을 직접 알려주지는 않습니다.</p>
        <h2>거래량이 적은 종목의 위험</h2><p>거래량이 적으면 원하는 가격에 거래하기 어렵고 매수·매도 호가 차이가 커질 수 있습니다. 큰 주문은 가격에 영향을 줄 수 있으며, 급변 상황에서 매도 자체가 어려워질 수 있습니다.</p>
        <h2>확인 체크리스트</h2><ul><li>같은 종목의 과거 평균 거래량과 비교합니다.</li><li>가격 방향과 거래량 변화를 함께 살펴봅니다.</li><li>거래대금과 호가 스프레드도 확인합니다.</li><li>거래량 급증의 원인이 된 공시나 이벤트가 있는지 확인합니다.</li></ul>
        <p class="notice">거래량은 시장 활동의 한 지표이며 매수·매도 방향이나 미래 수익을 보장하지 않습니다.</p><p><a href="/learn">다른 학습 자료 보기 →</a></p>
      </article>`
  },
  "/learn/foreign-flow": {
    title: "외국인 순매수란? 투자자별 수급 데이터 읽기 | PICKSTOCK AI",
    description: "외국인 순매수와 순매도, 일별 확정 수급 데이터의 의미와 해석상 한계를 안내합니다.",
    body: `
      <section class="pagehead"><p class="eyebrow">INVESTOR FLOW</p><h1>외국인 순매수 데이터 읽는 법</h1><p>투자자별 매매 동향은 특정 기간에 투자자 유형별 매수와 매도 금액 또는 수량의 차이를 요약한 자료입니다.</p></section>
      <article class="prose">
        <h2>순매수와 순매도의 뜻</h2><p>일반적으로 순매수는 해당 기간 매수 규모가 매도 규모보다 큰 상태를, 순매도는 매도 규모가 매수 규모보다 큰 상태를 말합니다. 통계가 금액 기준인지 수량 기준인지, 시장 전체인지 특정 시장·종목인지 확인해야 합니다.</p>
        <h2>외국인 수급을 해석할 때</h2><p>외국인 투자자의 순매수는 시장 참여 흐름을 파악하는 참고 자료입니다. 그러나 외국인 투자자 전체가 동일한 판단을 하는 것은 아니며, 현물·선물·ETF 등 투자 수단과 환율, 헤지 거래가 함께 작용할 수 있습니다.</p>
        <h2>기간과 데이터 확정 여부</h2><p>하루의 순매수만으로 지속적인 추세를 판단하기 어렵습니다. 여러 거래일의 누적 흐름을 살펴보되, 데이터가 장중 잠정치인지 거래 종료 후 확정치인지 구분해야 합니다. 공급원에 따라 발표 시점과 집계 기준이 다를 수 있습니다.</p>
        <h2>가격과 함께 확인하기</h2><p>외국인 순매수가 나타난 날 주가가 하락할 수도 있습니다. 다른 투자자 유형의 매매, 시장 지수, 업종 흐름, 거래대금 및 기업 공시를 함께 확인해야 합니다.</p>
        <h2>실무 체크리스트</h2><ul><li>수량 기준인지 금액 기준인지 확인합니다.</li><li>거래일과 집계 범위를 확인합니다.</li><li>장중 잠정 데이터와 장 마감 확정 데이터를 구분합니다.</li><li>단기 수급을 미래 주가의 확정 신호로 해석하지 않습니다.</li></ul>
        <p class="notice">투자자별 수급은 과거 매매 동향이며 외국인의 향후 투자 방향이나 주가 상승을 보장하지 않습니다.</p><p><a href="/learn">다른 학습 자료 보기 →</a></p>
      </article>`
  },
  "/learn/institution-flow": {
    title: "기관 순매수란? 기관 투자자 수급 이해하기 | PICKSTOCK AI",
    description: "기관 순매수의 의미, 기관 유형과 기간별 수급 데이터 해석 시 유의점을 설명합니다.",
    body: `
      <section class="pagehead"><p class="eyebrow">INVESTOR FLOW</p><h1>기관 순매수 데이터 읽는 법</h1><p>기관 투자자의 매매 동향은 시장의 수급 구조를 살펴볼 때 활용되는 여러 데이터 중 하나입니다.</p></section>
      <article class="prose">
        <h2>기관 투자자란?</h2><p>시장 통계에서 기관은 금융투자, 보험, 투신, 은행, 연기금 등 여러 투자자 범주를 포함할 수 있습니다. 구체적인 분류와 표시 방식은 데이터 공급원의 기준을 확인해야 합니다.</p>
        <h2>기관 순매수의 의미</h2><p>정해진 기간 동안 기관 범주의 매수 규모에서 매도 규모를 뺀 값이 순매수입니다. 순매수 규모가 양수라고 해서 모든 기관이 매수한 것은 아니며, 일부 기관의 거래가 전체 합계에 큰 영향을 줄 수 있습니다.</p>
        <h2>기관 유형별 차이</h2><p>연기금, 자산운용사, 금융투자회사 등은 운용 목적과 투자 기간, 위험 관리 기준이 다를 수 있습니다. 기관 전체 합계만 보면 내부의 상반된 거래 흐름이 가려질 수 있습니다.</p>
        <h2>데이터 시점 확인</h2><p>장중 추정치와 장 마감 후 확정치는 다를 수 있습니다. 분석에 사용된 자료의 기준일, 단위, 시장 구분, 수정 여부를 확인하고 서로 다른 공급원의 값을 무조건 합산하지 않도록 합니다.</p>
        <h2>다른 정보와 결합하기</h2><p>기관 수급은 가격 추세, 거래량, 외국인 수급, 기업 공시 및 실적과 함께 살펴볼 때 맥락을 파악하는 데 도움이 됩니다. 단기간 순매수는 미래 가격을 예측하는 확정 신호가 아닙니다.</p>
        <h2>체크리스트</h2><ul><li>기관 범주에 어떤 투자자 유형이 포함되는지 확인합니다.</li><li>금액 또는 수량 기준과 단위를 확인합니다.</li><li>데이터가 확정치인지 잠정치인지 확인합니다.</li><li>수급과 가격 흐름이 다르게 움직일 가능성을 고려합니다.</li></ul>
        <p class="notice">기관 수급 자료는 과거 거래 통계이며 특정 종목의 투자 적합성이나 미래 수익을 보장하지 않습니다.</p><p><a href="/learn">다른 학습 자료 보기 →</a></p>
      </article>`
  },
  "/learn/trading-value": {
    title: "주식 거래대금이란? 거래량과 차이 이해하기 | PICKSTOCK AI",
    description: "거래대금의 계산 원리, 거래량과의 차이, 유동성 비교에 활용하는 방법을 설명합니다.",
    body: `
      <section class="pagehead"><p class="eyebrow">MARKET DATA</p><h1>주식 거래대금이란?</h1><p>거래대금은 일정 기간 실제 체결된 거래의 금액을 합산한 값으로, 시장에서 자금이 얼마나 거래되었는지 살펴보는 자료입니다.</p></section>
      <article class="prose">
        <h2>거래대금 계산</h2><p>개별 체결의 가격과 수량을 곱한 금액을 기간 동안 합산하면 거래대금이 됩니다. 거래량이 주식 수를 나타낸다면 거래대금은 거래된 금액 규모를 나타냅니다.</p>
        <h2>거래량과 거래대금의 차이</h2><p>주가가 다른 두 종목은 거래량이 같더라도 거래대금이 크게 다를 수 있습니다. 예를 들어 주당 1만원인 주식 10만 주와 주당 10만원인 주식 10만 주는 거래량은 같지만 거래대금은 열 배 차이가 납니다. 이는 단순한 계산 예시입니다.</p>
        <h2>유동성을 볼 때의 활용</h2><p>거래대금은 종목의 거래 규모를 비교하는 한 가지 지표입니다. 다만 거래대금이 크다고 항상 원하는 가격에 체결되는 것은 아닙니다. 호가 잔량, 매수·매도 스프레드, 시간대별 거래 집중도도 함께 확인해야 합니다.</p>
        <h2>주의할 점</h2><p>하루 거래대금은 이벤트나 일회성 대량 거래로 크게 늘어날 수 있습니다. 평균 거래대금과 여러 거래일의 추이를 비교하고, 시장 전체 거래대금과 개별 종목의 거래대금을 혼동하지 않도록 합니다.</p>
        <h2>확인 체크리스트</h2><ul><li>거래대금의 단위가 원·천원·백만원 중 무엇인지 확인합니다.</li><li>같은 기간 기준으로 종목 간 수치를 비교합니다.</li><li>평균 거래대금과 호가 스프레드를 함께 살펴봅니다.</li><li>거래대금 급증의 배경이 된 공시나 이벤트를 확인합니다.</li></ul>
        <p class="notice">거래대금은 거래 규모를 나타내며 향후 가격 방향이나 체결 가능 가격을 보장하지 않습니다.</p><p><a href="/learn">다른 학습 자료 보기 →</a></p>
      </article>`
  },
  "/learn/golden-cross": {
    title: "골든크로스란? 이동평균선 교차의 의미와 한계 | PICKSTOCK AI",
    description: "골든크로스의 정의, 이동평균선 기간, 데드크로스와의 차이 및 오신호 위험을 설명합니다.",
    body: `
      <section class="pagehead"><p class="eyebrow">PRICE TREND</p><h1>골든크로스란?</h1><p>골든크로스는 일반적으로 단기 이동평균선이 장기 이동평균선을 아래에서 위로 통과하는 현상을 말합니다.</p></section>
      <article class="prose">
        <h2>골든크로스의 기본 개념</h2><p>예를 들어 50일 이동평균선이 200일 이동평균선을 상향 돌파하는 경우를 장기 추세 관점의 골든크로스라고 부르기도 합니다. 국내 단기 차트에서는 5일선과 20일선 등 다른 조합을 사용하기도 하므로 어떤 기간을 비교하는지 반드시 확인해야 합니다.</p>
        <h2>데드크로스와의 차이</h2><p>데드크로스는 단기 이동평균선이 장기 이동평균선을 위에서 아래로 통과하는 현상입니다. 두 현상 모두 과거 가격을 평균한 선의 교차이므로 가격 변화가 이미 진행된 뒤 나타날 수 있습니다.</p>
        <h2>신호가 늦거나 실패할 수 있는 이유</h2><p>이동평균선은 과거 데이터를 이용합니다. 급격한 가격 변동이 발생하면 평균선이 뒤늦게 반응하고, 횡보장에서는 교차가 반복되어 오신호가 늘어날 수 있습니다. 교차 직후 가격이 반대 방향으로 움직이는 경우도 있습니다.</p>
        <h2>함께 확인할 정보</h2><p>교차가 발생한 차트 주기와 거래량, 시장 지수 흐름, 기업 실적과 공시를 함께 살펴보세요. 서로 다른 기간의 이동평균선 교차를 같은 의미로 해석하지 않는 것이 중요합니다.</p>
        <h2>가상 사례</h2><p>가상의 종목에서 20일선이 60일선을 상향 돌파했다고 가정합니다. 이는 최근 가격 흐름이 이전보다 강해졌는지 관찰할 단서가 될 수 있습니다. 그러나 매수 시점이나 미래 수익을 확정하는 신호는 아닙니다.</p>
        <h2>체크리스트</h2><ul><li>단기선과 장기선의 기간을 확인합니다.</li><li>교차가 발생한 차트 주기를 확인합니다.</li><li>거래량과 시장 추세가 동반되는지 살펴봅니다.</li><li>오신호와 후행성 가능성을 고려합니다.</li></ul>
        <p class="notice">골든크로스는 기술적 분석에서 사용하는 참고 신호이며 수익이나 상승을 보장하지 않습니다.</p><p><a href="/learn">다른 학습 자료 보기 →</a></p>
      </article>`
  },
  "/learn/kospi-kosdaq": {
    title: "코스피와 코스닥 차이 쉽게 이해하기 | PICKSTOCK AI",
    description: "코스피와 코스닥 시장의 역할, 지수의 의미와 비교할 때 주의할 점을 설명합니다.",
    body: `
      <section class="pagehead"><p class="eyebrow">KOREAN MARKET BASICS</p><h1>코스피와 코스닥의 차이</h1><p>코스피와 코스닥은 한국 주식시장의 대표적인 시장 구분으로, 상장 기업의 특성과 시장 지표를 이해할 때 자주 접하게 됩니다.</p></section>
      <article class="prose">
        <h2>코스피 시장</h2><p>코스피는 유가증권시장에 상장된 기업의 주식이 거래되는 시장입니다. 다양한 산업의 대형 기업과 오랜 업력을 가진 기업이 포함되어 있지만, 기업 규모나 안정성이 모두 동일한 것은 아닙니다.</p>
        <h2>코스닥 시장</h2><p>코스닥은 기술·성장 기업을 포함한 다양한 기업이 상장된 시장입니다. 업종과 기업 규모가 다양하며 개별 기업의 사업 단계와 재무 상황에 따라 위험 특성이 크게 달라질 수 있습니다.</p>
        <h2>시장 지수는 무엇을 나타내나?</h2><p>시장 지수는 정해진 산출 방법에 따라 구성 종목의 가격 움직임을 요약합니다. 지수의 등락률은 해당 시장에 속한 모든 종목이 같은 비율로 움직였다는 뜻이 아닙니다. 시가총액 비중이 큰 종목이 지수에 미치는 영향도 고려해야 합니다.</p>
        <h2>두 시장을 비교할 때</h2><p>지수 수준 자체를 단순 비교하기보다 같은 기간의 등락률, 업종 구성, 시가총액 가중 방식, 변동성 및 거래대금을 함께 살펴보는 것이 좋습니다. 코스닥이 항상 더 위험하거나 코스피가 항상 더 안전하다고 단정할 수는 없습니다.</p>
        <h2>투자 전 확인 사항</h2><ul><li>기업의 상장 시장뿐 아니라 사업 모델과 재무상태를 확인합니다.</li><li>지수 구성과 업종 비중을 살펴봅니다.</li><li>개별 종목의 유동성과 변동성을 확인합니다.</li><li>시장 구분만으로 투자 위험을 판단하지 않습니다.</li></ul>
        <p class="notice">시장 구분에 대한 설명은 일반 교육 자료이며 특정 시장이나 종목에 대한 투자 권유가 아닙니다.</p><p><a href="/learn">다른 학습 자료 보기 →</a></p>
      </article>`
  },
  "/learn/technical-analysis-risk": {
    title: "주식 기술적 분석의 한계와 투자 위험 관리 | PICKSTOCK AI",
    description: "기술적 지표의 후행성, 오신호, 데이터 품질, 거래 비용과 투자 위험 관리의 기초를 설명합니다.",
    body: `
      <section class="pagehead"><p class="eyebrow">RISK & DATA LITERACY</p><h1>기술적 분석의 한계와 위험 관리</h1><p>기술적 분석은 가격과 거래 데이터의 패턴을 살펴보는 방법입니다. 유용한 관찰 도구가 될 수 있지만 미래를 확정적으로 예측하지는 못합니다.</p></section>
      <article class="prose">
        <h2>후행성과 오신호</h2><p>이동평균선, RSI, MACD 등 많은 지표는 이미 발생한 가격과 거래량을 입력으로 사용합니다. 따라서 시장 변화보다 늦게 반응할 수 있고, 횡보장이나 급변장에서는 오신호가 나타날 수 있습니다.</p>
        <h2>데이터 품질과 시점</h2><p>가격 데이터는 수정주가 반영 여부, 거래일 기준, 공급원에 따라 달라질 수 있습니다. 장중 데이터와 장 마감 후 확정 데이터가 혼합되면 분석 결과를 잘못 해석할 수 있습니다. 데이터 날짜와 출처, 결측 여부를 먼저 확인해야 합니다.</p>
        <h2>기술적 지표가 설명하지 못하는 것</h2><p>차트 지표만으로 기업의 부채, 현금흐름, 지배구조, 소송, 규제, 제품 경쟁력 또는 갑작스러운 공시를 충분히 평가할 수 없습니다. 기업의 펀더멘털과 시장의 외부 위험을 별도로 확인해야 합니다.</p>
        <h2>거래 비용과 유동성</h2><p>매매 수수료, 세금, 호가 스프레드와 시장 충격은 실제 수익에 영향을 줍니다. 거래량이 적은 종목은 원하는 가격에 거래하기 어렵고 급변 상황에서 손실이 확대될 수 있습니다.</p>
        <h2>위험 관리의 기본</h2><p>투자 전 목적과 기간, 감당 가능한 손실 범위를 정하고 한 종목이나 한 업종에 과도하게 집중하지 않도록 주의합니다. 레버리지와 신용 거래는 손실을 확대할 수 있습니다. 투자 판단의 근거와 반대 근거를 함께 기록하는 습관도 도움이 됩니다.</p>
        <h2>분석 결과 확인 체크리스트</h2><ul><li>데이터 기준일과 공급원을 확인합니다.</li><li>분석 지표가 어떤 정보를 포함하지 않는지 확인합니다.</li><li>기업 공시와 재무정보를 함께 확인합니다.</li><li>거래 비용과 유동성 위험을 고려합니다.</li><li>감당할 수 있는 손실 범위를 넘는 투자나 차입을 피합니다.</li></ul>
        <p class="notice">이 콘텐츠는 일반 교육 자료입니다. 개인의 재무 상황을 고려한 투자 조언이 아니며, 투자 원금 손실 위험이 있습니다.</p><p><a href="/risk">투자위험고지 읽기 →</a> · <a href="/learn">다른 학습 자료 보기 →</a></p>
      </article>`
  },
  "/about": {
    title: "서비스 소개 및 운영정보 | PICKSTOCK AI",
    description: "PICKSTOCK AI 서비스 목적, 운영 형태 및 문의 정보.",
    body: `
      <section class="pagehead"><p class="eyebrow">ABOUT</p><h1>서비스 소개 및 운영정보</h1></section>
      <article class="prose"><h2>서비스 소개</h2><p>PICKSTOCK AI는 국내 주식시장 공개 데이터와 기술적 지표를 이해하고 종목별 가격 흐름을 비교하도록 만든 정보·교육 서비스입니다. 이동평균선, 거래량, RSI, MACD, 거래대금 및 일부 확정 수급 데이터를 분석 앱에서 확인할 수 있습니다.</p>
      <h2>운영 정보</h2><ul><li>서비스명: PICKSTOCK AI</li><li>서비스 분야: 국내 주식시장 정보·기술적 지표 교육 및 커뮤니티</li><li>운영 형태: Cloudflare Workers 안내 사이트 및 Streamlit 웹 애플리케이션</li><li>주요 기능: 기술적 지표 학습 자료, 종목별 스크리닝 결과 확인, 회원 커뮤니티</li><li>문의 이메일: <a href="mailto:bluse323@gmail.com">bluse323@gmail.com</a></li></ul>
      <h2>운영 주체 및 연락</h2><p>PICKSTOCK AI는 독립적으로 운영되는 정보·교육 서비스 브랜드명입니다. 서비스 운영 관련 문의 및 개인정보 관련 요청은 위 이메일로 접수합니다. 서비스 이용자는 문의 시 계정 비밀번호나 인증정보를 보내지 마세요.</p><p>현재 공개 가능한 법적 사업자명, 사업장 주소 및 대표 전화는 별도로 확인되지 않아 임의의 정보를 표시하지 않습니다. 해당 정보가 확정되면 이 페이지에 정확한 내용으로 추가하겠습니다.</p>
      <h2>서비스 이용 범위</h2><p>안내 사이트는 학습 콘텐츠와 서비스 정책을 제공하며, 종목별 데이터 조회 및 회원 기능은 별도의 분석 웹 앱에서 제공됩니다. 분석 앱의 로그인 여부나 외부 데이터 공급 상황에 따라 일부 기능을 이용할 수 없을 수 있습니다.</p></article>`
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
      <article class="prose"><h2>1. 개인정보 처리자 및 문의처</h2><p>서비스명은 PICKSTOCK AI이며, 개인정보 처리 관련 문의는 <a href="mailto:bluse323@gmail.com">bluse323@gmail.com</a>으로 접수합니다. 법적 사업자 정보는 확인 가능한 정보가 확정되는 대로 이 페이지에 추가합니다.</p>
      <h2>2. 처리하는 정보와 목적</h2><p>회원 인증 기능을 이용할 때 Supabase Auth를 통해 이메일 주소, 인증 식별자, 인증 상태 및 로그인 세션 관련 정보가 처리될 수 있습니다. 이는 회원가입, 로그인, 비밀번호 재설정, 계정 보호를 위한 것입니다.</p><p>커뮤니티 기능 이용 시 이용자가 입력한 닉네임, 게시글, 댓글 및 작성·수정 시각이 표시와 게시판 운영을 위해 처리될 수 있습니다. 이용자가 문의 이메일을 보내면 회신을 위해 발신 이메일 주소와 문의 내용이 이메일 서비스 제공자에게 처리됩니다. 비밀번호나 API 비밀키를 문의 내용에 포함하지 마세요.</p><p>웹사이트 및 앱 호스팅 사업자는 서비스 제공·보안·장애 대응을 위해 접속 시각, IP 주소, 브라우저 또는 기기 정보 등 기술 로그를 자체 정책에 따라 처리할 수 있습니다. 실제 수집 항목은 각 사업자의 설정과 정책에 따릅니다.</p>
      <h2>3. 외부 서비스 및 처리 업무</h2><ul><li>Cloudflare: 안내 사이트의 DNS·보안·웹 콘텐츠 전달 및 관련 기술 로그 처리</li><li>Streamlit Community Cloud: 분석 웹 앱 호스팅 및 서비스 제공</li><li>Supabase: 회원 인증과 앱에서 사용하는 데이터 저장</li><li>시장 데이터 공급원: 요청한 종목·시장 데이터 조회 및 제공</li></ul><p>시장 데이터 조회에 KRX 관련 데이터 서비스, FinanceDataReader 및 한국투자증권 API 등이 사용될 수 있습니다. 외부 사업자의 개인정보 처리 및 국외 이전 여부·보유기간은 해당 사업자의 실제 이용 조건과 설정을 확인해야 합니다. 각 사업자는 자체 개인정보 처리방침에 따라 정보를 처리할 수 있습니다.</p>
      <h2>4. 보유 및 이용 기간</h2><p>회원 인증 정보와 회원 프로필·게시물·댓글은 각 기능 제공에 필요한 기간 동안 처리합니다. 현재 앱에는 이용자가 직접 계정과 모든 관련 데이터를 한 번에 삭제하는 자동 탈퇴 기능이 제공되지 않습니다. 따라서 삭제를 원하면 제7조에 안내된 이메일로 요청해야 하며, 운영자가 Supabase 인증 정보와 관련 데이터 저장소를 확인해 수동으로 처리합니다.</p><p>삭제 요청을 받으면 본인 확인과 삭제 대상·법적 보존 필요 여부를 확인한 뒤, 삭제 가능한 정보는 지체 없이 삭제하고 처리 결과를 안내합니다. 다른 법령에 따라 보존해야 하는 정보 또는 다른 이용자의 권리 보호를 위해 필요한 정보는 해당 범위와 근거를 안내하고 법령상 허용되는 기간 동안 분리 보관할 수 있습니다. 게시글·댓글은 계정 정보와 별도로 저장될 수 있으므로 관련 데이터도 함께 확인하여 삭제하거나 개인을 식별할 수 없도록 조치합니다.</p><p>문의 이메일은 문의 처리와 분쟁 대응에 필요한 기간 동안만 보관한 뒤 삭제합니다. Cloudflare, Streamlit, Supabase 등 외부 사업자의 기술 로그·백업은 각 사업자의 보존 및 삭제 정책과 기술적 처리 일정에 따르며, 운영자가 해당 사업자의 백업을 직접 즉시 삭제할 수 없는 경우가 있습니다.</p>
      <h2>5. 제3자 제공 및 처리 위탁</h2><p>서비스는 개인정보를 판매하지 않습니다. 서비스 호스팅, 인증, 저장 및 보안에 필요한 범위에서 외부 서비스 제공자가 정보를 처리할 수 있습니다. 법령에 근거하거나 이용자의 별도 동의를 받은 경우 외에는 목적 외로 제3자에게 제공하지 않습니다.</p>
      <h2>6. 쿠키 및 광고</h2><p>호스팅·인증 서비스는 보안, 세션 유지 및 기능 제공을 위해 쿠키 또는 유사 기술을 사용할 수 있습니다. 현재 광고 기능의 실제 적용 여부와 쿠키 설정은 배포 상태에 따라 달라질 수 있습니다. Google AdSense 등 광고를 도입하면 Google 및 광고 파트너가 쿠키·광고 식별자 등을 이용해 광고를 제공할 수 있습니다. 광고 게재 전에 Google의 광고 관련 고지와 이용자 선택권, 적용 지역에서 요구되는 동의 절차를 확인해 본 방침과 사이트에 반영합니다. 이용자는 Google 광고 설정에서 맞춤형 광고 설정을 관리할 수 있습니다.</p>
      <h2>7. 이용자의 권리와 요청 방법</h2><p>이용자는 본인 개인정보에 대해 열람, 정정·삭제 및 처리정지를 요구할 수 있습니다. 현재 앱에는 자동 탈퇴·삭제 화면이 없으므로 아래 이메일을 통해 운영자에게 요청해 주세요.</p><ol><li>요청 이메일: <a href="mailto:bluse323@gmail.com">bluse323@gmail.com</a></li><li>요청 내용: 가입 이메일 주소, 요청 종류(열람·정정·삭제·처리정지), 대상 정보와 요청 사유를 가능한 범위에서 적어 주세요.</li><li>본인 확인: 계정 소유 여부를 확인하기 위해 가입 이메일을 통한 회신 등 필요한 최소한의 확인을 요청할 수 있습니다. 비밀번호, 인증코드, API 키 또는 신분증 사본을 일반 이메일로 보내지 마세요.</li><li>처리 및 회신: 요청을 접수하면 운영자가 대상 데이터와 법적 제한 여부를 확인합니다. 법령상 처리 기간에 따라 원칙적으로 요청을 받은 날부터 10일 이내에 처리 결과 또는 처리 제한 사유를 회신합니다. 정당한 사유로 기간 연장이 필요한 경우 그 사유와 예상 처리 기간을 안내합니다.</li><li>이의 제기: 처리 결과에 이의가 있으면 같은 이메일로 재검토를 요청할 수 있습니다.</li></ol><p>법령상 보존 의무가 있거나 다른 사람의 권리·정당한 이익을 침해할 우려가 있는 경우에는 일부 요청이 제한될 수 있으며, 제한 사유와 가능한 대안을 안내합니다. 운영자는 요청 처리를 위해 필요한 범위를 넘는 추가 개인정보를 요구하지 않습니다.</p>
      <h2>8. 아동의 개인정보</h2><p>서비스는 아동을 주된 대상으로 설계되지 않았습니다. 법령상 보호자 동의가 필요한 개인정보 처리 상황이 확인되면 관련 법령에 따라 필요한 조치를 취합니다.</p>
      <h2>9. 방침 변경</h2><p>서비스 기능, 외부 사업자, 데이터 처리 방식 또는 관련 법령이 변경되면 이 페이지의 내용을 갱신하고 변경 사항을 게시합니다.</p></article>`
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
    ["/method", "분석 방법"], ["/learn", "학습 콘텐츠"], ["/about", "서비스 소개"]
  ];
  const navHtml = nav.map(([href, label]) =>
    `<a href="${href}"${href === path ? ' aria-current="page"' : ""}>${label}</a>`
  ).join("");
  const footer = `
    <footer><div class="footer-inner">
      <strong>PICKSTOCK AI</strong>
      <p>국내 주식시장 정보와 기술적 지표 교육</p>
      <nav aria-label="정책 및 운영정보">
        <a href="/about">서비스 소개·문의</a><a href="/learn">투자 학습 콘텐츠</a><a href="/privacy">개인정보처리방침</a>
        <a href="/terms">이용약관</a><a href="/risk">투자위험고지</a>
      </nav>
      <small>© 2026 PICKSTOCK AI. 정보 제공 및 교육 목적의 서비스입니다.</small>
    </div></footer>`;
  const html = `<!doctype html><html lang="ko"><head>
    <meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
    <title>${escapeHtml(page.title)}</title><meta name="description" content="${escapeHtml(page.description)}">
    <meta name="robots" content="index,follow"><meta name="theme-color" content="#0b1423">
    <meta property="og:type" content="website"><meta property="og:site_name" content="PICKSTOCK AI">
    <meta property="og:title" content="${escapeHtml(page.title)}"><meta property="og:description" content="${escapeHtml(page.description)}">
    <meta name="google-adsense-account" content="ca-pub-5984522447573948">
    <script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-5984522447573948" crossorigin="anonymous"></script>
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
    if (url.pathname === "/robots.txt") {
      return new Response("User-agent: *\nAllow: /\nSitemap: https://pickstockai.com.de/sitemap.xml\n", {status:200,headers:{"content-type":"text/plain; charset=utf-8","cache-control":"public, max-age=3600","x-content-type-options":"nosniff"}});
    }
    if (url.pathname === "/sitemap.xml") {
      const sitemapPaths = Object.keys(pages);
      const xml = '<?xml version="1.0" encoding="UTF-8"?>' + '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + sitemapPaths.map((p) => '<url><loc>https://pickstockai.com.de' + p + '</loc></url>').join("") + '</urlset>';
      return new Response(request.method === "HEAD" ? null : xml, {status:200,headers:{"content-type":"application/xml; charset=utf-8","cache-control":"public, max-age=3600","x-content-type-options":"nosniff"}});
    }
    if (url.pathname === "/ads.txt") {
      const headers = {
        "content-type":"text/plain; charset=utf-8",
        "cache-control":"public, max-age=3600",
        "x-content-type-options":"nosniff"
      };
      return new Response(request.method === "HEAD" ? null : ADS_TXT, {status:200,headers});
    }
    const response = renderPage(url.pathname.replace(/\/$/, "") || "/");
    if (response) {
      if (request.method === "HEAD") return new Response(null,{status:200,headers:response.headers});
      return response;
    }
    return new Response("페이지를 찾을 수 없습니다. <a href='/'>홈으로 이동</a>",{
      status:404,headers:{"content-type":"text/html; charset=utf-8","x-content-type-options":"nosniff"}
    });
  }
};
