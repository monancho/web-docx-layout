# Engineering Notes

이 문서는 구현 과정에서 실제로 관찰하고 검증한 조판 문제를 **문제 → 원인 → 해결 → 검증** 순서로 기록합니다. 최종 수치는 [`evidence/comparison.json`](../evidence/comparison.json), 구조 계약은 [`src/layout.test.ts`](../src/layout.test.ts)에서 확인할 수 있습니다.

## 1. 상대 line spacing의 물리적 의미

### 문제

본문 크기 `10.5 pt`와 line-height ratio `1.45`를 Browser와 Word에 각각 넘겼을 때 같은 숫자가 동일한 줄 간격을 보장하지 않았습니다.

### 원인

CSS의 상대 line-height와 WordprocessingML의 line spacing은 렌더러별 조판 규칙이 다릅니다. 동일한 비율은 공통 document state처럼 보이지만 실제 물리값이 아닙니다.

### 해결

[`resolve.ts`](../src/resolve.ts)가 adapter 실행 전에 `10.5 × 1.45 = 15.225 pt`를 계산합니다. Web은 `line-height: 15.225pt`, DOCX는 adapter 내부에서 이를 `305` twentieths-of-a-point로 반올림하고 `w:lineRule="exact"`로 기록합니다.

### 검증

TypeScript 테스트는 resolved model의 line height가 `pt` 단위 `15.225`인지, Web HTML과 DOCX XML이 각각 해당 물리값과 exact rule을 포함하는지 검사합니다. 최종 fixture의 최대 anchor Y 차이는 `0.92 pt`였습니다.

## 2. OOXML 물리 단위와 adapter 경계

### 문제

DOCX는 page size, margin, table width, paragraph spacing, font size를 twip·DXA·half-point 같은 format 전용 정수 단위로 저장합니다. 이 단위를 공통 모델에 노출하면 Web 또는 향후 다른 format의 설계가 DOCX 구현 세부사항에 종속됩니다.

### 원인

A4 `210 × 297 mm`를 변환한 실제 emitted section 값은 `11905 × 16837` twip이고, `20 mm` margin은 `1133` twip입니다. 단순히 알려진 근삿값을 domain 값으로 고정하면 변환 경계와 반올림 책임이 흐려집니다.

### 해결

공통 모델은 `Millimetres`와 `Points`만 사용합니다. `convertMillimetersToTwip`, point-to-half-point, point-to-twip 변환은 [`render-docx.ts`](../src/render-docx.ts) 내부에만 있습니다. 표는 usable page width를 변환한 고정 DXA grid와 각 cell width를 함께 기록합니다.

### 검증

생성된 OOXML을 ZIP에서 직접 읽어 page size, 네 margin, exact spacing, East Asian font, numbering indent, fixed table grid, semantic page break를 검사합니다. 페이지가 두 장이라는 간접 결과만으로 page break를 증명하지 않습니다.

## 3. Microsoft Word COM 자동화 수명주기

### 문제

DOCX를 만들었다는 사실은 Word가 열고 렌더링했다는 의미가 아닙니다. 또한 COM automation에서 document 또는 application reference가 남으면 보이지 않는 WINWORD 프로세스가 잔류할 수 있습니다.

### 원인

Word window handle은 실행 환경에 따라 항상 얻을 수 있지 않았고, 외부 PowerShell/Python 프로세스의 실패는 상위 스크립트에서 명시적으로 exit code를 확인하지 않으면 다음 단계로 이어질 수 있었습니다.

### 해결

[`render-word.ps1`](../tools/render-word.ps1)은 automation 시작 전후 WINWORD PID 집합 차이로 자신이 생성한 프로세스를 식별합니다. `finally`에서 document close, COM final release, Word quit, 두 번의 GC/finalizer 처리를 수행합니다. 식별한 프로세스가 종료되지 않으면 그 PID만 정리하고, 시작 전에 없던 WINWORD가 남으면 실패합니다. [`verify.ps1`](../tools/verify.ps1)은 모든 외부 명령의 exit code를 즉시 확인합니다.

### 검증

Word metadata에는 renderer 이름, version, page count, page geometry, margin, automation PID 식별 여부가 기록됩니다. 비교기는 이 metadata와 실제 Word PDF를 검증한 뒤에만 `microsoftWordRendered: PASS`를 기록합니다.

## 4. Web CSS quoting 결함과 87.91 pt drift

### 문제

첫 완전 비교에서 horizontal 위치는 거의 일치했지만 page 1의 최대 vertical anchor 차이가 `87.91 pt`까지 누적됐습니다.

