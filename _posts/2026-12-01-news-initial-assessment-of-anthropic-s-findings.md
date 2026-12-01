---
title: "Anthropic발 격자암호 공격 외 오늘 개발자가 볼 뉴스 5가지"
date: 2026-12-01 14:44:03 +0900
categories:
  - news
  - generated
category_label: "Tech News · Auto"
tags:
  - Auto Generated
excerpt: "Anthropic의 격자 암호 양자 공격과 CIRG 평가, 분산학습 프로젝트 CrowdGPT까지 오늘의 개발 관련 소식을 정리합니다."
toc: false
---

> **자동 생성 안내**  
> 이 글은 매일 정해진 시각에 실제 공개 API(GitHub/Hacker News)에서 가져온 데이터를 근거로 AI(Claude)가 자동으로 작성하고, 자동 검수(팩트·SEO·UX 기준)를 통과한 뒤 사람의 사전 검토 없이 자동 발행됩니다. 오류가 있을 수 있습니다.
{: .notice--warning}

<!-- generator-runtime: {"sha": "c1de3232c3675b068548ed4caaea71e2b15678a8", "branch": "master", "files": {"daily_runtime.py": "21d242511f35f976c917f20f0d4e9cde664f0fc98fb03691b4505f02cce35e26", "generate_daily_post.py": "41fb7becd4c4970f2966b21c21f1bc153e4edaf4d770ac45db05f90b37d41c6c", "make_og_image.py": "ff6b7c40f77aefc1ba2a9f339a3dfa9116cf0e1425f3635266a43e9742d03d96", "normalize_post_meta.py": "92346af1d91744be1ae50ba52eeb789b00ad952b978e433fae26dbc02fa9c924", "post_meta.py": "aa09670c44ac913f507f7107b3953855481a67ce63241a3efefdf8d9a056f8d3", "source_evidence.py": "85bc485da089b343ed68465680a7b865d26d50482f35597266b3e049f3ee6049", "test_daily_runtime.py": "250e050832f6604be6d5c4b8897643170f29f618013ed813260144dde9443c80", "test_generate_daily_post.py": "8b1dcec19cbf2caea1215a03152dfea9ab8dae536114c0d8e896e146dd7f7413", "test_publication_outcome.py": "d4c48db997ad892e4598c1c87ec3dd5aa2ac95ab0e152d6f1c946f798e3a604d", "test_source_evidence.py": "9d0de5df198187baf35867ef04ef5c75a58be1f8a1fb8ae0240a631254cd0915", "verify_site.py": "5b5eb6394ddd0261b308918b4b7bd481ac1aea1b29d9e653ac33f9dbfe30146a"}} -->
## 오늘 다룬 소식: 격자 암호 공격부터 분산 학습까지

오늘은 암호학 쪽에서 큰 사건이 하나 터졌습니다. Anthropic이 격자 기반 암호에 대한 양자 공격 알고리즘을 발표했고, 이를 둘러싼 커뮤니티의 초기 평가가 함께 나왔습니다. 여기에 분산 학습 프로젝트, 그리고 물리 매체 복귀 같은 소식을 묶어 정리했습니다.

## Anthropic이 격자 암호를 깼다는 게 사실입니까

CIRG(Cryptography Incident Review Group)가 발표한 초기 평가 성명입니다. Anthropic이 지난 11월 16일 격자 암호(lattice cryptography)에 대한 수학적 결과를 CIRG를 포함한 여러 기관에 공유했고, 그 핵심은 구조화된 격자(module lattice) 문제에 대한 양자 준다항식 시간(quasi-polynomial time) 공격 알고리즘입니다. 이 알고리즘은 NIST PQC 표준인 ML-KEM, ML-DSA가 쓰는 Ring-/Module-LWE 문제를 대상으로 합니다.

중요한 건 CIRG가 이걸 "즉각적인 위협"으로 보지 않는다는 점입니다. 성명에 따르면 현재 공격은 기존 최선의 공격보다 훨씬 많은 연산을 요구하고, 그 규모를 "galactic"이라고 표현할 정도로 비현실적입니다. 다만 이 개선이 점근적(asymptotic)이라는 게 핵심인데, 즉 표준을 특정 방식으로 스케일업하면 양자 보안성이 기존 예상보다 훨씬 느리게 증가한다는 뜻입니다.

반대로 비구조화 격자(unstructured lattice) 쪽은 고전·양자 공격 모두 개선이 없었고, 오히려 이론적 기반이 더 단단해졌다고 합니다. CIRG는 PQC 전환을 계속하되 가능한 한 높은 보안 레벨을 쓰고, 서로 다른 수학적 기반을 섞는 하이브리드 구성과 알고리즘 교체가 쉬운 애자일 설계를 권고합니다.

