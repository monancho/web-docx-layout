# Technical Asset Review Policy

이 문서는 Product 개발에서 얻은 재사용 가능한 기술 지식을 Product 코드와 분리해 검토·보존하는 상시 정책입니다. Product repository와 technical portfolio/reference repository는 목적, 범위, 검증, commit을 공유하지 않습니다.

## 기본 흐름

```text
Product Goal
    ↓
Product implementation
    ↓
Product verification
    ↓
Technical Asset Review
    ↓
┌───────────────────────┐
│ meaningful asset?     │
└───────────────────────┘
    │
 NO │ YES
    │   ↓
    │ classify scope
    │   ↓
    │ existing technical repository
    │ OR
    │ NEW_TECH_REPO_CANDIDATE
    ↓
Goal completion
```

Product 구현과 검증을 먼저 완료합니다. Technical Asset Review는 Product 구현을 technical repository에 복사하는 단계가 아니라, 실제 diff와 evidence에서 독립적인 기술 지식을 식별하는 단계입니다.

## Continuous extraction 계약

검증된 qualifying asset은 편의를 위해 별도의 나중 consolidation으로 미루지 않습니다.
다만 technical repository를 먼저 수정하지 않으며 다음 순서를 고정합니다.

```text
Product implementation
    ↓
Product tests
    ↓
native verification
    ↓
Product PASS
    ↓
actual diff / failure / fix / fresh evidence review
    ↓
Technical Asset Review and optional independent extraction
```

다음 조건을 모두 만족하면 같은 Product Goal의 후속 단계로 별도 사용자 승인 없이
자동 추출할 수 있습니다.

1. 실제 Product 구현, 실패, 또는 수정 과정에서 발견했다.
2. CRUD, UI, API, business logic, boilerplate, configuration이 아니다.
3. 다른 문서 제품에서도 재사용할 가치가 있다.
4. 다시 발견하기 비싸거나 비자명하다.
5. Product-specific 의미를 제거한 독립 최소 fixture로 설명할 수 있다.
6. test 또는 renderer evidence로 검증할 수 있다.
7. 이 repository에 동일 asset이 이미 존재하지 않는다.

이미 같은 asset이 있으면 중복 구현하지 않고 `ALREADY_COVERED`와 기존 commit/path를
보고합니다. Product UI, save/open, UUID/filesystem persistence, authentication/sharing,
preset catalog, generic REST/AI/MCP wiring, Product business rule, routine helper,
Goal/ADH 기록은 이 repository로 추출하지 않습니다.

## Technical Asset 정의

Technical Asset은 단순히 존재하는 코드가 아닙니다. 일반적으로 다음 조건 중 여러 개를 만족해야 합니다.

- 실제 engineering 작업에서 학습하거나 검증했다.
- 다시 발견하기에 비자명하거나 비용이 든다.
- Product business logic과 독립적이다.
- 다른 개발자에게 재사용 가능한 구현 또는 기술 reference가 된다.
- 설명할 수 있는 문제와 원인, 해결 방법이 있다.
- test 또는 evidence로 검증할 수 있다.
- 독립 문서와 최소 fixture로 이해시킬 만큼 내용이 있다.

적합한 예:

- renderer의 비자명한 동작
- document format 또는 protocol mapping
- platform 간 interoperability
- 어려운 OS/application automation
- 측정 가능한 performance 최적화
- 재사용 가능한 비교·검증 체계
- format-specific compatibility 지식

일반적으로 추출하지 않는 예:

- CRUD와 평범한 API route
- 단순 form과 routine React component
- boilerplate 또는 얇은 wrapper
- 단순 configuration
- 몇 분 안에 다시 만들 수 있는 generic helper
- Product domain과 분리하면 의미를 잃는 코드

## `web-docx-layout`의 범위

다음 finding이 비자명하고 독립적으로 재현 가능할 때 이 repository에 속할 수 있습니다.

- Web ↔ DOCX layout behavior
- Microsoft Word rendering과 Word-specific behavior
- OOXML layout mapping
- physical page geometry와 margin
- font, Korean/East Asian typography
- line/paragraph spacing과 text wrapping
- list, numbering, table, image
- section, page break, pagination
- header/footer와 page numbering
- Web/Word layout comparison
- layout regression fixture와 document-layout measurement

다음 기술은 이 repository에 넣지 않습니다.

- authentication, authorization, sharing permission
- database architecture, billing
- generic AI routing 또는 general MCP infrastructure
- deployment system
- 문서 조판과 무관한 frontend component
- 그 밖의 Product-specific application code

범위 밖 코드를 편의상 이 repository에 넣지 않습니다.

## 모든 Product Goal 종료 시 Review 절차

1. Product 구현과 Product 자체/native 검증을 먼저 완료하고 PASS를 확정한다.
2. 실제 code diff, failure, fix와 fresh evidence를 조사한다.
3. Technical Asset Review를 수행하고 routine Product code는 추출하지 않는다.
4. 이 repository의 remote를 fetch하고 actual latest `main`, clean/dirty state,
   현재 `TECHNICAL_ASSET_POLICY`, existing fixture/test/history를 확인한다.
5. 동일 asset이 이미 있으면 중복하지 않고 `ALREADY_COVERED`로 보고한다.
6. 의미 있는 새 asset이 범위에 속하면 Product dependency가 없는 최소 fixture로
   독립적으로 갱신하고 regression test를 추가한다.
