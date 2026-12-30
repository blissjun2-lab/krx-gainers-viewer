# KRX 급등주 뷰어 (Android)

평일 국내 증시 **KRX 정규장(09:00~15:30)** 마감 기준으로 선별한 급등주와 당일 오른 이슈(공시·뉴스·테마)를 날짜별로 모아 보는 Android 앱입니다.
개인정보는 전혀 담지 않았으며, 누구나 볼 수 있는 공개 시세·공시·보도 정보만 사용합니다.

## 선별 조건

- **대상:** 코스피·코스닥 보통주 (ETF·ETN·스팩·우선주·관리종목 제외, 신규 상장 첫날 포함)
- **기준:** KRX 정규장 09:00~15:30 (NXT 프리·애프터마켓, 시간외 단일가 제외)
- **조건식:** `(1,000억↑ & +13%↑) OR (700억↑ & +23%↑) OR (상한가 & 300억↑)`
  - **조건 A:** 정규장 거래대금 1,000억 원 이상 **AND** 전일 종가 대비 +13% 이상
  - **조건 B:** 정규장 거래대금 700억 원 이상 **AND** 전일 종가 대비 +23% 이상
  - **조건 C:** **상한가 마감**(`upperLimit: true`) **AND** 정규장 거래대금 300억 원 이상
- **오른 이슈:** 종목마다 당일 오른 이유(공시·뉴스·테마)를 함께 표시. 직접 공시가 없으면 그대로 표기.

### 추적관찰 (±5%) 규칙 (v1.1.0)

- **대상:** 위 3개 선별 조건을 충족한 급등주만
- **기준(D0):** 급등 조건을 충족한 날의 KRX 정규장 종가
- **기간:** 급등 다음날부터 5거래일(`D+1`~`D+5`, 주말·휴장일 제외)
- **유지 판정:** 해당 거래일 정규장 종가가 D0 종가 대비 **`-5.0% ~ +5.0%` 이내** (`|등락률| ≤ 5`)

### 일정(카탈리스트) 탭 규칙 (v1.4.0)

- **대상:** 테마·공시·기업 일정이 아직 남아 있는 급등주 (`catalysts[]`에 등록된 종목). 5거래일 추적관찰이 끝나도 일정이 살아 있으면 이 탭에서 계속 추적합니다.
- **상태:** `alive`(일정 살아있음) / `long_term`(중장기 일정) / `done`(일정 종료) / `canceled`(연기·철회). 정해진 날짜가 없는 단발성 테마·수급 급등주는 `none`(탭 기본 목록에서 제외)
- **D-day:** 카드의 `nextDate`와 오늘 날짜로 앱에서 자동 계산(`D-N` / `D-DAY` / 지난 일정은 `경과`, `nextDate`가 없으면 `일정 미정`)
- **날짜 원칙:** 공시·언론 보도로 확인된 날짜만 기재하며, 확인되지 않은 날짜는 지어내지 않습니다.

### 테마별 묶어보기 (v1.4.0)

- `급등주` 탭 정렬 옵션에서 `테마별`을 고르면 그날 실제 상승 이슈 기준의 `theme` 헤더(`보안 · 3종목` 등) 아래에 해당 테마 종목을 묶어 보여 줍니다. (`테마`는 업종이 아니라 그날의 상승 동력 기준)
- `days[].items[].theme`(짧은 핵심 테마명)과 선택 `themes[]`(보조 태그)를 사용하며, `전체 기간`에서는 날짜별로 같은 묶음을 보여 줍니다.
- 이슈 없이 동반 수급으로 오른 종목도 그날의 테마로 묶되 이슈 설명은 기존 그대로 유지합니다.

### 영웅문4 [0150] 조건검색식

`(A and B) or (C and D) or (E and F)` — 괄호 필수, 대상변경에서 ETF/ETN·스팩·우선주·관리종목 제외 체크

