한국어 | [English](README.en.md)

# Web DOCX Layout

[![Structural CI](https://github.com/monancho/web-docx-layout/actions/workflows/ci.yml/badge.svg)](https://github.com/monancho/web-docx-layout/actions/workflows/ci.yml)

하나의 문서·레이아웃 상태를 물리 단위로 해석해 Web과 DOCX를 생성하고, DOCX를 실제 Microsoft Word로 렌더링합니다. Web과 Word의 PDF에서 같은 텍스트 위치를 측정해 조판 차이를 JSON 증거로 남기는 소규모 기술 레퍼런스입니다.

## 왜 만들었나

브라우저와 Microsoft Word에 겉보기에 같은 스타일 값을 전달해도 실제 조판은 같지 않을 수 있습니다. 대표적으로 `line-height: 1.45` 같은 상대값은 두 렌더러가 서로 다른 의미로 해석할 수 있습니다.

이 구현은 상대값을 각 렌더러에 넘기지 않습니다. 공통 Resolver가 먼저 `10.5 pt × 1.45 = 15.225 pt`라는 절대 물리값을 만들고 Web과 DOCX adapter가 그 값을 함께 사용합니다.

```text
상대 스타일 입력
      ↓
공통 Layout Resolver
      ↓
절대 물리값 (mm / pt)
      ↓
   Web / DOCX
```

## 어떻게 동작하나

```text
Shared Document / Layout State
              │
              ↓
      Physical Layout Resolver
              │
      ┌───────┴────────┐
      │                │
      ↓                ↓
 Web Renderer      DOCX Renderer
      │                │
      ↓                ↓
 Edge → PDF           DOCX
                       │
                       ↓
                Microsoft Word
                       │
                       ↓
                      PDF
      │                │
      └───────┬────────┘
              ↓
       Layout Comparison
              ↓
       Structured Evidence
```

PDF는 source of truth가 아니라 렌더러 결과를 측정하기 위한 파생 증거입니다.

## 핵심 기술

- [공통 모델](src/model.ts): OOXML 단위를 노출하지 않는 `mm` / `pt` 기반 표현
- [물리값 Resolver](src/resolve.ts): 상대 line-height를 adapter 실행 전에 절대 point 값으로 확정
- [DOCX adapter](src/render-docx.ts): mm → twip, pt → half-point/twip 변환, exact line spacing, East Asian font mapping
- A4 page geometry, 20 mm margins, 실제 Word numbering, 고정 폭 table, 명시적 page break
- [Word 자동화](tools/render-word.ps1): COM `ExportAsFixedFormat`, 생성 프로세스 식별, 문서/COM/process 정리
- [Layout 비교](tools/compare-layout.py): PDF page geometry와 [fixture별 anchor 설정](config/anchors.json)을 이용한 x/y 좌표 차이 산출
- [구조 테스트](src/layout.test.ts): OOXML page size·margin·line spacing·font·numbering·table·page break 검사
- [DOCX package 재현성 fixture](src/docx-package-reproducibility.ts): 가변 ZIP/core timestamp와 외부 hyperlink relationship ID를 격리하고 제한된 canonicalization의 byte 안정성을 검증
- [Renderer-led page-flow fixture](src/page-flow-fixture.ts): 명시적 page break 없이 Edge/Word가 독립적으로 만든 pagination을 기록하며 shared pagination engine으로 오인하지 않음

DOCX 전용 twip, half-point, DXA 변환은 공통 모델이 아니라 DOCX adapter 내부에만 존재합니다.

## 실제 검증 결과

커밋된 한영 혼합 A4 fixture를 Microsoft Edge 151과 Microsoft Word 16.0으로 렌더링한 결과입니다. 원본 측정값과 파일 hash는 [`evidence/comparison.json`](evidence/comparison.json)에 있습니다.

| 검증 항목 | 결과 |
|---|---:|
| DOCX 생성 | PASS |
| Microsoft Word 렌더링 | PASS |
| Web / Word 페이지 수 | 2 / 2 |
| Web / Word automatic-flow 페이지 수 | 3 / 2 |
| 최대 page width 차이 | 0.24 pt |
| 최대 page height 차이 | 0.12 pt |
| 최대 anchor X 차이 | 0.48 pt |
| 최대 anchor Y 차이 | 0.92 pt |
| Reference renderer | NOT RUN |
| Pixel-perfect equality | 주장하지 않음 |

이 결과는 하나의 통제된 fixture에만 해당합니다. 임의의 Word 문서나 Word 버전 전체를 대표하는 범용 fidelity benchmark가 아닙니다.

별도의 automatic-flow fixture에는 명시적 page break가 없습니다. 커밋된 63행 table에서 Edge 151은 3페이지, native Microsoft Word 16.0은 2페이지를 만들었고 마지막 marker는 두 출력 모두에 남았습니다. Renderer provenance, hash, content check와 측정값은 [`evidence/page-flow-comparison.json`](evidence/page-flow-comparison.json)에 있습니다. 이는 shared physical input만으로 shared pagination이 보장되지 않는다는 fixture·version 한정 증거입니다.

## 결과 이미지

<table>
  <tr>
    <th align="center">Web — Microsoft Edge</th>
    <th align="center">DOCX — Microsoft Word</th>
  </tr>
  <tr>
    <td><img src="evidence/web-pages/page-1.png" alt="Microsoft Edge로 렌더링한 Web 첫 페이지"></td>
    <td><img src="evidence/word-pages/page-1.png" alt="Microsoft Word로 렌더링한 DOCX 첫 페이지"></td>
  </tr>
</table>

## 구현하면서 발견한 문제

- 상대 line-height를 Browser와 Word가 각각 해석하게 하면 같은 숫자도 다른 물리 간격이 될 수 있었습니다. 절대 point 값으로 한 번만 해석해 해결했습니다.
- HTML `style` 속성 안의 font-family quoting 오류가 Edge의 기본 font size를 적용시켜 최대 Y 차이를 `87.91 pt`까지 키웠습니다. PDF span의 실제 font size를 조사해 원인을 찾고 회귀 테스트를 추가했습니다.
- Word COM 자동화는 문서 close만으로 충분하지 않습니다. 이 스크립트는 자신이 생성한 WINWORD PID를 식별하고 종료 후 잔류 프로세스를 검사합니다.
- Automatic page flow는 renderer가 소유합니다. 명시적 break가 없는 동일 resolved physical state가 필수 content를 보존하면서도 Edge와 Word에서 서로 다른 페이지 수를 만들었습니다.

문제 → 원인 → 해결 → 검증 과정은 [`docs/ENGINEERING_NOTES.md`](docs/ENGINEERING_NOTES.md)에 정리했습니다.

## 실행 방법

### 구조 검증과 로컬 생성

Microsoft Word 없이 실행할 수 있습니다.

```powershell
npm ci
npm run typecheck
npm test
npm run generate
```

구조 CI는 Linux와 Windows에서 위 TypeScript/OOXML 검사와 생성 경로를 검증합니다. 이는 native Word verification을 의미하지 않습니다.

### Native Word 검증

```powershell
python -m pip install -r requirements.txt
npm run verify
```

전체 검증은 **Windows**, **Microsoft Word**, **Microsoft Edge**, **Python 3**, **PyMuPDF**가 필요합니다. LibreOffice 결과를 Microsoft Word 검증이라고 부르지 않습니다.

다른 fixture를 측정하려면 비교 엔진을 수정하는 대신 [`config/anchors.json`](config/anchors.json)의 anchor를 교체합니다.

## 지원 범위와 한계

이 저장소는 다음을 만들려는 프로젝트가 아닙니다.

- 문서 editor 또는 Word 대체재
- DOCX import engine
- 범용 document conversion platform
- 자동 pagination engine
- 모든 Word 문서·버전을 포괄하는 fidelity benchmark

현재 범위는 Web / DOCX / Microsoft Word / OOXML의 물리 조판 매핑과 재현 가능한 비교입니다. Automatic pagination divergence를 측정하지만 pagination engine을 구현하지는 않습니다. 페이지 수가 같다는 사실만으로 명시적 page break 보존을 증명하지 않으며, 해당 동작은 OOXML 구조 테스트로 별도 검증합니다.

기술 결정은 [`docs/DECISIONS.md`](docs/DECISIONS.md), 향후 Product 작업에서 기술 자산을 분리하는 기준은 [`docs/TECHNICAL_ASSET_POLICY.md`](docs/TECHNICAL_ASSET_POLICY.md)를 참고하세요.

## 인라인 이미지와 정확한 줄 간격

독립 fixture는 40 × 20 mm 진단 PNG를 고정하고 이미지 문단의 줄 간격만 바꿉니다.
본문 기본 스타일의 `exact` 줄 간격을 상속한 Microsoft Word 16.0 결과는 진단 색상
영역의 22.51%만 보였지만, 이미지 문단에 `w:line="240" w:lineRule="auto"`를
명시하자 Edge와 동일하게 83.29%가 보였습니다. 이미지 문단에서 `w:line`을 단순히
생략해도 기본 스타일의 exact 규칙은 해제되지 않습니다.

fixture, 구조 검사, renderer provenance, PDF hash, 물리 크기와 픽셀 측정은
[`evidence/image-line-spacing.json`](evidence/image-line-spacing.json)에 있습니다.
이 결과는 해당 fixture와 Word 16.0에 한정되며 모든 이미지 형식이나 Word 버전을
보증하지 않습니다.

## License

MIT © 2026 monancho