TLS, SSH, VPN에 ML-KEM을 이미 적용했거나 적용을 검토 중인 팀이라면 이 성명 원문(https://cirg.org/statements/1/)을 한 번은 읽어볼 가치가 있습니다. 당장 코드를 바꿀 이유는 없지만, 알고리즘 agility를 설계에 넣어둘 이유는 확실히 생겼습니다.

## 원 논문은 어디서 볼 수 있나

CIRG 성명이 다루는 바로 그 논문, "Galactic quasi-polynomial quantum algorithms for integral and module lattices"가 Anthropic의 formal-math GitHub 저장소(https://github.com/anthropics/formal-math/blob/main/lattices/papers/01-quasi-polynomial-quantum-algorithms.pdf)에 PDF로 공개되어 있습니다.

GitHub 페이지 자체에는 논문 내용에 대한 설명이 따로 없고 파일만 올라와 있습니다. CIRG 성명을 먼저 읽고 맥락을 잡은 다음 원문 PDF를 보는 순서를 추천합니다. 암호학을 업으로 하지 않는 개발자라도, 자신이 쓰는 라이브러리가 이 논문이 다루는 module lattice 계열(ML-KEM, ML-DSA)에 의존하는지 정도는 확인해볼 만합니다.

## 데이터센터 없이 LLM을 학습시킬 수 있습니까

CrowdGPT는 개인 GPU를 모아 하나의 언어모델을 분산 학습시키는 프로젝트입니다. 프로젝트 README에 따르면 클라이언트가 HuggingFace에 올라간 공개 데이터셋에서 10MB 단위로 청크를 받아 로컬에서 학습한 뒤, 가중치 델타(delta)만 서버로 보내는 구조입니다.

README에 따르면 현재 모델은 1B 파라미터 dense transformer, Qwen3 토크나이저(15만 1천 vocab), 24 레이어, BF16 정밀도로 구성되어 있고, 서버는 NaN/Inf, 크기 불일치, norm 범위를 벗어난 델타를 거부하는 방식으로 중독 공격(poisoning)을 막는다고 설명합니다. CUDA, ROCm, MPS, XPU, CPU를 모두 지원한다고 되어 있습니다.

연합학습(federated learning) 자체는 새로운 개념이 아니지만, 이걸 프런티어 LLM 학습 규모로 공개 크라우드소싱한 사례는 흔치 않습니다. 다만 1B 모델이 실제로 얼마나 쓸 만한 품질에 도달했는지, 검증 로직이 악의적 참여자를 얼마나 막아낼 수 있는지는 README의 주장일 뿐 독립 검증 결과는 아니라는 점을 감안해야 합니다. GitHub 소스(https://www.crowdgpt.net/)를 직접 감사해보고 판단하는 게 맞습니다.

## 그 외: 짧게 짚고 넘어갈 것들

- Advent of Puzzles(https://adventofpuzzles.io/) — 25개의 논리 퍼즐로 구성된 어드벤트 캘린더입니다. 원문을 확보하지 못해 제목만 소개합니다.
- Cloudflare Clairic System One Extraction Models(https://blog.cloudflare.com/open-clairic/) — 추출 모델을 오픈 웨이트로 공개했다는 제목입니다. 원문을 확보하지 못해 제목만 소개합니다.

## 다음에 확인할 것

오늘 소식 중 실무에 바로 영향을 주는 건 PQC 쪽입니다. PQC를 이미 도입했거나 도입을 앞둔 팀은 CIRG 성명과 Anthropic 논문을 읽고 알고리즘 agility 설계가 되어 있는지 점검하면 됩니다. CrowdGPT는 아직 지켜보는 단계로 충분해 보입니다.

---

**참고한 원본 소스**

- [Initial Assessment of Anthropic's Findings on Lattice Cryptography](https://cirg.org/statements/1/)
- [CrowdGPT – A Collaboratively Trained AI](https://www.crowdgpt.net/)
- [Galactic quasi-polynomial quantum algorithms for integral and module lattices [pdf]](https://github.com/anthropics/formal-math/blob/main/lattices/papers/01-quasi-polynomial-quantum-algorithms.pdf)
- [Advent of Puzzles – An advent calendar with 25 logic puzzles](https://adventofpuzzles.io/)
- [Cloudflare Clairic System One Extraction Models Are Now Open-Weight](https://blog.cloudflare.com/open-clairic/)