### 조사

PDF의 text span을 직접 읽자 Word는 요청한 약 `10.56 / 13.56 / 17.04 pt`를 사용했지만 Edge는 HTML 기본값인 `12 / 18 / 24 pt`를 사용하고 있었습니다. 물리 resolver 또는 page geometry가 아니라 Web style 적용이 실패한 신호였습니다.

### 원인

HTML은 `style="..."` 속성을 사용하면서 font-family 값에도 escape되지 않은 큰따옴표를 삽입했습니다. 내부 따옴표가 attribute를 조기 종료해 뒤의 font size와 line height 선언이 무효가 됐습니다.

### 해결

[`render-web.ts`](../src/render-web.ts)는 font family를 CSS 작은따옴표 문자열로 encoding하고 역슬래시와 작은따옴표를 escape합니다.

### 검증

회귀 테스트는 안전한 style 문자열이 생성되고 깨진 `style="font-family:"` 형태가 없는지 검사합니다. 수정 후 동일 fixture의 최대 vertical anchor 차이는 `0.92 pt`로 줄었습니다.

## 5. Deterministic DOCX package byte와 packaging canonicalization

`docx` 9.7.1은 같은 문서에서 서로 다른 byte를 생성할 수 있습니다. 외부 hyperlink
하나만 포함한 독립 fixture에서 ZIP entry timestamp, `docProps/core.xml`의 created/
modified timestamp, 그리고 `word/document.xml`이 참조하는 무작위 hyperlink
relationship ID라는 세 가지 packaging-only 원인을 재현했습니다. 내용과 layout
intent는 변하지 않았습니다.

Regression fixture는 이 값들만 제한적으로 canonicalize합니다. ZIP/core에는 고정
timestamp를 사용하고, 외부 hyperlink를 target 순으로 정렬한 뒤 deterministic
relationship ID를 부여하며 relationship part와 대응하는 모든 `r:id` 참조를 함께
갱신합니다. 두 fresh package가 byte-identical인지 검증합니다. 이 방식은 artifact
hashing에는 적합하지만 semantic, geometry, renderer 차이를 숨기는 데 사용하면 안
됩니다. Native Word rendering은 계속 별도 fidelity check입니다.

## 측정이 증명하지 않는 것

Anchor 비교는 PDF text block의 좌상단 x/y 좌표와 page geometry를 비교합니다. 주요 조판 drift를 찾는 regression evidence이지 pixel diff, glyph-level equivalence, 자동 pagination 증명, 임의 DOCX 호환성 인증은 아닙니다. Microsoft Word 16.0 결과와 reference renderer 결과도 별도 상태로 취급합니다.

## 6. Shared physical state와 renderer-led pagination divergence

### 문제

Web과 DOCX adapter가 같은 A4 geometry, margin, font size, exact line height와 table content를 받아도 automatic page boundary가 같다고 단정할 수 없습니다. 기존 reference fixture는 explicit page break를 사용하므로 이 질문을 검증하지 못했습니다.

### 원인

CSS print layout과 Microsoft Word table layout은 page-break opportunity, repeated table header, row sizing과 남은 page area를 각자의 layout engine에서 계산합니다. Format-neutral physical input은 의미와 치수를 공유하지만 renderer 내부 pagination algorithm까지 공유하지 않습니다.

### 해결

[`page-flow-fixture.ts`](../src/page-flow-fixture.ts)는 explicit break가 없는 63행 table과 마지막 content marker만 사용합니다. [`renderWebFlow`](../src/render-web.ts)는 고정 page wrapper 없이 CSS `@page`에 flow를 맡기고, DOCX는 같은 resolved state를 Word에 맡깁니다. 비교기는 fixture별 evidence state와 limitation을 받아 이 경로를 explicit-break 증거와 구분합니다.

### 검증

Microsoft Edge 151 headless print는 3페이지, native Microsoft Word 16.0은 2페이지를 생성했습니다. 두 PDF 모두 63번째 row와 마지막 marker를 포함했고, renderer metadata와 artifact SHA-256은 [`page-flow-comparison.json`](../evidence/page-flow-comparison.json)에 기록됩니다. 이 결과는 해당 fixture와 renderer version에 한정되며, 어느 pagination이 보편적으로 옳다는 주장이나 shared pagination 구현이 아닙니다.

## 7. Exact 본문 줄 간격을 상속한 Word 인라인 이미지 clipping

### 문제

