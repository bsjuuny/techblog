---
title: "Skydive 대항마 3종과 원격 데스크톱·호환 레이어 점검"
date: 2026-12-19 01:35:50 +0900
categories:
  - github-radar
  - generated
category_label: "GitHub Radar · Auto"
tags:
  - Auto Generated
  - GitHub
  - Open Source
excerpt: "OpenAI Skydive 대안을 내세운 데스크톱 에이전트 3종과 초경량 원격 데스크톱, Xbox 호환 레이어를 README 근거로 점검합니다."
toc: false
---

> **자동 생성 안내**  
> 이 글은 매일 정해진 시각에 GitHub Search API에서 가져와 성장 속도와 활동성을 기준으로 선정한 데이터를 근거로 AI(Claude)가 자동으로 작성하고, 자동 검수(팩트·SEO·UX 기준)를 통과한 뒤 사람의 사전 검토 없이 자동 발행됩니다. 오류가 있을 수 있습니다.
{: .notice--warning}

<!-- generator-runtime: {"sha": "aab84f7ac02ca8ea2a2ae8c3a7028118f0d7de3e", "branch": "master", "files": {"daily_runtime.py": "21d242511f35f976c917f20f0d4e9cde664f0fc98fb03691b4505f02cce35e26", "generate_daily_post.py": "a6acf972718c2df28fb7e871877143e9d1862d46871ab87869c5c5745c786167", "make_og_image.py": "3e8cd647eec138945ebaee6f1fd25bea6d803bd2ce923c3dd63a68bd26e17908", "normalize_post_meta.py": "92346af1d91744be1ae50ba52eeb789b00ad952b978e433fae26dbc02fa9c924", "post_meta.py": "e7652b1eaff78c36af0a09ca939d6dbf3fc687f7932fbc8f7fe611fa5ba45c64", "source_evidence.py": "e5008204d3bc279eb2a783c954d06a96abe264fc282e4ad13ce4967aebf32f6c", "test_branding.py": "4037f44f91aee6fc3ff2f9b00c87313ec96e7cd18b4fcd040345d5b975b3b4f9", "test_case_studies.py": "0d79aa4643a6f5f816599004117f45277e79c7c905724221a37ea5f955905b68", "test_daily_runtime.py": "250e050832f6604be6d5c4b8897643170f29f618013ed813260144dde9443c80", "test_generate_daily_post.py": "fecd53c3cec2de0b2b06c23d73c2af29c05cb81f04a17b30a2ca7057ed9940e8", "test_publication_outcome.py": "d4c48db997ad892e4598c1c87ec3dd5aa2ac95ab0e152d6f1c946f798e3a604d", "test_source_evidence.py": "06e68452d8c41908473c67503a9722f67ccaac419d6fd5d6be2a6f6f0f66e90b", "verify_site.py": "fb650a2d2fcd749b929faf21c1555007008d7be623aca0a2ea128054526c092a"}} -->
## 이번 주 GitHub Radar: OpenAI Skydive 대항마들과 원격 제어 도구

이번 주는 음성·화면 제어 에이전트 3종과 원격 데스크톱, 게임 호환 레이어가 눈에 띄었습니다. 다섯 저장소 모두 생성된 지 20일이 채 안 된 신생 프로젝트이고, GitHub 저장소 정보 기준으로 stars가 짧은 기간에 크게 늘었습니다. 다만 '생성 후 일평균 stars'는 현재 총 stars를 생성 일수로 나눈 근사치일 뿐이고, 실제 일별 증가 추이나 GitHub 공식 트렌딩 점수는 아니라는 점을 먼저 밝힙니다.

## walidboulanouar/freefall — OpenAI Skydive 대항마는 어디까지 왔나

