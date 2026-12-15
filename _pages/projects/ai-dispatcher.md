---
layout: project-case
title: AI Dispatcher
permalink: /projects/ai-dispatcher/
description: AI 에이전트의 완료 선언 대신 실제 실행 결과로 코드 품질을 판단하는 제어 계층
excerpt: AI 에이전트의 완료 선언 대신 실제 실행 결과로 코드 품질을 판단하는 제어 계층
classes: wide portfolio-page case-study-page
author_profile: false
toc: false
search: true
last_modified_at: '2026-12-15T00:00:00+09:00'
project_category: AI Engineering
project_status: 개인 연구 · 사전 출시
project_repo: https://github.com/bsjuuny/ai-dispatcher
project_branch: ai/harness-v4
project_commit: 6abf4b79d3df7de9939b04deb55ffe2888528386
project_stack:
- TypeScript
- Node.js
- Git worktree
- SQLite
- Claude Code
- Codex
- Local LLM
project_flow:
- title: 작업 접수
  text: 작업 분류 및 실행 모델 선택
- title: 격리 구현
  text: 작업별 Git worktree에서 구현
- title: 검증 및 리뷰
  text: 명령 실행과 리뷰 결과로 판정
- title: 최종 반영
  text: 검토한 상태 확인 후 반영; 실패 시 중단
project_flow_note: 실행 이력과 감사 이벤트는 별도로 SQLite에 기록합니다. 실제 PR·CI 자동 연동 검증은 추가 과제입니다.
---

## 문제 정의
{: #problem}
AI 코딩 에이전트의 완료 선언만으로 코드가 정상 동작한다고 판단하기 어렵다. 여러 에이전트가 같은 작업에 관여하면 수정 충돌, 검증 누락, 검토한 코드와 실제 커밋 내용 불일치 등의 문제가 더 중요해진다.

## 해결 방향
{: #solution}
모델을 단순 호출하는 도구 대신, 작업 분류부터 구현·검증·리뷰까지 제어하는 CLI 기반 orchestration layer를 구성한다. 모델의 자연어 답변과 실제 검증 결과를 분리하고, 실패하거나 검증이 부족한 작업이 자동 반영되지 않도록 한다.


{% include case-study-flow.html %}

## 기술적 설계 및 판단
{: #decisions}
- Claude Code·Codex·로컬 모델에 공통 실행 계층을 두되, CLI와 HTTP 호출 방식의 차이를 어댑터로 분리한다.
- 코드 변경은 Git worktree에서 격리하고, 품질 판단은 설정된 실제 명령의 종료 코드에 맡긴다.
- 검사 명령이 없으면 성공으로 간주하지 않는다. 검토 후 작업 내용이 바뀌는 경우의 반영 안전장치와 기본 비활성화된 자동 반영 정책을 둔다.
- SQLite에 실행 이력과 감사 이벤트를 남긴다. 단일 프로바이더 자기 리뷰와 저위험 작업의 리뷰 생략은 독립 검토가 아니라는 점을 명시한다.

## 근거와 검증 범위
{: #evidence}
1. [Architecture Decision Record](https://github.com/bsjuuny/ai-dispatcher/blob/6abf4b79d3df7de9939b04deb55ffe2888528386/docs/architecture.md) — 어댑터 구조와 SQLite 선택 등 결정 근거.
2. [Harness quality-gate tests](https://github.com/bsjuuny/ai-dispatcher/blob/6abf4b79d3df7de9939b04deb55ffe2888528386/tests/unit/harness-quality-gate.test.ts) — 실패 종료 코드가 성공 문자열보다 우선하며 명령 미설정은 실패 처리되는 테스트.
3. [Content-hash lock tests](https://github.com/bsjuuny/ai-dispatcher/blob/6abf4b79d3df7de9939b04deb55ffe2888528386/tests/unit/content-hash-lock.test.ts) — 실제 Git 저장소에서 커밋되지 않은 수정도 감지하는 테스트.
4. [README](https://github.com/bsjuuny/ai-dispatcher/blob/6abf4b79d3df7de9939b04deb55ffe2888528386/README.md) — 가짜 에이전트 데모, 구현·검증 상태 구분.

## 확인 가능한 결과와 한계
{: #limitations}
확인 가능한 성과는 실패를 명시적으로 처리하는 제어 흐름과 검증 시나리오를 저장소에 남긴 것이다. 실제 Claude/Codex CLI, GitHub PR/CI, Herdr/Jev 통합은 현재 코드 기준 라이브 재검증되지 않았고 Ollama도 일부 기능에 한정된다. 이번 포트폴리오 작성에서 테스트를 새로 실행하지 않았으며 생산성·비용 절감 수치는 측정하지 않았다.

**다음 검증 과제:** 실제 두 CLI의 재현 가능한 end-to-end 시나리오, 실패·재시도·리뷰 이력, 작업 소요 시간과 품질 지표를 동일 조건에서 수집.

## English summary
{: #english}

AI Dispatcher is a personal, pre-release control plane for coding agents. It isolates code-changing tasks in Git worktrees and uses deterministic command results, review steps, and commit gates to assess outcomes. The repository contains mock-based control-flow tests; live end-to-end integrations have not been re-verified.
