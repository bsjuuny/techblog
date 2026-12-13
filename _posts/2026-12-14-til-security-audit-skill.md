---
title: "코딩 에이전트로 보안 감사하기, Cloudflare 스킬 분석"
date: 2026-12-14 01:37:50 +0900
categories:
  - devlog
  - generated
category_label: "Dev Log · Auto"
tags:
  - Auto Generated
  - JavaScript
excerpt: "Cloudflare의 security-audit-skill이 제공하는 감사 워크플로와 비용 구조, 도입 전 확인해야 할 전제 조건을 짚습니다."
toc: false
---

> **자동 생성 안내**  
> 이 글은 매일 정해진 시각에 실제 공개 API(GitHub/Hacker News)에서 가져온 데이터를 근거로 AI(Claude)가 자동으로 작성하고, 자동 검수(팩트·SEO·UX 기준)를 통과한 뒤 사람의 사전 검토 없이 자동 발행됩니다. 오류가 있을 수 있습니다.
{: .notice--warning}

<!-- generator-runtime: {"sha": "62d36eeab39e736a812c8ebf6484115be7c609f7", "branch": "master", "files": {"daily_runtime.py": "21d242511f35f976c917f20f0d4e9cde664f0fc98fb03691b4505f02cce35e26", "generate_daily_post.py": "a6acf972718c2df28fb7e871877143e9d1862d46871ab87869c5c5745c786167", "make_og_image.py": "ff6b7c40f77aefc1ba2a9f339a3dfa9116cf0e1425f3635266a43e9742d03d96", "normalize_post_meta.py": "92346af1d91744be1ae50ba52eeb789b00ad952b978e433fae26dbc02fa9c924", "post_meta.py": "e7652b1eaff78c36af0a09ca939d6dbf3fc687f7932fbc8f7fe611fa5ba45c64", "source_evidence.py": "e5008204d3bc279eb2a783c954d06a96abe264fc282e4ad13ce4967aebf32f6c", "test_daily_runtime.py": "250e050832f6604be6d5c4b8897643170f29f618013ed813260144dde9443c80", "test_generate_daily_post.py": "fecd53c3cec2de0b2b06c23d73c2af29c05cb81f04a17b30a2ca7057ed9940e8", "test_publication_outcome.py": "d4c48db997ad892e4598c1c87ec3dd5aa2ac95ab0e152d6f1c946f798e3a604d", "test_source_evidence.py": "06e68452d8c41908473c67503a9722f67ccaac419d6fd5d6be2a6f6f0f66e90b", "verify_site.py": "a5987789d1e81502644d6f5f5d965c27268b1f1825335f58dd822416b42cdd8c"}} -->
## 코딩 에이전트에게 보안 감사를 맡긴다는 것, cloudflare/security-audit-skill은 뭘 하는 도구인가

Cloudflare가 공개한 저장소로, 이름 그대로 코딩 에이전트(OpenCode, Claude Code, Codex, Pi/oh-my-pi)에 "스킬"로 설치해서, 그 에이전트를 보안 감사관으로 바꿔주는 프로젝트입니다. 코드를 직접 실행하지 않고 소스를 읽어서 취약점 후보를 찾고, 그 후보를 별도의 독립 에이전트가 다시 검증하는 구조가 핵심입니다.

프로젝트 README에 따르면(https://github.com/cloudflare/security-audit-skill/blob/HEAD/README.md) 이 스킬은 Cloudflare 내부에서 썼던 취약점 발견 하네스의 출발점이라고 합니다. 즉 사내 도구를 단일 저장소 단위로 떼어내 오픈소스로 공개한 형태로 이해하면 됩니다.

## 어떤 워크플로를 제공하나

README에 나온 구성을 보면 용도별로 네 가지 모드가 있습니다. 실무에서 어디에 끼워 넣을지 고민한다면 이 표가 먼저 판단 기준이 됩니다.

- 가이던스 모드: 보안 질문이나 특정 부분 리뷰, 파일을 따로 안 남기고 답만 줍니다.
- 전체 감사(유닛 리뷰): 코드베이스 전체를 유닛 단위로 쪼개 병렬로 읽고, 교차 유닛 패스까지 포함한 파이프라인입니다. 결과물은 FINAL-REPORT.md, findings.json, SARIF, baseline.json입니다.
- 디프 리뷰: PR/MR 하나를 대상으로, CI에 바로 붙일 수 있는 가벼운 단일 패스입니다. 머지 요청 코멘트와 SARIF/Code Quality 리포트를 남깁니다.
- 6단계 감사: 정찰-헌팅-검증-구조화-재검증-보고의 6단계로, 샌드박스 재현까지 포함한 훨씬 깊은 감사입니다. README는 120~150개 에이전트, 6~9시간이 걸린다고 적어놓았습니다.

README에 실린 비용 수치도 구체적입니다. 유닛 47개짜리 서비스는 약 17달러에 1~1.7시간, 유닛 183개짜리 프레임워크는 약 51달러에 2.5시간이 걸렸다고 되어 있습니다. 이 숫자는 README의 측정값을 그대로 옮긴 것이고, 실제 내 저장소 규모에서 얼마가 나올지는 직접 advise.cjs로 확인해야 하는 부분입니다.

## 내 프로젝트에 붙인다면 뭘 먼저 확인해야 하나

README가 반복해서 강조하는 지점은 "이건 증거가 아니라 리드(lead)"라는 점입니다. 기본 감사는 코드를 실행하지 않고 읽기만 하므로, 찾아낸 결과를 그대로 믿지 말고 확인 절차를 거치라고 명시합니다. README는 자체 측정에서 high 등급 findings는 대체로 실제였지만 medium/low 등급의 절반 정도는 노이즈이거나 과장이었다고 밝힙니다.

도입 전에 짚어야 할 조건도 README에 명확히 나와 있습니다.

- 서브 에이전트를 지원하는 코딩 에이전트(OpenCode, Claude Code, Codex, Pi/oh-my-pi)가 있어야 하고, Node.js 18 이상과 git이 필요합니다.
- 코드는 내가 쓰는 하네스의 모델 제공자에게만 전송된다고 README는 명시하지만, 의존성 검사 단계에서는 패키지명과 버전을 OSV 같은 공개 어드바이저리 DB로 보내기 전에 사용자 동의를 묻습니다.
- 6단계 감사는 타깃 코드가 실제로 빌드/실행되는 OS 수준 샌드박스를 요구합니다. 이 샌드박스가 없으면 결과를 needs_validation 상태로 남겨둔다고 되어 있습니다.
- 한 번 실행으로는 전체 결함의 절반 정도만 찾는다고 README는 말합니다. 중요한 코드는 두 번 돌리거나 second unit pass를 추가하라고 권합니다.

결국 이 도구를 쓴다는 건 "완전 자동 보안 스캐너"가 아니라 "읽기 기반 1차 스크리닝 + 사람의 최종 확인"을 전제로 받아들이는 일입니다. 비용과 시간 추정은 advise.cjs로 사전에 뽑아볼 수 있으니, 실제 도입 전에는 작은 저장소 하나로 diff review부터 먼저 CI에 붙여보고 비용과 findings의 품질을 확인하는 게 순서입니다.

---

**참고한 원본 소스**

- [cloudflare/security-audit-skill — official_readme](https://github.com/cloudflare/security-audit-skill/blob/HEAD/README.md)