7. Structural verification을 실행하고 관련 finding이면 actual Microsoft Edge와
   actual Microsoft Word를 각각 정확한 renderer identity로 검증한다.
8. capability 또는 public story가 실질적으로 바뀐 경우에만 public README를
   갱신하고, 새 finding은 `ENGINEERING_NOTES`/`DECISIONS`에 필요에 따라 기록한다.
9. repository full verification을 실행한다.
10. Product commit/push와 분리한 Conventional Commit을 만들고 별도로 push한다.
11. Force push나 history rewrite를 하지 않는다.
12. repository, start/final head, commit SHA, fixture와 verification을 결과에 보고한다.

Product와 technical repository의 변경을 하나의 commit에 섞지 않습니다.

## Failure evidence 보존

해결되지 않은 renderer divergence도 독립적이고 재현 가능하면 유효한 기술
evidence입니다. Page count나 geometry failure를 억지로 equality PASS로 바꾸지 않고,
fixture와 renderer version 범위, required-content 상태, provenance, measurement와
non-claim을 함께 기록합니다.

문제가 실제로 해결되었을 때만 `BEFORE`, `ROOT_CAUSE`, `SOLUTION`, `AFTER`,
`VERIFICATION`을 분리해 기록합니다. 원인을 입증하지 못한 workaround는 일반화된
root-cause finding으로 추출하지 않습니다.

## HWPX 경계

HWPX package, OWPML, Hancom automation에만 해당하는 finding은 이 repository에
넣지 않습니다. 필요하면 `NEW_TECH_REPO_CANDIDATE: hwpx-layout-interop`로 보고합니다.
Web/DOCX에도 독립적으로 일반화되고 검증된 cross-renderer physical-layout
methodology만 이 repository 범위에 들어올 수 있습니다.

## NEW_TECH_REPO_CANDIDATE

기술 자산이 기존 repository 범위에 속하지 않으면 `web-docx-layout`에 넣지 않고 `NEW_TECH_REPO_CANDIDATE`로 분류합니다.

새 public technical repository는 다음 조건을 모두 검토한 뒤에만 제안합니다.

- 독립적인 목적과 명확한 경계가 있다.
- 단편 snippet이 아니라 의미 있는 구현이 있다.
- Product를 모르는 독자도 이해할 수 있다.
- 자체 README를 만들 수 있다.
- 자체 test/evidence를 만들 수 있다.
- 향후 재사용 또는 reference 가치가 충분하다.

모든 helper script마다 repository를 만들지 않습니다. 실제 생성은 별도의 명시적 scope 결정을 요구합니다.

## Product Goal의 필수 최종 상태

모든 Product Goal은 완전 종료 전에 Review를 수행하고 다음 중 정확히 하나를 결과에 포함합니다.

```text
TECHNICAL_ASSET_REVIEW:
NONE
```

또는:

```text
TECHNICAL_ASSET_REVIEW:
ALREADY_COVERED
REFERENCE: <commit/path>
```

또는:

```text
TECHNICAL_ASSET_REVIEW:
UPDATED: <repository>
COMMIT: <sha>
SUMMARY: <short description>
```

또는:

```text
TECHNICAL_ASSET_REVIEW:
NEW_TECH_REPO_CANDIDATE: <short name>
SUMMARY: <why this should become an independent repository>
```

Goal 최종 보고는 Product 결과와 별도로 `RESULT`, `TECH_REPOSITORY`,
`START_TECH_HEAD`, `FINAL_TECH_HEAD`, `COMMIT`, `EXTRACTED_FINDING`,
`INDEPENDENT_FIXTURE`, `VERIFICATION`, `PRODUCT_CODE_COPIED: NO`를 요약합니다.

## 복사 가능한 상시 지침

아래 블록은 새 Product project의 `AGENTS.md`, project instructions 또는 kickoff 문서에 그대로 넣을 수 있습니다.

```text
At the end of every Product Goal, complete Product implementation, Product
tests, relevant native verification, and Product PASS first. Then inspect the
actual diff, failures, fixes, and fresh evidence for a continuous Technical
Asset Review; do not defer a qualifying asset merely for convenience.
A technical asset must be non-trivial, independently explainable, reusable as
engineering reference, separate from Product business logic, and testable or
evidenced. Do not extract CRUD, boilerplate, routine UI/API code, trivial
wrappers, or simple configuration.

If a meaningful asset fits an existing technical repository, extract it into
an independent minimal fixture, add regression tests and engineering notes,
run that repository's own verification, and commit and push it separately from
the Product repository. If it fits no existing scope, report it only as a
NEW_TECH_REPO_CANDIDATE; do not create or use a repository without a deliberate
scope decision. If the same asset already exists, report ALREADY_COVERED with
its commit/path instead of duplicating it. Preserve unresolved divergence as
fixture/version-scoped evidence. Never mix Product and technical-repository
commits.

Before marking the Product Goal complete, report exactly one status:

TECHNICAL_ASSET_REVIEW:
NONE

or:

TECHNICAL_ASSET_REVIEW:
ALREADY_COVERED
REFERENCE: <commit/path>

or:

TECHNICAL_ASSET_REVIEW:
UPDATED: <repository>
COMMIT: <sha>
SUMMARY: <short description>

or:

TECHNICAL_ASSET_REVIEW:
NEW_TECH_REPO_CANDIDATE: <short name>
SUMMARY: <why this should become an independent repository>
```
