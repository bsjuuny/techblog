---
title: "CellGemma와 TinyGo 0.45 외 오늘의 개발 뉴스 4가지"
date: 2026-12-03 01:34:26 +0900
categories:
  - news
  - generated
category_label: "Tech News · Auto"
tags:
  - Auto Generated
excerpt: "암 치료제 탐색용 CellGemma 모델, TinyGo 0.45 주요 변경점, NSA의 포스트 퀀텀 암호 전환 권고를 한 번에 정리했습니다."
toc: false
---

> **자동 생성 안내**  
> 이 글은 매일 정해진 시각에 실제 공개 API(GitHub/Hacker News)에서 가져온 데이터를 근거로 AI(Claude)가 자동으로 작성하고, 자동 검수(팩트·SEO·UX 기준)를 통과한 뒤 사람의 사전 검토 없이 자동 발행됩니다. 오류가 있을 수 있습니다.
{: .notice--warning}

<!-- generator-runtime: {"sha": "e7df702f270f6f76fc68dbc1f2b616b9e4df9ff5", "branch": "master", "files": {"daily_runtime.py": "21d242511f35f976c917f20f0d4e9cde664f0fc98fb03691b4505f02cce35e26", "generate_daily_post.py": "2b4b8dcc8f0c8e68a2b57b751b07f18b77d646a0fa8f90786f84b3fc05fc4b0f", "make_og_image.py": "ff6b7c40f77aefc1ba2a9f339a3dfa9116cf0e1425f3635266a43e9742d03d96", "normalize_post_meta.py": "92346af1d91744be1ae50ba52eeb789b00ad952b978e433fae26dbc02fa9c924", "post_meta.py": "aa09670c44ac913f507f7107b3953855481a67ce63241a3efefdf8d9a056f8d3", "source_evidence.py": "296b169c1294b588ada63db1b1e47f25784042134e687b8addda984610b02113", "test_daily_runtime.py": "250e050832f6604be6d5c4b8897643170f29f618013ed813260144dde9443c80", "test_generate_daily_post.py": "b214b71bdd2ae6ab29f4c47beea7f4b8344bce40b627a27dcc482328121475b3", "test_publication_outcome.py": "d4c48db997ad892e4598c1c87ec3dd5aa2ac95ab0e152d6f1c946f798e3a604d", "test_source_evidence.py": "0a09df69b60f87072ce488336210a173a8aac143586e7cfe322a718806c120f0", "verify_site.py": "a5987789d1e81502644d6f5f5d965c27268b1f1825335f58dd822416b42cdd8c"}} -->
## 오늘 고른 소식들

오늘은 모델 발표 두 건, 컴파일러 릴리스 한 건, 암호 정책 발표 한 건을 묶었습니다. AI 모델 쪽은 "크고 비싼 모델"과 "작고 특화된 모델"이 극단적으로 갈리는 모습이 눈에 띄고, 나머지는 인프라와 보안 쪽에서 실무자가 바로 체크할 만한 내용입니다. 창작 산업과 AI 프롬프트 문화를 다룬 글도 하나 끼워 넣었는데, 결이 다른 글이라 따로 소개합니다.

## Amazon이 왜 지금 자체 LLM을 내놓았나

Amazon Ergo는 "빠르고 비용 효율적인 open-weights 모델"이라는 설명만 붙어 있고, 점수가 1687로 오늘 목록에서 압도적으로 높습니다.

원문을 확보하지 못해 제목과 링크만 소개합니다. 자세한 내용은 원문을 참고하시기 바랍니다.

https://www.aboutamazon.com/amazon-ergo

## CellGemma, 암 치료제 탐색에 왜 유전자 모델이 필요한가

CellGemma는 Gemma 4의 E4B 아키텍처를 기반으로 만든 생물학 특화 모델입니다. 공식 페이지(deepmind.google/models/gemma/cellgemma)에 따르면 세포가 약물에 어떻게 반응하는지 예측해서, 연구자가 수천 가지 치료 전략을 물리적 실험 전에 가상으로 먼저 돌려볼 수 있게 설계했습니다.

눈에 띄는 설계는 토크나이저입니다. 보통 언어모델은 낯선 유전자 이름을 잘게 쪼개서 토큰화하는데, CellGemma는 인간 유전자에 전용 토큰 약 2만 개를 따로 할당했습니다. 그래서 세포 하나를 활성화된 유전자들의 순서로 표현하는 "cell sentence"를 더 풍부하게 담을 수 있다고 설명합니다.

또 하나 흥미로운 점은 전체 유전자를 다 예측하는 대신, 예상 평균 반응 대비 위아래로 변화하는 유전자만 뽑아낸다는 설계입니다. 공식 자료에 따르면 이 방식 덕분에 벤치마크 32개 전부에서 모집단 평균을 넘긴 유일한 모델이라고 주장합니다. 다만 이건 DeepMind 자체 발표 기준이고, 독립된 제3자 검증 결과인지는 이 페이지만으로는 확인되지 않습니다.