DOCX package에는 PNG relationship, media part, 전체 `wp:extent`가 존재했지만 native
Word PDF에서는 40 × 20 mm 이미지가 얇은 가로 띠로만 보였습니다. Package 구조나
PDF image object 존재만 검사하면 이 실패를 PASS로 오인할 수 있습니다.

### 원인

문서 기본 paragraph style이 `w:lineRule="exact"`를 사용하고 이미지 문단이
before/after spacing만 직접 지정하면, 이미지 문단은 기본 exact 줄 높이를 계속
상속합니다. 이미지 문단에서 `w:line`을 생략하는 것은 상속된 규칙을 해제하지
않습니다. Word는 큰 inline drawing의 전체 extent를 package/PDF object에는
보존하면서 실제 line box 밖의 대부분을 clip했습니다.

### 해결

독립 fixture의 이미지 문단은 `w:line="240" w:lineRule="auto"`를 직접 기록합니다.
본문 text paragraph의 absolute exact line-height 정책은 그대로 유지하며, 이미지
문단만 Word가 inline drawing 높이에 맞춰 line box를 확장하도록 합니다.

### 검증

[`image-line-spacing-fixture.ts`](../src/image-line-spacing-fixture.ts)는 동일한 진단
PNG로 inherited-exact와 explicit-auto DOCX를 만듭니다. Edge 151과 Word 16.0을
실제로 렌더링한 뒤 [`verify-image-line-spacing.py`](../tools/verify-image-line-spacing.py)가
PDF image bounds와 색상 픽셀을 측정했습니다. Exact 상속 결과의 색상 coverage는
22.51%, explicit auto와 Edge는 각각 83.29%였습니다. 세 결과의 image object는 모두
113.25 × 57.0 pt였으므로 object geometry만으로 visible clipping을 판별할 수 없다는
점도 함께 증명됩니다. 전체 증거는
[`image-line-spacing.json`](../evidence/image-line-spacing.json)에 있으며, 다른 media
type, Word version, arbitrary DOCX 호환성은 주장하지 않습니다.

## 8. Recursive list depth와 Word numbering level

### 문제와 원인

재귀 문서 트리의 list depth와 Word numbering `ilvl`에 같은 초기값을 사용하면,
목록 노드 진입 시 depth를 증가시키는 traversal의 최상위 목록이 `ilvl=1`로 밀립니다.
그 결과 Word의 최상위 marker와 들여쓰기가 실제로는 두 번째 계층 규칙을 사용합니다.

### 해결과 검증

부모 depth를 `-1`로 시작해 첫 번째 보이는 목록을 `ilvl=0`으로 매핑합니다.
독립 [`list-numbering-fixture.ts`](../src/list-numbering-fixture.ts)는 4부터 시작하는
최상위 목록과 3부터 시작하는 중첩 목록을 Web `<ol start>` 및 DOCX `w:start` /
문단별 `w:ilvl`로 생성합니다. 구조 테스트와 실제 Edge/Word PDF는 시작 번호와 모든
필수 문장을 함께 검사하며 결과는
[`list-numbering.json`](../evidence/list-numbering.json)에 기록합니다. 이 결과는 해당
fixture와 기록된 renderer version에 한정되며 임의 목록의 동등성을 주장하지 않습니다.

## 9. Table-cell paragraph spacing and Word row inflation

### Problem and root cause

A fixed-width two-column table used the same 5 pt cell padding and 12.825 pt exact
line height in Web and DOCX, but Word rendered every row roughly 17 pt taller. The
DOCX cell paragraphs also received the surrounding table block's 7 pt `before` and
10 pt `after` spacing. Word includes those paragraph values inside each cell's row
height; Web used block spacing outside the table and only line height plus padding
inside cells.

### Solution

Keep table-level spacing separate from cell content. The independent corrected DOCX
retains fixed table/column widths, 5 pt cell margins, and exact cell line height while
setting each cell paragraph's `before` and `after` to zero. This is an adapter mapping
rule, not a reason to store OOXML units in shared document state.

### Verification and boundary

[`table-cell-spacing-fixture.ts`](../src/table-cell-spacing-fixture.ts) generates one
Web reference plus inherited-spacing and corrected DOCX variants. Native Edge and
Word PDFs are measured from their border grids by
[`verify-table-cell-spacing.py`](../tools/verify-table-cell-spacing.py). The evidence
in [`table-cell-spacing.json`](../evidence/table-cell-spacing.json) records the before
inflation and corrected row-height deltas with exact renderer versions. The result is
fixture- and version-scoped; it does not claim arbitrary-table or pixel equivalence.
