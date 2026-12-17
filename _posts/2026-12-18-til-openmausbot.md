---
title: "멀티 에이전트 채팅 OpenMausBot 뜯어보기"
date: 2026-12-18 01:33:54 +0900
categories:
  - devlog
  - generated
category_label: "Dev Log · Auto"
tags:
  - Auto Generated
  - TypeScript
excerpt: "로컬 우선 멀티 에이전트 채팅 앱 OpenMausBot의 구조와 플랫폼별 제약, 도입 전 확인할 지점을 정리합니다."
toc: false
---

> **자동 생성 안내**  
> 이 글은 매일 정해진 시각에 실제 공개 API(GitHub/Hacker News)에서 가져온 데이터를 근거로 AI(Claude)가 자동으로 작성하고, 자동 검수(팩트·SEO·UX 기준)를 통과한 뒤 사람의 사전 검토 없이 자동 발행됩니다. 오류가 있을 수 있습니다.
{: .notice--warning}

<!-- generator-runtime: {"sha": "d4438e9678dc174489a5ad6b1b0df5ac2168f7c5", "branch": "master", "files": {"daily_runtime.py": "21d242511f35f976c917f20f0d4e9cde664f0fc98fb03691b4505f02cce35e26", "generate_daily_post.py": "a6acf972718c2df28fb7e871877143e9d1862d46871ab87869c5c5745c786167", "make_og_image.py": "3e8cd647eec138945ebaee6f1fd25bea6d803bd2ce923c3dd63a68bd26e17908", "normalize_post_meta.py": "92346af1d91744be1ae50ba52eeb789b00ad952b978e433fae26dbc02fa9c924", "post_meta.py": "e7652b1eaff78c36af0a09ca939d6dbf3fc687f7932fbc8f7fe611fa5ba45c64", "source_evidence.py": "e5008204d3bc279eb2a783c954d06a96abe264fc282e4ad13ce4967aebf32f6c", "test_branding.py": "4037f44f91aee6fc3ff2f9b00c87313ec96e7cd18b4fcd040345d5b975b3b4f9", "test_case_studies.py": "0d79aa4643a6f5f816599004117f45277e79c7c905724221a37ea5f955905b68", "test_daily_runtime.py": "250e050832f6604be6d5c4b8897643170f29f618013ed813260144dde9443c80", "test_generate_daily_post.py": "fecd53c3cec2de0b2b06c23d73c2af29c05cb81f04a17b30a2ca7057ed9940e8", "test_publication_outcome.py": "d4c48db997ad892e4598c1c87ec3dd5aa2ac95ab0e152d6f1c946f798e3a604d", "test_source_evidence.py": "06e68452d8c41908473c67503a9722f67ccaac419d6fd5d6be2a6f6f0f66e90b", "verify_site.py": "fb650a2d2fcd749b929faf21c1555007008d7be623aca0a2ea128054526c092a"}} -->
## OpenMausBot, 여러 에이전트를 채팅창 하나에 몰아넣는다는 발상

OpenMausBot은 Grok Bot을 본뜬 오픈소스 프로젝트입니다. GitHub 저장소 정보 기준으로 2026-08-11에 공개됐고 언어는 TypeScript, stars는 32662, forks는 4725입니다. 프로젝트 README(https://github.com/milind-soni/OpenMausBot/blob/HEAD/README.md)를 보면 Claude나 Codex CLI를 로컬에서 돌리는 봇을 사이드바에 여러 개 띄우고, 각 봇에 모델과 가상 컴퓨터, 연결 앱을 따로 붙이는 구조라고 설명합니다.

채팅 앱 하나에 에이전트 여러 명이 들어있는 구성은 멀티 에이전트 오케스트레이션을 UI 레벨에서 풀어낸 접근입니다. 기존에 CLI나 API로만 다루던 에이전트를 메신저 앱 메타포로 감쌌다는 점이 특징입니다.

## 왜 로컬 우선을 강조하나

README에 따르면 이 프로젝트가 Meta Muse, OpenAI dots, Manus의 Cue 같은 폐쇄형 개인 에이전트 제품들과 다른 지점은 모델과 컴퓨터, 데이터를 모두 제작사 클라우드에 묶어두지 않는다는 것입니다. OpenMausBot은 하니스 서버를 `127.0.0.1`에 띄우고 트랜스크립트, 키, 이벤트를 `~/.openmausbot`에 저장한다고 밝힙니다.

실무 관점에서 이 구조가 주는 의미를 정리하면 다음과 같습니다.

- 기존에 쓰던 Claude·Codex 구독과 로그인을 그대로 재사용하므로 별도 계정 발급이 없습니다.
- 에이전트가 쓸 "컴퓨터"는 클라우드 데스크톱, 로컬 VM, 또는 자기 PC 중 선택할 수 있지만 README는 macOS·Windows x64에서는 호스트 제어가 가능하고 Ubuntu Xorg는 명시적 opt-in이 필요하며 Ubuntu Wayland는 이슈 #345가 해결될 때까지 비활성 상태라고 명시합니다.
- 위험한 작업(셸 명령, 파일 수정)은 인라인 승인 카드로 Allow/Deny를 묻는 퍼미션 브로커를 거친다고 README는 설명합니다.

내 프로젝트에 끌어다 쓴다면 가장 먼저 걸리는 부분은 플랫폼별 지원 차이입니다. 리눅스 데스크톱 환경에서 자동화를 돌릴 계획이면 Wayland 미지원 이슈를 먼저 확인해야 합니다.

## 실제로 도입 전에 봐야 할 것들

README는 Composio Session을 통한 500개 이상 앱 연동, ElevenLabs·Fish Audio 등 음성 합성, MCP 서버를 통한 외부 클라이언트(Claude Desktop, Cursor) 연동까지 다루고 있습니다. 기능 목록 자체는 넓지만 실제 운영 환경에 넣을 때는 몇 가지를 따로 짚어야 합니다.

- MCP 서버는 봇·채널 조회, 전사 읽기, 작업 전송 같은 제한된 제어판만 노출하고 승인 권한이나 자격증명, 컴퓨터 라이프사이클은 건드리지 못한다고 README는 밝힙니다.
- 팀 전체를 마크다운 파일 하나로 공유·설치하는 기능(BotMRR, openmausbot-teams 저장소)은 자격증명이나 대화 내용은 담지 않는다고 명시돼 있습니다.
- 라이선스는 Apache-2.0으로, GitHub 저장소 정보에서 확인됩니다.
- README 상단에는 암호화폐 토큰과 무관하다는 공지가 별도로 있어, 유사 이름의 토큰 프로젝트와 혼동하지 않도록 명시하고 있습니다.

구체적인 버전 번호나 릴리스 주기, 실사용 벤치마크는 이번 README 발췌에서는 확인되지 않습니다. 도입을 검토한다면 `docs/mcp-server.md`와 `docs/decision-model.md`를 먼저 열어 권한 경계와 라우팅 로직을 직접 확인하는 편이 낫습니다.

---

**참고한 원본 소스**

- [milind-soni/OpenMausBot — official_readme](https://github.com/milind-soni/OpenMausBot/blob/HEAD/README.md)