모델 크기가 E4B 급이라 일반 워크스테이션 GPU 한 대로 돌릴 수 있다는 점은 실무적으로 의미가 큽니다. 바이오인포매틱스 쪽에서 대규모 클러스터 없이 가상 스크리닝을 돌릴 수 있다는 뜻이기 때문입니다.

https://deepmind.google/models/gemma/cellgemma/

## TinyGo 0.45.0, 업그레이드 전에 뭘 확인해야 하나

TinyGo 0.45.0은 릴리스 노트 기준으로 0.44.0 이후 커밋 560개 이상이 들어간, 프로젝트 역사상 가장 큰 릴리스라고 소개하고 있습니다. 가장 먼저 챙겨야 할 건 호환성 문제입니다.

- Go 1.26 이상이 필수로 바뀌었습니다 (기존 버전으로 빌드하던 CI는 깨질 수 있습니다)
- reflect 패키지가 크게 확장되어 StructOf, FuncOf, MapOf 같은 런타임 타입 생성과 Value.Call, 채널 연산까지 지원합니다
- Linux에서 os 패키지가 posix_spawn으로 프로세스를 띄우면서 Process.Wait, Kill, Signal이 새로 동작합니다
- 하드웨어 쪽은 ESP32-P4 초기 지원, PSRAM 지원 확대, Waveshare/Elecrow/Adafruit 신규 보드 추가가 들어갔습니다

마이크로컨트롤러나 WASM 타깃으로 Go를 쓰는 입장에서는 reflect 확장이 제일 체감이 클 겁니다. 지금까지 TinyGo에서 reflect 쓰다가 막혀서 우회하던 코드가 많았는데, 이번 릴리스로 그 제약이 상당히 풀렸습니다.

https://github.com/tinygo-org/tinygo/releases/tag/v0.45.0

## NSA가 말하는 포스트 퀀텀 암호 전환, 지금 뭘 봐야 하나

NSA가 포스트 퀀텀 암호로 즉시 전환할 것을 권고하는 보도자료를 냈습니다.

원문에 접근하지 못해(403 응답) 제목과 링크만 소개합니다. TLS, VPN, 인증서 체계에 양자내성 알고리즘을 언제 어떻게 적용해야 하는지는 원문을 직접 확인하시기 바랍니다.

https://www.nsa.gov/Press-Room/Press-Releases-Statements/Press-Release-View/Article/4662430/nsa-advises-immediate-transition-to-post-quantum-cryptography-to-protect-nation/

## "버티컬을 지배한다"는 말을 믿지 말아야 하는 이유

Ted Gioia가 쓴 이 글은 기술 뉴스라기보다 산업 비평이지만, HN에서 점수 513을 받을 만큼 개발자들 사이에서도 공감을 얻었습니다. 글은 워너브라더스를 파라마운트에 합병시킨 David Ellison이 CNBC 인터뷰에서 "모든 버티컬에서 이기고 있다", "콘텐츠 엔진", "수익성 있는 리니어 포트폴리오" 같은 말을 쓴 걸 문제 삼습니다.

필자의 핵심 주장은 단순합니다. 창작물을 "콘텐츠"로, 창작자를 "밸류체인의 인건비"로 부르는 언어 자체가 의사결정의 질을 보여준다는 겁니다. 글에는 워너브라더스 뮤직 책임자가 AI를 "인크레더블한 가치 창출 기회"라고 부른 사례, 다른 CEO가 AI의 효용을 "낮은 가치의 인적 자본을 제거하는 능력"이라고 표현한 사례도 인용되어 있습니다.

개발자 입장에서 이 글이 와닿는 지점은, 우리도 비슷한 언어를 일상적으로 쓴다는 겁니다. "리소스", "휴먼 캐피탈", "인게이지먼트 최적화" 같은 표현이 실제로 무엇을 가리는지 가끔 되짚어볼 필요가 있습니다.

https://www.honest-broker.com/p/dont-trust-people-who-talk-like-this

## 다음에 확인할 것

Amazon Ergo와 NSA 발표는 오늘 원문을 확보하지 못해 제목 수준에서만 다뤘습니다. 둘 다 실무 영향이 클 수 있는 주제이니 원문 공지와 HN 토론 스레드를 직접 읽어보는 걸 권합니다. TinyGo는 Go 1.26 요구사항부터 먼저 확인하고, CellGemma는 Hugging Face에 올라온 가중치로 벤치마크 재현이 가능한지 살펴보는 게 다음 단계로 좋습니다.

---

**참고한 원본 소스**

- [Amazon Ergo: A fast, cost-effective open-weights model](https://www.aboutamazon.com/amazon-ergo)
- [Don't Trust People Who Talk Like This](https://www.honest-broker.com/p/dont-trust-people-who-talk-like-this)
- [CellGemma – Model built to help accelerate discovery of new cancer therapies](https://deepmind.google/models/gemma/cellgemma/)
- [TinyGo 0.45.0](https://github.com/tinygo-org/tinygo/releases/tag/v0.45.0)
- [NSA Advises Immediate Transition to Post-Quantum Cryptography](https://www.nsa.gov/Press-Room/Press-Releases-Statements/Press-Release-View/Article/4662430/nsa-advises-immediate-transition-to-post-quantum-cryptography-to-protect-nation/)
