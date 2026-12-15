---
layout: project-case
title: NULVERIQ
permalink: /projects/nulveriq/
description: 개인정보에 관한 사실과 실제 권한을 분리하는 인증·선택적 공개 연구
excerpt: 개인정보에 관한 사실과 실제 권한을 분리하는 인증·선택적 공개 연구
classes: wide portfolio-page case-study-page
author_profile: false
toc: false
search: true
last_modified_at: '2026-12-15T00:00:00+09:00'
project_category: Privacy & Security Research
project_status: 로컬 개념 검증 · 독립 보안 감사 미실시
project_repo: https://github.com/bsjuuny/nulveriq
project_branch: main
project_commit: 5175c2ea74bd2479cf718b13749e6ab48677b662
project_stack:
- Java 21
- Spring Boot
- React
- TypeScript
- WebAuthn
- SD-JWT
- HPKE
- H2
project_flow:
- title: 신원·자격 발급
  text: 지갑과 발급자 역할 분리
- title: 제한된 사실 제시
  text: 서비스에 필요한 사실만 전달
- title: 서비스 검증
  text: 서비스별 경계에서 자격 확인
- title: 배송·복구 연구
  text: 배송 권한과 모의 복구 절차를 별도 실험
project_flow_note: 개념도는 서비스 간 책임 경계를 보여 줍니다. 각 단계가 제품 수준의 보안 검증을 마쳤다는 뜻은 아닙니다.
---

## 문제 정의
{: #problem}
개인에 관한 사실을 아는 것과 해당 개인의 권한을 행사하는 것은 구분해야 한다. 또한 서비스별로 필요한 사실만 전달할 수 있는지, 민감한 배송 정보의 이용 범위를 좁힐 수 있는지 연구할 필요가 있다.

## 해결 방향
{: #solution}
인증·자격 확인·배송·복구의 신뢰 경계를 분리하고, 사용자가 필요한 정보를 선택적으로 제시할 수 있는 로컬 데모를 구성한다. 핵심은 제품 수준의 보안을 선언하는 것이 아니라, 보호하려는 조건과 실제 한계를 직접 시험할 수 있게 만드는 것이다.


{% include case-study-flow.html %}

## 기술적 설계 및 판단
{: #decisions}
- WebAuthn 패스키 및 서비스별 인증 경계를 실험한다.
- SD-JWT와 키 바인딩으로 필요한 자격 사실을 제한적으로 제시하는 데모를 구성한다.
- 배송 정보에 HPKE를 적용하고 이용 상태를 관리하는 모델, 별도 키 보관소를 활용하는 연구 시나리오를 둔다.
- BBS 영지식증명 실험으로 연결 가능성 감소와 폐기·기기 결합 간 상충 관계를 살펴본다.
- Java 21/Spring Boot, React/TypeScript, 서비스별 H2 데이터베이스로 신뢰 경계를 구분하는 로컬 실험 구성을 사용한다.

## 근거와 검증 범위
{: #evidence}
1. [README 및 연구 한계](https://github.com/bsjuuny/nulveriq/blob/5175c2ea74bd2479cf718b13749e6ab48677b662/README.md) — 단계별 구현과 명시적인 보안 가정·제약.
2. [Shipment service test](https://github.com/bsjuuny/nulveriq/blob/5175c2ea74bd2479cf718b13749e6ab48677b662/server/carrier/src/test/java/demo/nulveriq/carrier/ShipmentServiceTest.java) — 배송 서비스에 대한 테스트 소스.
3. [Custodian release test](https://github.com/bsjuuny/nulveriq/blob/5175c2ea74bd2479cf718b13749e6ab48677b662/server/custodian/src/test/java/demo/nulveriq/custodian/ReleaseServiceTest.java) — 키 제공 횟수, 속도 제한 및 동시 요청을 고려한 테스트 소스.
4. [Browser demo test](https://github.com/bsjuuny/nulveriq/blob/5175c2ea74bd2479cf718b13749e6ab48677b662/web/e2e/demo.test.mjs) — 로컬 데모 검증 코드.

## 확인 가능한 결과와 한계
{: #limitations}
개념을 다양한 역할의 서비스와 브라우저 화면으로 구현하고, 보안 목표와 가정이 깨지는 경우를 문서화했다. 통신사·은행은 모의 제공자이며 실제 신원 확인이 아니다. BBS 실험은 완전한 비연결성을 증명하지 않으며 만료 시각 등 연결 단서가 남는다. 키 보관 및 브라우저 기반 오프라인 서명도 독립 보안 검증이나 물리적 격리를 대체하지 못한다. 외부 운영, 실제 개인정보 처리 또는 도용 방지 보장은 주장하지 않는다.

**다음 검증 과제:** 위협 모델과 보안 요구사항별 검증표, 합성 데이터 기반 실패 시나리오, 독립 전문가 리뷰. 실데이터 사용·공개 운영은 별도 안전성 평가 이후 판단.

## English summary
{: #english}

NULVERIQ is a local research prototype exploring separation of identity facts from authority, selective disclosure, and constrained access to delivery information. It documents limitations explicitly and uses simulated providers. It is not an audited or production-ready security product.
