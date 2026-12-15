---
title: "로컬 AI 구동 도구 Strata 설치와 하드웨어 요건"
date: 2026-12-16 01:35:12 +0900
categories:
  - devlog
  - generated
category_label: "Dev Log · Auto"
tags:
  - Auto Generated
  - C++
excerpt: "소비자 하드웨어에서 대형 모델을 돌리는 Strata의 설치 방식과 모델별 메모리 요구사항을 README 기준으로 정리합니다."
toc: false
---

> **자동 생성 안내**  
> 이 글은 매일 정해진 시각에 실제 공개 API(GitHub/Hacker News)에서 가져온 데이터를 근거로 AI(Claude)가 자동으로 작성하고, 자동 검수(팩트·SEO·UX 기준)를 통과한 뒤 사람의 사전 검토 없이 자동 발행됩니다. 오류가 있을 수 있습니다.
{: .notice--warning}

<!-- generator-runtime: {"sha": "d9daaa74b8ca166810913b3ea62f255a9a5b480f", "branch": "master", "files": {"daily_runtime.py": "21d242511f35f976c917f20f0d4e9cde664f0fc98fb03691b4505f02cce35e26", "generate_daily_post.py": "a6acf972718c2df28fb7e871877143e9d1862d46871ab87869c5c5745c786167", "make_og_image.py": "3e8cd647eec138945ebaee6f1fd25bea6d803bd2ce923c3dd63a68bd26e17908", "normalize_post_meta.py": "92346af1d91744be1ae50ba52eeb789b00ad952b978e433fae26dbc02fa9c924", "post_meta.py": "e7652b1eaff78c36af0a09ca939d6dbf3fc687f7932fbc8f7fe611fa5ba45c64", "source_evidence.py": "e5008204d3bc279eb2a783c954d06a96abe264fc282e4ad13ce4967aebf32f6c", "test_branding.py": "4037f44f91aee6fc3ff2f9b00c87313ec96e7cd18b4fcd040345d5b975b3b4f9", "test_case_studies.py": "0d79aa4643a6f5f816599004117f45277e79c7c905724221a37ea5f955905b68", "test_daily_runtime.py": "250e050832f6604be6d5c4b8897643170f29f618013ed813260144dde9443c80", "test_generate_daily_post.py": "fecd53c3cec2de0b2b06c23d73c2af29c05cb81f04a17b30a2ca7057ed9940e8", "test_publication_outcome.py": "d4c48db997ad892e4598c1c87ec3dd5aa2ac95ab0e152d6f1c946f798e3a604d", "test_source_evidence.py": "06e68452d8c41908473c67503a9722f67ccaac419d6fd5d6be2a6f6f0f66e90b", "verify_site.py": "fb650a2d2fcd749b929faf21c1555007008d7be623aca0a2ea128054526c092a"}} -->
## 로컬 AI 구동 도구, Strata는 실제로 무엇을 해결하나

Strata는 소비자용 하드웨어에서 대형 AI 모델을 돌리는 데 초점을 맞춘 프로젝트입니다. GitHub 저장소 정보 기준으로 2026-09-24에 생성됐고, stars는 64056개를 기록하고 있습니다. 이 글에서는 README에 적힌 설치 방식과 하드웨어 지원 범위, 그리고 실무에서 도입 전에 확인해야 할 지점을 정리합니다.

프로젝트 README에 따르면 Strata는 Windows, Linux, Mac에 원클릭 설치가 가능하고, Intel, AMD, Nvidia, Apple 하드웨어를 모두 지원한다고 소개합니다(https://github.com/Niko1221/Strata/blob/HEAD/README.md). 언어는 GitHub 저장소 정보 기준 C++로 되어 있어, 추론 엔진 자체를 네이티브로 구현한 구조로 보입니다.

## 어떤 모델을 어떤 사양으로 돌릴 수 있나

README는 모델별로 필요한 그래픽카드 용량과 RAM 크기를 표로 제공합니다(https://github.com/Niko1221/Strata/blob/HEAD/README.md). 대표적으로 다음과 같은 조합이 적혀 있습니다.

- Qwen4-35B-A3B: Strata Compact(11.49GB, 12GiB 그래픽카드), Balanced(22.64GB, 24GiB), Ultra(28.08GB, 32GiB)
- Tencent Hy4-Flash: SQ-64(64GiB RAM, 8·12·16GiB 그래픽카드), SQ-96(96GiB RAM), SQ-128(128GiB RAM)
- Inkling 2 Mini: SQ-20(19.37GB, 24GiB 그래픽카드), SQ-15(14.35GB, 16GiB), SQ-10(10.47GB, 12GiB)

실무자 입장에서 보면 이 표가 바로 도입 장벽을 결정짓습니다. 내가 가진 GPU 메모리와 RAM 용량을 먼저 확인하고, 그에 맞는 패키지를 고르는 순서가 README 구조에 그대로 반영돼 있습니다.

설치는 데스크톱 앱과 터미널 두 경로로 나뉘는데, 터미널 설치는 `curl` 또는 PowerShell 원라이너로 설치 스크립트를 받아 실행하는 방식입니다(https://github.com/Niko1221/Strata/blob/HEAD/README.md). CI 파이프라인에 넣는다면 이 설치 스크립트가 외부 다운로드에 의존하므로, 네트워크 차단 환경에서는 별도 캐싱이나 빌드 소스 경로를 검토해야 합니다.

## 코딩 툴에 붙일 수 있나, 라이선스는 어떤가

README는 Claude Code, Codex CLI, OpenCode, oh-my-pi, pi.dev, Hermes Agent, OpenClaw 같은 도구를 OpenAI·Anthropic 호환 API로 연결할 수 있다고 적고 있습니다(https://github.com/Niko1221/Strata/blob/HEAD/README.md). `strata connect` 명령으로 도구별 설정법을 안내받는 구조입니다.

기존에 OpenAI API 기반으로 짜둔 코드가 있다면, 엔드포인트만 로컬로 바꿔 연결을 시도해볼 수 있다는 뜻입니다. 다만 실제 응답 속도나 호환성 세부사항은 README 설명만으로는 확인되지 않고, 각 도구별 연결 가이드 문서를 직접 열어 확인해야 합니다.

라이선스는 GitHub 저장소 정보 기준 MIT로 표기돼 있어, 사내 프로젝트에 포함하는 데 법적 장벽은 낮은 편입니다. forks 수는 7161건으로, 커뮤니티가 소스를 변형해 쓰는 사례도 적지 않다는 신호로 읽힙니다.

다음으로 확인할 것은 본인이 가진 그래픽카드 모델이 하드웨어 표에 들어 있는지, 그리고 docs/MODELS.md에서 메모리 기준으로 추천하는 모델이 실제 업무 시나리오(코딩 보조, 채팅 등)에 맞는지입니다.

---

**참고한 원본 소스**

- [Niko1221/Strata — official_readme](https://github.com/Niko1221/Strata/blob/HEAD/README.md)
