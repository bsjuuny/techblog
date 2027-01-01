---
title: "Claude 채팅 제목과 위치 정보가 사기 방지 업체에 전달된 사고, 공식 안내 정리"
date: 2027-01-01 15:00:00 +0900
categories:
  - ai-coding
  - security
category_label: "AI Coding · Security"
tags:
  - AI
  - Claude
  - Privacy
  - Security
excerpt: "Anthropic이 Claude 채팅·프로젝트·아티팩트 제목과 일부 위치 정보를 사기 방지 업체 Sift에 잘못 보냈다고 공식 안내했습니다. 무엇이 공유됐고 어느 제품이 영향을 받았는지, 지금 할 일을 공식 페이지 기준으로 정리합니다."
toc: true
toc_sticky: true
---

> **먼저 알아 둘 것**  
> 이 글은 Anthropic 고객지원 센터의 공식 안내 페이지를 읽고 정리한 것입니다. 제 계정이 영향을 받았는지는 확인하지 않았습니다.  
> 공식 페이지에 없는 내용(영향받은 사용자 수, 발견 경위 등)은 "확인되지 않음"으로 적었습니다. 상황이 갱신될 수 있으니 공식 페이지를 다시 확인하세요.
{: .notice--warning}

## 한 줄 요약

Anthropic은 Claude 사용 중 생성되는 **채팅·프로젝트·아티팩트 제목**과, 일부 경우 **모바일 위치 정보**를 사기 방지 업체 Sift에 잘못 보냈다고 밝혔습니다. 공식 안내는 "Sift가 이 데이터를 모두 필요로 하지 않으며, 우리가 보내지 말았어야 했다"고 인정합니다.

## 무엇이 공유됐나

| 항목 | 공식 안내 내용 |
| --- | --- |
| 채팅·프로젝트·아티팩트 제목 | 대부분 Claude가 자동 생성한 짧은 요약이지만, 프롬프트를 **그대로 인용한 경우도 있을 수 있음** |
| 전체 대화 | **공유되지 않음** |
| 페이지 주소(URL) | 링크에 미리 채워진 프롬프트가 주소에 포함될 수 있었음. Claude Console에서는 검색어, 사용량 필터, Playground 프롬프트의 앞부분이 주소에 들어갔을 수 있음 |
| API 요청·응답 | 공유되지 않음 |
| 모바일 위치 | "제한적인 경우", 모바일 앱에 위치 접근을 허용한 사용자 |

제목이 "요약"이라고 해도 프롬프트를 그대로 옮긴 경우가 있을 수 있다는 점이 핵심입니다. 제목에 이름, 회사명, 내부 프로젝트명 같은 민감한 내용을 적었다면 그 부분이 전달됐을 수 있습니다.

Sift는 제목 데이터를 자사 모델 학습에 쓰지 않는다고 Anthropic에 확약했다고 합니다.

## 어느 제품이 영향을 받았나

**제목이 공유된 제품과 기간**

- Claude 웹·Claude Desktop(모든 플랜): 2024년 6월 ~ 2026년 12월
- 웹의 Claude Code: 2026년 1월 ~ 5월
- Claude Desktop 안의 Claude Code: 2026년 1월 ~ 12월
- 웹·Desktop의 Claude Duet: 2026년 9월 ~ 12월

**제목이 공유되지 않은 제품**

- Claude API
- Amazon Bedrock, Google Vertex AI, Microsoft Foundry
- 터미널(CLI)에서 쓰는 Claude Code
- 서드파티(3P) 모드의 Claude Desktop
- Claude for Government

**위치 정보**는 2025년 9월부터 2026년 7월 사이에 출시된 모바일 앱 버전이 대상이며, Anthropic은 "계속 조사 중"이라고 밝혔습니다.

## Anthropic이 한 일과 약속한 일

- 모든 사용자에 대해 문제를 수정하고 있습니다. (공식 안내 표현은 "fixing the issue"이며, 전송이 완전히 멈췄다는 명시적인 문장은 없었습니다.)
- Sift가 관련 데이터를 자사 시스템에서 삭제하는 작업을 진행 중입니다. 삭제 완료 여부는 안내에 적혀 있지 않습니다.
- 다른 모든 업체와 공유하는 데이터도 점검 중이며, 추가 소식을 공유하겠다고 했습니다.
- 이 안내 페이지 자체가 사용자 통지입니다. 별도의 이메일이나 앱 내 알림은 안내에 나와 있지 않았습니다.

## 지금 할 일

공식 안내가 사용자에게 권하는 조치는 다음과 같습니다.

1. **모바일 앱 업데이트**: iOS·Android 앱을 버전 1.260709 이상으로 올립니다.
2. **웹과 Desktop**: 열려 있는 Claude 웹·Claude Duet 탭을 새로고침하고, Claude Desktop은 재시작합니다.

추가로 스스로 해 볼 수 있는 점검입니다. 이 부분은 공식 안내에 있는 내용이 아니라 제 의견입니다.

- 채팅 제목에 개인정보나 회사 기밀이 들어간 것이 있는지 훑어 봅니다. 제목은 프롬프트를 그대로 인용할 수 있습니다.
- 모바일 앱의 위치 접근 권한이 꼭 필요한지 확인하고, 필요하지 않으면 끕니다.
- 앞으로 링크에 미리 채운 프롬프트(`?q=` 같은 형태)에 민감한 내용을 넣지 않습니다.

## 확인되지 않은 것

- 영향받은 사용자 수와 발견 경위는 공식 안내에 없습니다.
- Sift의 삭제가 끝났는지, 감사 결과가 어떤지도 아직 없습니다.
- 다른 매체에서 이 사건과 함께 언급하는 별도의 실험이나 코드 유출 이야기는 공식 안내 페이지에서 확인하지 못해서 이 글에서 다루지 않았습니다.
- 영향을 받았는지 내 계정 단위로 확인하는 방법은 공식 안내에 없었습니다.

## 출처

- Anthropic, [Chat titles and location data erroneously shared with our fraud prevention provider](https://support.claude.com/en/articles/19350237-chat-titles-and-location-data-erroneously-shared-with-our-fraud-prevention-provider) (Claude 고객지원 센터, 페이지에는 날짜 없이 "Updated today"로만 표시, 관련 보도는 2027-01-01)
- Security Affairs, [Anthropic Admits Sharing Claude Users' Chat Titles and Location Data With Fraud Detection Vendor](https://securityaffairs.com/206990/cyber-crime/anthropic-admits-sharing-claude-users-chat-titles-and-location-data-with-fraud-detection-vendor.html) (2027-01-01, 위 공식 안내를 인용한 보도)
