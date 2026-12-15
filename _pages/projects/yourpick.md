---
layout: project-case
title: YourPick
permalink: /projects/yourpick/
description: 유치원·어린이집의 검색과 비교를 지원하는 정적 웹 제품 및 안전한 데이터 수집 구조
excerpt: 유치원·어린이집의 검색과 비교를 지원하는 정적 웹 제품 및 안전한 데이터 수집 구조
classes: wide portfolio-page case-study-page
author_profile: false
toc: false
search: true
last_modified_at: '2026-12-15T00:00:00+09:00'
project_category: Frontend & Data Products
project_status: 정적 웹 애플리케이션 · 현재 운영 지표 미검증
project_repo: https://github.com/bsjuuny/yourpick
project_branch: main
project_commit: ed7a5bca8c582512546da06eee998a588d5fbe1a
project_stack:
- Next.js
- TypeScript
- Tailwind CSS
- React Query
- Zustand
- Static Export
project_flow:
- title: 사전 검사
  text: 데이터 API 설정·인증 검사
- title: 임시 수집
  text: 지역별 데이터를 별도 경로에 저장
- title: 데이터 반영
  text: 완료 시에만 새 JSON 반영
- title: 검색 및 비교
  text: 정적 웹 화면에서 최대 5개 기관 비교
project_flow_note: 수집 실패 시 이전 정상 데이터와 수집 이력을 보존합니다. Next.js 서버 없이 정적 호스팅에 배포하는 구조입니다.
---

## 문제 정의
{: #problem}
유치원·어린이집 선택 시 기관 유형, 운영 정보와 위치를 따로 확인하기 번거롭다. 데이터 품질이 일정하지 않은 경우 잘못된 위치나 일부 수집 실패가 탐색 경험 전체에 영향을 준다.

## 해결 방향
{: #solution}
Next.js의 정적 내보내기 기능으로 별도 Node.js 서버 없이 검색·비교 경험을 제공하는 구조를 설계한다. 데이터 갱신은 프런트엔드 배포와 분리하고 수집 실패가 기존 데이터를 훼손하지 않도록 한다.


{% include case-study-flow.html %}

## 기술적 설계 및 판단
{: #decisions}
- Next.js App Router, TypeScript, Tailwind CSS 기반으로 정적 호스팅 및 서브 디렉터리 배포에 대응한다.
- React Query와 Zustand를 활용하는 데이터 캐싱·비교 상태 구조, URL 기반 조회 조건을 사용한다.
- 기관을 선택해 최대 5개까지 나란히 비교할 수 있는 사용자 흐름을 제공한다.
- 전체 수집과 명시적인 부분 수집을 구분하고 API 사전검사 후 임시 경로에 수집한다. 실패한 경우 기존 데이터와 수집 이력을 유지하는 방식이다.
- 잘못된 좌표를 그럴듯한 위치로 바꿔 보여 주기보다 확인되지 않은 위치로 취급하는 테스트를 둔다.

## 근거와 검증 범위
{: #evidence}
1. [README](https://github.com/bsjuuny/yourpick/blob/ed7a5bca8c582512546da06eee998a588d5fbe1a/README.md) — 정적 배포, 비교 기능 및 데이터 갱신 정책.
2. [Next configuration](https://github.com/bsjuuny/yourpick/blob/ed7a5bca8c582512546da06eee998a588d5fbe1a/next.config.ts) — 정적 export 설정.
3. [Data preflight tests](https://github.com/bsjuuny/yourpick/blob/ed7a5bca8c582512546da06eee998a588d5fbe1a/tests/data-preflight.test.cjs) — 필수 설정 누락 시 네트워크 요청 전 중단, 명시적 부분 수집과 키 비노출을 검증하는 코드.
4. [Coordinate tests](https://github.com/bsjuuny/yourpick/blob/ed7a5bca8c582512546da06eee998a588d5fbe1a/tests/coordinates.test.cjs) — 잘못된 좌표, 지역 불일치, 알려진 대체 좌표 및 경계 조건 대응.

## 확인 가능한 결과와 한계
{: #limitations}
비교형 프런트엔드와 데이터 안전성을 함께 설계한 사례다. 현재 전국 데이터의 정확한 기관 수, 실시간 가용성, 데이터의 완전성, 실사용자 만족도나 접근성 평가 점수는 이번 검토에서 확인하지 않았다. 좌표 지역 일치 검사가 실제 건물 위치의 정확성을 의미하는 것은 아니다.

**다음 검증 과제:** 최신 manifest 기준 기관·지역 수, 유효 좌표 비율, 모바일 검색·비교 완료율, 성능·접근성 검사 결과.

## English summary
{: #english}

YourPick is a childcare comparison application designed for static hosting. The frontend supports filtered search and comparison of up to five institutions, while a separate ingestion workflow checks configuration and preserves previously collected data on failure. Current data coverage and live service metrics require separate verification.
