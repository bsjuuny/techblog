---
title: "iOS 에뮬레이터·로컬AI·3D엔진, 이번 주 레이더"
date: 2026-12-12 01:35:31 +0900
categories:
  - github-radar
  - generated
category_label: "GitHub Radar · Auto"
tags:
  - Auto Generated
  - GitHub
  - Open Source
excerpt: "생성 10일 이내 저장소 5개의 표방 기능과 아직 검증되지 않은 부분을 정리해 도입 전 확인할 지점을 짚습니다."
toc: false
---

> **자동 생성 안내**  
> 이 글은 매일 정해진 시각에 GitHub Search API에서 가져와 성장 속도와 활동성을 기준으로 선정한 데이터를 근거로 AI(Claude)가 자동으로 작성하고, 자동 검수(팩트·SEO·UX 기준)를 통과한 뒤 사람의 사전 검토 없이 자동 발행됩니다. 오류가 있을 수 있습니다.
{: .notice--warning}

<!-- generator-runtime: {"sha": "e8912f9d1e4bb471360591c851dcd03da027422b", "branch": "master", "files": {"daily_runtime.py": "21d242511f35f976c917f20f0d4e9cde664f0fc98fb03691b4505f02cce35e26", "generate_daily_post.py": "a6acf972718c2df28fb7e871877143e9d1862d46871ab87869c5c5745c786167", "make_og_image.py": "ff6b7c40f77aefc1ba2a9f339a3dfa9116cf0e1425f3635266a43e9742d03d96", "normalize_post_meta.py": "92346af1d91744be1ae50ba52eeb789b00ad952b978e433fae26dbc02fa9c924", "post_meta.py": "e7652b1eaff78c36af0a09ca939d6dbf3fc687f7932fbc8f7fe611fa5ba45c64", "source_evidence.py": "e5008204d3bc279eb2a783c954d06a96abe264fc282e4ad13ce4967aebf32f6c", "test_daily_runtime.py": "250e050832f6604be6d5c4b8897643170f29f618013ed813260144dde9443c80", "test_generate_daily_post.py": "fecd53c3cec2de0b2b06c23d73c2af29c05cb81f04a17b30a2ca7057ed9940e8", "test_publication_outcome.py": "d4c48db997ad892e4598c1c87ec3dd5aa2ac95ab0e152d6f1c946f798e3a604d", "test_source_evidence.py": "06e68452d8c41908473c67503a9722f67ccaac419d6fd5d6be2a6f6f0f66e90b", "verify_site.py": "a5987789d1e81502644d6f5f5d965c27268b1f1825335f58dd822416b42cdd8c"}} -->
## 이번 주 GitHub Radar: 생긴 지 얼마 안 된 저장소 5개 점검

이번 주는 생성된 지 10일 이내인 저장소 5개를 살펴봅니다. iOS 에뮬레이션을 표방하는 C++ 프로젝트, 로컬 AI 설치 스크립트, Rust 3D 모델링 엔진, 트레이딩 학습 자료집, 게임 기반 학습 플랫폼이 섞여 있습니다.

참고로 '생성 후 일평균 stars'는 현재 stars 총합을 생성 일수로 나눈 근사치일 뿐입니다. 실제 일별 증가 추이나 GitHub 공식 트렌딩 점수와는 다르다는 점을 먼저 밝힙니다.

## tiann/iDroid: 안드로이드에서 iOS를 네이티브로 돌린다는 주장, 검증은 어디까지