freefall은 macOS용 음성·화면 에이전트로, OpenAI Skydive의 오픈소스 대안을 표방합니다. GitHub 저장소 정보 기준 언어는 Python, 생성 후 4일째 현재 stars 29,517개, 라이선스는 MIT입니다. 프로젝트 README에 따르면 OpenAI, Anthropic, Gemini, OpenRouter 또는 로컬 모델까지 어떤 모델과도 연동 가능하고, 화면·음성을 스트리밍하면서 말하는 도중에도 동작을 시작한다고 설명합니다(https://github.com/walidboulanouar/freefall).

같은 README는 버전 0.3.0(2026년 12월 17일 기준)이 macOS·Windows·Linux용으로 배포되지만 Windows와 Linux는 프리뷰 단계이고 Windows MSI는 아직 서명되지 않았다고 명시합니다. macOS 앱도 Apple Developer ID 서명이 안 되어 있어 첫 실행 시 수동으로 차단을 해제해야 합니다. 4일 만에 3만에 가까운 stars가 쌓인 배경이 무엇인지는 README만으로는 확인되지 않습니다. 실제 동작 안정성과 Windows·Linux 프리뷰의 완성도는 별도로 확인이 필요합니다.

## saadkamal/opensky — ChatGPT 로그인으로 쓰는 데스크톱 에이전트

opensky도 OpenAI Skydive 대안을 표방하는 macOS·Windows·Linux용 데스크톱 에이전트입니다. GitHub 저장소 정보 기준 언어는 JavaScript, 생성 후 5일째 현재 stars 5,493개, 라이선스 MIT입니다. 프로젝트 README에 따르면 ChatGPT 계정으로 로그인하거나 자신의 API 키를 쓰거나, 로컬에서 완전히 돌리는 세 가지 방식을 지원한다고 설명합니다(https://github.com/saadkamal/opensky).

README는 0.9.2 버전 릴리스와 SHA-256 체크섬을 제공하고, Mac·Windows용 인스톨러를 공식 다운로드로 안내합니다. 74개 언어 지원 문서도 링크되어 있습니다. 다만 "Opensky vs OpenAI Skydive" 비교 섹션의 구체적 수치는 이번 evidence에서 확인되지 않습니다. 음성 기능의 실제 지연 시간이나 오프라인 모드의 정확도는 추가 확인이 필요합니다.

## skuza-oss/vodka — Xbox Series 호환 레이어, 법적 소지가 가장 신경 쓰이는 지점

vodka는 Windows용 D3D12 기반 Xbox Series 호환 레이어이자 데스크톱 런처입니다. GitHub 저장소 정보 기준 언어는 HLSL, 생성 후 13일째 현재 stars 13,848개, 라이선스 GPL-3.0입니다. 프로젝트 README에 따르면 `larp`라는 기존 Xbox Series 호환 레이어의 포크이며, 저장소와 릴리스 ZIP에는 게임 파일이나 SDK 바이너리가 전혀 포함되어 있지 않고 사용자가 직접 게임 사본을 준비해야 한다고 명시합니다(https://github.com/skuza-oss/vodka).

하드웨어 요구사항도 구체적으로 밝히고 있습니다.

- NVIDIA RTX 또는 AMD Radeon RX 6000 이상(RDNA2+), VRAM 8GB 이상
- AMD Radeon 지원은 실험적 단계이며 고사양 카드에서도 크래시나 텍스처 누락이 보고됨
- Windows 10/11 x64, AVX2 지원 x86-64-v3 CPU 필요, Direct3D 12 Agility SDK 1.620.2 별도 설치 필요

이 프로젝트는 게임 역공학·호환 레이어에 관심 있는 개발자가 살펴볼 만하지만, 포크 대상인 `larp`의 라이선스 조건과 저작권 문제를 도입 전에 직접 확인해야 합니다. GPL-3.0이라는 명시된 라이선스 외에 퍼블리셔와의 관계는 README에서도 "독립적"이라고만 밝히고 있어 그 이상은 확인되지 않습니다.

## lymvista/DeskDive — 17MB 바이너리, 벤치마크 수치는 어떤 환경 기준인가

DeskDive는 Rust로 작성된 데스크톱 에이전트로 OpenAI Skydive 대안을 표방합니다. GitHub 저장소 정보 기준 언어는 Rust, 생성 후 4일째 현재 stars 2,985개, 라이선스 Apache-2.0입니다. 프로젝트 README에 따르면 Electron이나 Chromium 셸 없이 약 17MB 네이티브 바이너리로 컴파일되고, 1080p 캡처가 6ms 미만(p50 5.74ms), 데스크톱 클릭과 긴급 정지가 10~15ms 수준이라고 밝힙니다(https://github.com/lymvista/DeskDive).

같은 README는 RTX 4090에서 로컬 GPU 모델 `Dexter-1-0.8B`를 사용했을 때 초당 약 40스텝(25ms/step)을 낸다고 명시하는데, 이는 특정 GPU·모델 조합 기준의 수치이고 일반 사용 환경에 그대로 적용되는지는 확인되지 않습니다. DeepSeek, Gemini Live, Ollama 연동과 MCP stdio 서버 지원도 함께 제공됩니다. 코딩 에이전트와 데스크톱 제어를 연결하려는 개발자가 살펴볼 만하지만, 벤치마크 재현 환경과 보안 가드레일(예: 파괴적 동작에 대한 확인 절차)의 실제 동작은 직접 테스트해봐야 합니다.

## LewisOrton/tailremote — Tailscale 기반 원격 데스크톱, 0.5MB 호스트의 실체

tailremote는 macOS·Windows·Omarchy(Arch Linux·Hyprland)용 원격 데스크톱 호스트입니다. GitHub 저장소 정보 기준 언어는 C, 생성 후 17일째 현재 stars 10,963개, 라이선스 AGPL-3.0입니다. 프로젝트 README에 따르면 호스트 바이너리가 0.5MB 미만이고, 하드웨어 HEVC 인코딩과 P2P WebRTC로 최대 120fps 스트리밍을 지원하며 Tailscale이나 LAN을 통해 연결한다고 설명합니다(https://github.com/LewisOrton/tailremote).

macOS용 다운로드는 0.52MB, Windows용은 0.49MB로 명시되어 있고, 자체 벤치마크 리포트와 벤치마크 전용 저장소 링크도 제공합니다. iPad·Android·Steam 앱은 TestFlight 단계로 안내되어 있어 아직 정식 배포는 아닙니다. 벤치마크 수치가 자체 측정이라는 점에서, 독립적인 제3자 검증 결과는 이번 evidence로는 확인되지 않습니다.

## 살펴볼 때 확인할 것

다섯 프로젝트 모두 생성된 지 얼마 되지 않아 변화가 빠릅니다. 도입 전에는 다음을 직접 확인하는 게 좋습니다.

- 라이선스 조건: MIT·Apache-2.0·GPL-3.0·AGPL-3.0이 섞여 있어 상업적 이용 시 조건이 다릅니다.
- 유지보수 활동: 최근 push 시점과 이슈·PR 대응 속도를 저장소에서 직접 확인하세요.
- 보안: 서명되지 않은 설치 파일이나 체크섬 검증 절차가 있는지 README를 다시 읽어보세요.
- 프로덕션 적합성: 벤치마크 수치나 기능 설명은 대부분 자체 README 기준이므로, 실제 환경에서 재현 테스트를 거치는 게 안전합니다.

---

**참고한 원본 소스**

- [walidboulanouar/freefall](https://github.com/walidboulanouar/freefall)
- [saadkamal/opensky](https://github.com/saadkamal/opensky)
- [skuza-oss/vodka](https://github.com/skuza-oss/vodka)
- [lymvista/DeskDive](https://github.com/lymvista/DeskDive)
- [LewisOrton/tailremote](https://github.com/LewisOrton/tailremote)
