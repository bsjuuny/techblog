---
layout: project-case
title: Kids-Yeyak
permalink: /projects/kids-yeyak/
description: 여러 서울 지역 프로그램을 모아 접수 시간과 대상에 맞춰 탐색하는 비공식 가족 서비스
excerpt: 여러 서울 지역 프로그램을 모아 접수 시간과 대상에 맞춰 탐색하는 비공식 가족 서비스
classes: wide portfolio-page case-study-page
author_profile: false
toc: false
search: true
last_modified_at: '2026-12-15T00:00:00+09:00'
project_category: Civic Tech & Resilient UX
project_status: 개인 비공식 프로젝트 · 실기기 검증 별도
project_repo: https://github.com/bsjuuny/kids-yeyak
project_branch: main
project_commit: a507d2b20aeb1f964bfc41e5ebc9515fea60ccee
project_stack:
- Node.js
- HTML
- CSS
- JavaScript
- Public data
- Conditional GET
project_flow:
- title: 출처별 수집
  text: 다섯 출처의 프로그램 정보 수집
- title: 정규화
  text: 아이·가족 대상, 일정, 지역 정보 정리
- title: 정적 자료 제공
  text: JSON을 브라우저에서 검색 및 필터링
- title: 최신성 관리
  text: KST 상태 재계산과 조건부 갱신
project_flow_note: 네트워크 갱신 실패 시 이전 정상 자료를 유지합니다. 회차별 잔여석을 임의로 추정하지 않습니다.
---

## 문제 정의
{: #problem}
아이와 함께 참여할 수 있는 서울 프로그램이 여러 기관에 흩어져 있어 날짜·연령·지역·접수 상태를 한 번에 확인하기 어렵다. 접수 상태는 시간에 따라 바뀌며, 네트워크 장애나 오래된 자료가 검색 경험을 훼손할 수 있다.

## 해결 방향
{: #solution}
다섯 정보 출처의 프로그램을 공통 형태로 정규화하고, 빌드 과정 없는 정적 웹페이지에서 조회하도록 한다. 데이터 갱신과 시간에 따른 상태 계산을 분리하여 불필요한 네트워크 요청을 줄이는 설계를 적용한다.


{% include case-study-flow.html %}

## 기술적 설계 및 판단
{: #decisions}
- Node.js 기반 수집기와 HTML/CSS/JavaScript 사용자 화면을 분리한다.
- 접수 상태를 한국 표준시 기준으로 계산하며, 일정한 주기 및 화면 복귀 시 조건부 요청을 활용한다.
- 새 자료 조회에 실패하면 이전 정상 자료를 유지하며, 지역 필터와 찜 상태를 보존하는 시나리오를 검증할 수 있게 했다.
- 확인할 수 없는 잔여석이나 비용은 추정하지 않고 공식 원문 확인을 안내하는 방향을 적용한다.
- 데이터·실제 알림 발송·비밀 정보·운영 배포 스크립트는 공개 저장소에 포함되지 않는다.

## 근거와 검증 범위
{: #evidence}
1. [README](https://github.com/bsjuuny/kids-yeyak/blob/a507d2b20aeb1f964bfc41e5ebc9515fea60ccee/README.md) — 다섯 출처, 이용 조건, 정적 웹 구조, 실행과 제약.
2. [Refresh tests](https://github.com/bsjuuny/kids-yeyak/blob/a507d2b20aeb1f964bfc41e5ebc9515fea60ccee/test/site-refresh.test.mjs) — 시간 변화 시 추가 요청 없는 접수 상태 갱신, 화면 복귀·조건부 GET·필터와 찜 유지 테스트.
3. [Hub collector tests](https://github.com/bsjuuny/kids-yeyak/blob/a507d2b20aeb1f964bfc41e5ebc9515fea60ccee/test/hub.test.mjs) — 대상 분류, 알 수 없는 비용·기간, 비정상 수집과 일부 실패 처리 테스트.
4. [Alert rules UI tests](https://github.com/bsjuuny/kids-yeyak/blob/a507d2b20aeb1f964bfc41e5ebc9515fea60ccee/test/alert-bot.test.mjs) — 알림 조건 저장, 다른 채팅방 입력 무시, 빈 조건 활성화 방지, 상태 편집 테스트.

## 확인 가능한 결과와 한계
{: #limitations}
생활 속 반복 탐색 문제를 데이터 정규화와 상태 관리로 해결하려는 사례로, 정적 웹 환경에서 최신성과 안정성을 함께 고려한 테스트를 확인했다. 서울시·자치구 공식 서비스가 아니고, 대상 분류가 틀릴 수 있다. 서울 공공예약 출처는 회차별 잔여석을 제공하지 않으며, 일부 출처의 데이터 재사용 조건은 아직 확인되지 않았다. 실제 iPhone·Android·스크린리더 검수와 운영 이용 지표도 확인되지 않았다.

**다음 검증 과제:** 각 제공처 재사용 조건 확인, 수집 누락·분류 정확도 샘플 리뷰, 실기기·접근성 테스트, 갱신 실패 시 사용자 안내 검수.

## English summary
{: #english}

Kids-Yeyak is an unofficial personal project aggregating children's and family programs from five Seoul-related information sources. It emphasizes resilient refresh, time-based booking-state calculation, and preserving user filters and favorites. It does not claim official affiliation, guaranteed availability, or verified reuse rights for every source.