GitHub 저장소 정보 기준으로 C++로 작성됐고 생성 후 3일째 현재 stars 7388개, 라이선스는 GPL-3.0입니다. 프로젝트 README에 따르면 루팅이나 플래싱 없이 일반 앱 안에서 수정되지 않은 iOS를 안드로이드 arm64 CPU 위에서 네이티브로 구동한다고 설명합니다(https://github.com/tiann/iDroid).

CPU 에뮬레이션이나 하이퍼바이저 없이 `ikernel`이라는 작은 프로그램이 XNU 커널 역할을 대신한다는 설명인데, 이 구조가 실제로 어느 범위의 iOS 버전과 기기에서 안정적으로 동작하는지는 README의 KNOWN-ISSUES 문서를 따로 확인해야 합니다. 프로젝트 자체가 'Work in progress'임을 명시하고 있어서, 프로덕션 환경이 아니라 리버스 엔지니어링이나 모바일 가상화에 관심 있는 개발자가 코드 구조를 살펴보기에 적합해 보입니다. Apple 소프트웨어를 포함하지 않고 앱이 기기에서 직접 펌웨어를 받는다고 설명하지만, 법적·보안적 함의는 여기까지는 확인되지 않습니다.

## 51bodila/all-uncensored-ai: 로컬 LLM 자동 설치 도구, 벤치마크는 단일 환경 측정치

GitHub 저장소 정보 기준으로 Python 기반이고 생성 후 2일째 현재 stars 4140개, 라이선스는 MIT입니다. 프로젝트 README에 따르면 디바이스의 GPU·RAM·디스크를 읽어 적합한 모델을 고르고 Ollama에 설치·튜닝까지 자동화한다고 설명합니다(https://github.com/51bodila/all-uncensored-ai).

README가 제시한 성능 수치는 RTX 3060 12GB, Windows 11, Ollama 0.40.21 환경 한 곳에서 측정한 결과이고, 맥·리눅스·모바일 환경은 아직 측정되지 않았다고 README 스스로 밝히고 있습니다. '검열 없는 응답'을 테스트하는 `uai test`라는 20문항 벤치마크를 자체 제공하는데, 이 벤치마크의 기준이 얼마나 객관적인지는 외부 검증이 필요합니다. 로컬 LLM 운영에 관심 있는 개발자라면 설치 스크립트 구조와 Ollama 컨텍스트 길이 처리 방식을 먼저 코드로 확인하는 게 좋습니다.

## wrong-nebula/sculta: 헤드리스 Blender 대체를 내세운 순수 Rust 3D 엔진

GitHub 저장소 정보 기준으로 Rust로 작성됐고 생성 후 10일째 현재 stars 18229개로 이번 목록 중 가장 많습니다. 라이선스는 GPL-3.0이고 프로젝트 README에 따르면 바이너리 크기 약 1.7MB(WASM 약 0.8MB)로 B-rep 모델링, CLI, MCP 서버를 제공한다고 설명합니다(https://github.com/wrong-nebula/sculta).

README는 헤드리스 Blender 5.3 대비 콜드스타트 속도, 토큰 소모량, 패스율, 바이너리 크기, 메모리 사용량을 표로 비교하는데, 이는 README 작성자의 자체 벤치마크이지 독립 검증 결과가 아닙니다. AI 에이전트가 3D 모델링 작업을 수행하도록 하는 파이프라인에 관심 있는 개발자가 볼 만하지만, 실제 복잡한 형상에서의 안정성과 OpenCASCADE 대비 정확도는 별도로 테스트해봐야 합니다. stars 증가 속도가 가파른 편이라 커뮤니티 피드백이 빠르게 쌓일 가능성이 있어 이슈 트래커를 주기적으로 확인하는 게 도움이 될 것 같습니다.

## RitOnchain/awesome-claude-trading: Claude를 활용한 퀀트 트레이딩 학습 자료 모음

GitHub 저장소 정보 기준으로 Python 기반이고 생성 후 4일째 현재 stars 4317개이며 라이선스는 NOASSERTION으로 명시된 상태입니다. 프로젝트 README에 따르면 44개 전략 설명, 13개 실행 가능한 Python 백테스트, 100개 Claude 프롬프트를 묶어 초보자가 퀀트 트레이딩을 단계적으로 배우도록 구성했다고 설명합니다(https://github.com/RitOnchain/awesome-claude-trading).

이 저장소는 실행 가능한 트레이딩 시스템이 아니라 학습 자료 큐레이션에 가깝습니다. 백테스트가 '룩어헤드 없음, 실제 비용 반영'을 표방한다고 README는 설명하지만, 이 주장이 실제 코드에서 얼마나 엄밀히 지켜지는지는 직접 코드를 열어 확인해야 합니다. 라이선스가 NOASSERTION이라 재배포나 상업적 활용 전에는 LICENSE 파일을 직접 읽어보는 절차가 필요합니다. 퀀트 트레이딩 입문자나 Claude Code 워크플로우에 관심 있는 개발자에게는 로드맵으로서 참고할 가치가 있어 보입니다.

## HKUDS/Game-Anything: 학습 주제를 게임으로 바꿔주는 플랫폼

GitHub 저장소 정보 기준으로 JavaScript 기반이고 생성 후 6일째 현재 stars 6157개, 라이선스는 MIT입니다. 프로젝트 README에 따르면 알고리즘, 음악 이론, 법정 증거 규칙 등 다양한 주제를 인터랙티브 게임으로 변환해 학습시키는 것을 목표로 합니다(https://github.com/HKUDS/Game-Anything).

Node.js 20.10 이상, Python 3.10 이상을 요구 사항으로 명시하고 있고, 장르별 템플릿을 게임플레이·비주얼·학습 주제로 분리해 조합하는 방식을 2026-12-11 업데이트로 추가했다고 README는 밝힙니다. 교육용 콘텐츠 제작 도구에 관심 있는 개발자가 템플릿 구조를 살펴볼 만하지만, 실제 학습 효과를 검증한 데이터는 README에 제시되어 있지 않아 여기까지는 확인되지 않습니다. HKUDS라는 조직 계정에서 나온 프로젝트라는 점도 참고할 만합니다.

## 살펴볼 때 확인할 것

- 라이선스: GPL-3.0, MIT, NOASSERTION이 섞여 있으니 재배포·상업적 사용 전 LICENSE 파일을 직접 확인해야 합니다.
- 유지보수 활동: 생성된 지 며칠 안 된 저장소들이라 이슈 대응 속도와 커밋 빈도를 좀 더 지켜볼 필요가 있습니다.
- 보안: 특히 iDroid처럼 펌웨어를 직접 받아오거나 uncensored-ai처럼 모델을 자동 설치하는 도구는 실행 전 스크립트 내용을 직접 검토하는 게 좋습니다.
- 프로덕션 적합성: 다섯 저장소 모두 생성된 지 얼마 안 돼서, 실제 서비스에 투입하기 전에는 별도의 안정성 테스트가 필요합니다.

---

**참고한 원본 소스**

- [tiann/iDroid](https://github.com/tiann/iDroid)
- [51bodila/all-uncensored-ai](https://github.com/51bodila/all-uncensored-ai)
- [wrong-nebula/sculta](https://github.com/wrong-nebula/sculta)
- [RitOnchain/awesome-claude-trading](https://github.com/RitOnchain/awesome-claude-trading)
- [HKUDS/Game-Anything](https://github.com/HKUDS/Game-Anything)