- **A:** 거래대금 `[일] 0봉전 100,000백만원 이상`
- **B:** 등락률 `[일] 1봉전 종가 대비 13% 이상`
- **C:** 거래대금 `[일] 0봉전 70,000백만원 이상`
- **D:** 등락률 `[일] 1봉전 종가 대비 23% 이상`
- **E:** 상한가 (종가 = 상한가 마감)
- **F:** 거래대금 `[일] 0봉전 30,000백만원 이상`

## 다운로드 (APK)

- 현재 버전: **v1.4.0** (일정 탭 추가 · 테마별 묶어보기 · 추적관찰 5거래일 `D+1~D+5` · `versionCode 5`)
- 최신 APK: [krx-gainers-viewer.apk](https://github.com/blissjun2-lab/krx-gainers-viewer/releases/latest/download/krx-gainers-viewer.apk)
- 릴리스 페이지: <https://github.com/blissjun2-lab/krx-gainers-viewer/releases/latest>
- GitHub Actions 빌드 기록: <https://github.com/blissjun2-lab/krx-gainers-viewer/actions>

> 설치 시 Android 설정에서 "출처를 알 수 없는 앱 설치 허용"이 필요합니다. (이 앱은 디버그 서명 APK입니다.)

## 기능

- **날짜별 급등주 보기**: 최신 거래일이 맨 앞에 오는 날짜 칩 + 코스피·코스닥 마감 지수 요약 바
- **조건 필터 칩**: `전체` / `1,000억↑ & +13%↑` / `700억↑ & +23%↑` / `상한가 & 300억↑` / `상한가·신규상장`
- **정렬**: `등락률순` / `거래대금순` / `테마별` (테마 헤더 `보안 · 3종목` 아래에 묶어 보기, `전체 기간`에서는 날짜별 테마 묶음)
- **검색**: 종목명 · 종목코드 · 이슈 키워드 검색, `전체 기간` 토글로 모든 거래일 통합 검색
- **종목 카드**: 종목명·코드·시장, 등락률(상승 빨강), 종가, 거래대금, `#테마` 배지, 충족 조건 배지(조건A/조건B/조건C), **오른 이슈**
  - 카드를 누르면 이슈 상세 + 검색 키워드 + **네이버 증권 종목 페이지** 바로가기 버튼이 열림
    (`https://finance.naver.com/item/main.naver?code={종목코드}` — 기본 브라우저로 열림)
- **추적관찰 탭 (±5%)**: 선별 조건 충족 급등주가 급등 다음날부터 5거래일(`D+1`~`D+5`) 동안 D0(급등일) 종가 대비 `±5%` 이내를 유지하는지 추적
  - 필터 칩: `±5% 이내만`(기본) / `전체 추적 (D+1~5)` / `D+1` / `D+2` / `D+3` / `D+4` / `D+5`
  - 카드: `D+N` 배지, D0·현재 종가, D0 대비 등락률, `±5%` 밴드 게이지 바, `±5% 이내`/`이탈`/`대기` 배지, `#테마` 태그, 급등일 이슈, 탭 → **네이버 증권 바로가기**
  - 종가 반영 전에는 `대기` 상태로 표시되며, 장 마감 집계가 반영되면 자동으로 판정됩니다.
- **일정 탭 (v1.4.0)**: 테마·공시·기업 일정이 아직 남아 있는 종목만 계속 모아 보는 탭 (하단 탭 `급등주 / 추적관찰 / 일정 / 조건·안내`)
  - 필터 칩: `살아있음`(기본, `alive`+`long_term`) / `중장기` / `전체` / `종료·철회`
  - 정렬: `가까운 일정순`(기본, D-day) / `최신 급등일순`
  - 카드: 종목명·코드·시장, **D-day 배지**(오늘 날짜로 자동 계산, 지난 일정은 `경과`), 상태 배지(`일정 살아있음`/`중장기 일정`/`일정 종료`/`연기·철회`), `#테마` 태그, 일정 날짜·제목·상세, `milestones` 칩, 리스크 메모, 급등일(D0)·종가, 탭 → 상세·차트·네이버 증권
  - 급등주·추적관찰 카드에도 일정이 살아 있으면 작은 배지(`📅 D-N` / `📅 중장기`)가 붙습니다.
- **조건·안내 탭**: 조건식(A/B/C)·대상·영웅문4 [0150] 조건식·추적관찰 규칙·일정 규칙·데이터 주소·마지막 갱신 시각
- **새로고침**: GitHub raw의 `data/gainers.json`을 내려받아 앱 재설치 없이 최신 거래일을 추가로 표시.
  네트워크가 없거나 실패하면 앱에 내장된 `assets/gainers.json` 데이터로 자동 대체됩니다.

## 데이터 구조 (`data/gainers.json`)

하나의 JSON 파일에 거래일이 쌓이는 멀티데이 구조입니다. 매일 장 마감 후 새 거래일을 `days`에 추가하면 앱에서 날짜 칩으로 오간 날짜를 볼 수 있습니다.

```json
{
  "meta": {
    "appName": "KRX 급등주 뷰어",
    "dataTime": "2026-12-23 16:40",
    "conditionText": "(1,000억↑ & +13%↑) OR (700억↑ & +23%↑) OR (상한가 & 300억↑)",
    "condA": { "label": "조건A · 1,000억↑ & +13%↑", "minValueEok": 1000, "minChangePct": 13 },
    "condB": { "minValueEok": 700, "minChangePct": 23 },
    "condC": { "label": "조건C · 상한가 & 300억↑", "minValueEok": 300, "upperLimit": true },
    "kiwoomFormula": "(A and B) or (C and D) or (E and F)"
  },
  "days": [
    {
      "date": "2026-12-22",
      "weekday": "화",
      "market": { "kospi": "5,173.41", "kospi_change": "-2.21%", "kosdaq": "744.27", "kosdaq_change": "-1.97%" },
      "items": [
        {
          "name": "데스틴파워", "code": "273940", "market": "코스닥",
          "changePct": 44.5, "close": 8670, "valueEok": 10322,
          "upperLimit": false, "newListing": true,
          "summary": "한 줄 이슈", "issue": "상세 이슈", "keywords": ["신규상장"],
          "theme": "연료전지·ESS", "themes": ["연료전지·ESS", "신규상장", "전력·인프라"],
          "catalyst": { "status": "alive", "nextDate": "2027-01-22", "dateText": "2027-01-22 (1개월)", "title": "1개월 보호예수 해제" }
        }
      ]
    }
  ],
  "tracking": {
    "asOfDate": "2026-12-22",
    "bandPct": 5,
    "maxTradingDays": 5,
    "items": [
      {
        "code": "273940", "name": "데스틴파워", "market": "코스닥",
        "baseDate": "2026-12-22", "baseClose": 8670, "dayOffset": 1,
        "currentDate": null, "currentClose": null, "diffPct": null, "inBand": null,
        "summary": "급등일 한 줄 이슈"
      }
    ]
  },
  "catalysts": [
    {
      "code": "114190", "name": "강원에너지", "market": "코스닥",
      "baseDate": "2026-12-30", "baseClose": 10490,
      "status": "alive", "label": "일정 살아있음",
      "nextDate": "2027-02-10",
      "dateText": "2027-02-10 임시주총 · 03-12 합병기일 · 03-29 신주상장",
      "title": "강원이솔루션 흡수합병 — 임시주총·합병기일·합병신주 상장",
      "detail": "근거·주의사항 한 줄 요약",
      "milestones": [ { "date": "2027-02-10", "label": "임시주주총회" } ],
      "riskNote": "합병신주 발행으로 기존 주주 지분 약 21.6% 희석",
      "source": "DART 주요사항보고서 2026-12-29 · 뉴스핌 2026-12-30"
    }
  ]
}
```

- `valueEok`는 거래대금(억 원), `close`는 종가(원), `changePct`는 전일 종가 대비 등락률(%)
- 충족 조건 배지(조건A/조건B/조건C)는 `meta.condA`·`meta.condB`·`meta.condC` 기준으로 앱에서 자동 계산합니다.
- `upperLimit: true`(상한가), `newListing: true`(상장 첫날)이면 해당 배지가 붙고 `상한가·신규상장` 필터에 잡힙니다.
- `valueNote`가 있으면 표시용 거래대금 문자열로 우선 사용합니다(예: `1,771~1,774억`).
- `theme`·`themes` (v1.4.0): 그날 실제 상승 이슈 기준의 핵심 테마명과 보조 태그 배열. `테마별` 묶어보기와 카드의 `#테마` 배지에 쓰입니다(업종이 아니라 테마 기준, 동반 수급 종목도 그날의 테마로 묶음).
- `tracking`: 급등 후 5거래일 ±5% 추적관찰. `items[]`는 `code`·`baseDate`·`baseClose`·`dayOffset(1~5)`가 필수이고, `currentDate`·`currentClose`·`diffPct`·`inBand`는 종가 확인 후 채웁니다(null이면 앱에서 `대기`로 표시). `diffPct`가 없고 `currentClose`가 있으면 앱이 `(currentClose - baseClose) / baseClose × 100`으로 계산합니다. 생략·빈 배열이어도 정상 동작합니다.
- `catalysts[]` (v1.4.0): 일정 탭 데이터. `code`·`name`·`label`·`status`(`alive`/`long_term`/`done`/`canceled`)·`dateText`·`title`이 필수이고, `baseDate`·`baseClose`·`nextDate`(YYYY-MM-DD 또는 null)·`detail`·`milestones[{date,label}]`·`riskNote`·`source`는 선택입니다. 생략·빈 배열이어도 정상 동작합니다.
- `days[].items[].catalyst` (선택): 기존 급등주·추적관찰 카드의 작은 일정 배지용 요약 `{ status: "alive"|"long_term"|"none"|"done"|"canceled", nextDate, dateText, title }`. `status: "none"`이면 배지가 붙지 않고 일정 탭 기본 목록에서도 제외됩니다.

## 데이터 업데이트

1. `data/gainers.json`의 `days`에 새 거래일을 추가 (최신이 앞에 오지 않아도 앱이 날짜 내림차순으로 정렬합니다). 일정이 있는 종목은 `catalysts[]`와 각 `items[].catalyst`도 함께 갱신합니다
2. `python3 tools/sync_assets.py` 실행 → `app/src/main/assets/gainers.json`, `gainers.js` 재생성 (`catalysts[]`·`items[].catalyst`도 검증·동기화)
3. `main`에 커밋·푸시하면 GitHub Actions가 APK를 다시 빌드하고 `latest` 릴리스의 APK를 자동으로 갱신
4. 이미 설치된 앱은 **새로고침** 버튼(또는 다음 실행 시 자동)으로 `data/gainers.json` 최신 내용을 반영

## 프로젝트 구조

```
data/gainers.json                       # 단일 데이터 원본 (앱 새로고침 시 내려받는 파일)
app/src/main/
  AndroidManifest.xml
  java/kr/krx/gainers/viewer/MainActivity.kt   # WebView 호스트 (외부 링크는 기본 브라우저로)
  assets/index.html                      # 앱 UI (단일 HTML/CSS/JS)
  assets/gainers.json                    # 내장 데이터 사본 (sync_assets.py로 생성)
  assets/gainers.js                      # 내장 데이터 (script 태그로 로드)
tools/sync_assets.py                     # data/gainers.json -> assets 동기화
```

빌드 설정: Java 17 · Gradle 8.7 · Android Gradle Plugin 8.5.2 · Kotlin 1.9.24 · compileSdk/targetSdk 34 · minSdk 24
GitHub Actions 워크플로는 `.github/workflows/build-apk.yml` (`android-actions/setup-android@v4`)이며, 저장소 웹 화면에서 한 번 추가하면 됩니다.

## 데이터 출처 · 유의

- 공개된 정규장 마감 집계(코스피·코스닥 지수, 등락률, 거래대금)와 DART 공시·주요 언론 보도를 교차 확인해 정리합니다.
- 요약 정보이며 **투자 권유가 아닙니다.**
