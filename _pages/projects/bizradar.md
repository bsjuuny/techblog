---
layout: project-case
title: BizRadar
permalink: /projects/bizradar/
description: 흩어진 공공 입찰과 지원사업 정보를 수집하고 원문에 근거한 검토를 지원하는 도구
excerpt: 흩어진 공공 입찰과 지원사업 정보를 수집하고 원문에 근거한 검토를 지원하는 도구
classes: wide portfolio-page case-study-page
author_profile: false
toc: false
search: true
last_modified_at: '2026-12-15T00:00:00+09:00'
project_category: Grounded AI & Data Engineering
project_status: Self-hosted MVP · 공개 운영 서비스 아님
project_repo: https://github.com/bsjuuny/bizradar
project_branch: master
project_commit: 9c6b3e9c67bb9e05d8515635bb28097c73570247
project_stack:
- Next.js
- Python
- Supabase
- PostgreSQL
- Ollama
- Telegram
project_flow:
- title: 공고 수집
  text: 공식 출처의 비정형 공고 정규화
- title: 추출 및 대조
  text: 로컬 LLM 추출값과 원문 대조
- title: 규칙 기반 매칭
  text: 기업 프로필과 결정적 규칙으로 점수 산출
- title: 검색 및 검토
  text: DB를 공유하는 웹 앱과 알림
project_flow_note: Next.js 웹 앱과 Python worker는 Supabase 데이터베이스를 통해 연결됩니다. AI 요약의 사실성 및 라이브 출처 연동은 별도 검증이 필요합니다.
---

## 문제 정의
{: #problem}
공공 IT 입찰·정부 지원·공모전 정보가 여러 출처에 흩어져 있어 반복 검색과 중복 검토가 필요하다. LLM은 비정형 공고를 요약할 수 있지만, 공고에 없는 자격·기술 요구사항을 추론하면 지원 판단에 오해가 생길 수 있다.

## 해결 방향
{: #solution}
공식 출처 수집과 정규화, 분석, 기업 프로필 기반 우선순위 판단을 분리한다. AI 분석의 결과를 원문과 대조하고, 매칭 점수는 규칙으로 산출하여 로직을 설명할 수 있도록 한다.


{% include case-study-flow.html %}

## 기술적 설계 및 판단
{: #decisions}
- 웹 앱과 Python worker는 데이터베이스를 통해 연결하며 웹에서 직접 LLM을 호출하지 않는다.
- 나라장터, K-Startup, 기업마당, 공공데이터포털 공고 등을 수집하는 구조를 둔다.
- 일부 추출값은 원문에 있는지 검사하고, AI 사용 정책이 명확하지 않은 공모전은 UNKNOWN 상태로 둔다.
- 기업 등록 승인과 검토 큐, 데이터베이스 접근 경계, 알림 조건을 고려한다.

## 근거와 검증 범위
{: #evidence}
1. [Architecture](https://github.com/bsjuuny/bizradar/blob/9c6b3e9c67bb9e05d8515635bb28097c73570247/docs/ARCHITECTURE.md) — 런타임 분리, 인증 경계, AI 및 매칭 구성.
2. [Grounding tests](https://github.com/bsjuuny/bizradar/blob/9c6b3e9c67bb9e05d8515635bb28097c73570247/worker/tests/test_analysis_grounding.py) — 원문에 근거 없는 추출값 제거 및 용어 경계 검사.
3. [Date/parser tests](https://github.com/bsjuuny/bizradar/blob/9c6b3e9c67bb9e05d8515635bb28097c73570247/worker/tests/test_challenge_parsers.py) — 연도 생략, 상대 날짜, 미확정 마감일 등 처리 테스트.
4. [Latest reviewed commit](https://github.com/bsjuuny/bizradar/commit/9c6b3e9c67bb9e05d8515635bb28097c73570247) — 연말·연초 접수 기간 오류, 수정된 마감일로 인해 발생하는 중복 키 충돌의 수정 기록.

## 확인 가능한 결과와 한계
{: #limitations}
비정형 정보를 검토 가능한 데이터로 변환하는 파이프라인과 원문 대조·규칙 기반 매칭의 설계를 확인했다. LLM 요약 자체의 사실성은 검증되지 않으며, 자동 지원 자격 판정이나 개인 개발자 모드는 구현 완료로 표현하지 않는다. 오프라인 fixture/mock 테스트는 실제 외부 API 가용성이나 전체 수집 품질을 보장하지 않는다.

**다음 검증 과제:** 수집 누락·중복률, 필드 추출 정밀도, UNKNOWN 비율, 원문 기준 샘플 검수와 실제 연동 테스트.

## English summary
{: #english}

BizRadar is a self-hosted MVP that aggregates Korean public-sector tenders, support programs, and contests. It separates collection and analysis from the web layer, checks selected AI-extracted fields against source text, and uses deterministic matching. It does not provide automated eligibility verdicts.
