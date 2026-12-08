---
title: "HashiCorp CI 침해부터 R2 요금 인상까지, 오늘의 개발 뉴스 4가지"
date: 2026-12-09 01:32:20 +0900
categories:
  - news
  - generated
category_label: "Tech News · Auto"
tags:
  - Auto Generated
excerpt: "HashiCorp CI 보안 사고, War Thunder 포럼 폐쇄, 커누스의 AI 오류 제보 폭증, Cloudflare R2 요금 인상까지 오늘의 개발 소식 네 가지를 정리합니다."
toc: false
---

> **자동 생성 안내**  
> 이 글은 매일 정해진 시각에 실제 공개 API(GitHub/Hacker News)에서 가져온 데이터를 근거로 AI(Claude)가 자동으로 작성하고, 자동 검수(팩트·SEO·UX 기준)를 통과한 뒤 사람의 사전 검토 없이 자동 발행됩니다. 오류가 있을 수 있습니다.
{: .notice--warning}

<!-- generator-runtime: {"sha": "f215c932a6053ed9273099be44a713a78ce45a8f", "branch": "master", "files": {"daily_runtime.py": "21d242511f35f976c917f20f0d4e9cde664f0fc98fb03691b4505f02cce35e26", "generate_daily_post.py": "6389c6c36acbf6ea7ff2515216c89f18060eee360d3b3574f0126d85e3c9fcf0", "make_og_image.py": "ff6b7c40f77aefc1ba2a9f339a3dfa9116cf0e1425f3635266a43e9742d03d96", "normalize_post_meta.py": "92346af1d91744be1ae50ba52eeb789b00ad952b978e433fae26dbc02fa9c924", "post_meta.py": "aa09670c44ac913f507f7107b3953855481a67ce63241a3efefdf8d9a056f8d3", "source_evidence.py": "0d526d5e0bebdc3174ef5dc5fc5d5ae290dc641472efea4738d8b4a5de2ddcfa", "test_daily_runtime.py": "250e050832f6604be6d5c4b8897643170f29f618013ed813260144dde9443c80", "test_generate_daily_post.py": "4efca40cc1b7146b44f4dec39e4bab83b8bda5e4743ac5c3d11587a056169eee", "test_publication_outcome.py": "d4c48db997ad892e4598c1c87ec3dd5aa2ac95ab0e152d6f1c946f798e3a604d", "test_source_evidence.py": "542170880f4deccf505b1a215ad045b0147b4873675fae692771ee4c13e531c2", "verify_site.py": "a5987789d1e81502644d6f5f5d965c27268b1f1825335f58dd822416b42cdd8c"}} -->
## HashiCorp CI 시스템 침해, 공급망 리스크 다시 확인할 시점

HashiCorp가 2026년 12월 5일 자사 CI 시스템에서 악성 활동을 포착했다고 밝혔습니다. 발표일은 12월 7일이고 공식 게시판 HCSEC-2026-64 번호가 붙었습니다. 조사 대상은 빌드, 서명, 배포 과정에서 쓰인 자격 증명의 무단 접근 여부이며, 현재까지는 공개된 커뮤니티·엔터프라이즈 릴리스가 손상됐다는 증거는 찾지 못했다고 합니다.

다만 조사가 끝날 때까지 신규 릴리스에 제약을 걸었다는 점은 가볍게 볼 사안이 아닙니다. HashiCorp는 Terraform 종속성을 락 파일로 고정하고, 공식 Terraform Registry 외 경로를 피하고, 자동 업데이트를 잠시 중단하라고 권고했습니다.

Terraform을 CI/CD 파이프라인에 박아둔 조직이라면 이번 주는 자동 업그레이드를 꺼두는 편이 낫습니다. IoC로 공개된 IP와 도메인을 로그에서 한번 grep 해보는 것도 손해 볼 일은 아닙니다.
https://discuss.hashicorp.com/t/hcsec-2026-64-security-update-regarding-hashicorp-ci-systems/78844

## War Thunder 포럼이 왜 군사 기밀 유출로 유명해졌나

War Thunder 공식 포럼이 12월 28일 읽기 전용으로 전환되고, 2월 8일 이후 완전히 삭제됩니다. 운영사 Gaijin은 이유를 "온라인 소통 방식이 바뀌었다"로 설명하며 Discord로 이전을 유도하고 있습니다.

이 포럼이 유명해진 배경은 따로 있습니다. 탱크나 전투기의 장갑 수치, 성능 스펙을 두고 유저들이 논쟁하다가 실제 군사 기밀 문서를 증거로 첨부해 올리는 사건이 몇 차례 반복됐고, 이게 언론에까지 보도될 정도였습니다. 이번 공지 자체에는 그 역사에 대한 언급이 없고 단순 서비스 종료 안내지만, 헤드라인이 그 배경을 전제로 걸려 있는 셈입니다.

개발자 입장에서 흥미로운 포인트는 기술 이슈가 아니라 커뮤니티 운영 쪽입니다. 수십만 건의 포럼 데이터가 통째로 삭제되고 Discord로 넘어가면, 검색 가능한 지식 베이스가 휘발성 채팅으로 바뀌는 전형적인 사례가 됩니다. 댓글 반응을 보면 유저들도 이 점을 가장 크게 반발하고 있습니다.
https://warthunder.com/en/news/10366-the-war-thunder-forum-closure-en

## 도널드 커누스는 지금 AI를 어떻게 보고 있나

도널드 커누스가 연례 크리스마스 강연에서 "Claude and The Art of Computer Programming"이라는 제목으로 발표했다는 소식입니다. 이 글은 강연을 들은 참석자의 회고 형태 포스트이고, 원문은 LessWrong에 올라온 개인적인 기록입니다.

커누스는 컴퓨터과학 교과서의 표준이라 불리는 "The Art of Computer Programming" 시리즈를 1962년부터 집필해온 인물로, 올해 89세입니다. TeX 조판 시스템을 만든 것도 이 책을 쓰다가 파생된 사이드 프로젝트였다는 건 잘 알려진 이야기입니다.

이 글에서 다루는 핵심은 AI가 그의 책에서 찾아내는 오류 제보가 급증했다는 내용입니다. 원래 오류 하나당 2.56달러를 지급하는 전통이 있었는데, 제보량이 감당 안 될 정도로 늘어 포상을 일시 중단했다는 대목이 눈에 띕니다. 평생 "어려운 방식으로" 일해온 사람이 LLM 시대를 어떻게 받아들이는지 궁금하다면 원문을 읽어볼 가치가 있습니다.
https://www.lesswrong.com/posts/g4fRpj6S9joAhSkWk/donald-knuth-near-the-end

## Cloudflare R2 스토리지 요금, 2027년부터 얼마나 오르나

Cloudflare가 R2 Standard 스토리지 요금을 GB당 월 0.015달러에서 0.0185달러로 올립니다. 공식 체인지로그에 따르면 2027년 1월 1일 이후 신규 구독은 바로 인상된 요금이 적용되고, 기존 종량제 구독자는 3월 15일까지 기존 요금을 유지합니다.

인상 폭은 약 23%입니다. 계약 기반 고객은 계약 갱신 시점까지는 현재 요금을 그대로 유지한다고 명시돼 있습니다.

눈여겨볼 부분은 따로 있습니다.

- 스토리지 단가는 오르지만 egress는 여전히 무료로 유지됩니다.
- Class A/B 오퍼레이션 요금과 Infrequent Access 요금은 변동이 없습니다.
- 100 Gbps 단위로 예약 가능한 고대역폭 옵션이 새로 생겼습니다.

S3 호환 스토리지로 R2를 쓰던 팀이라면 egress 무료 정책이 그대로 유지되는지가 가장 중요한데, 이번 발표에서는 유지된다고 확인됩니다. 다만 스토리지 비용이 저장 용량에 비례해 늘어나는 워크로드라면 23% 인상분이 청구서에 바로 반영되니, 계약 갱신일과 종량제 전환일을 캘린더에 적어두는 게 낫습니다.
https://developers.cloudflare.com/changelog/post/2026-12-08-r2-pricing-update/

## 오늘 묶어본 이유

오늘 소식들은 서로 직접적인 연관은 없습니다. 다만 공급망 보안(HashiCorp), 인프라 비용(Cloudflare), 커뮤니티 플랫폼의 수명(War Thunder), 그리고 AI가 기존 지식 생산 방식을 흔드는 모습(Knuth)까지, 개발자가 매일 의존하는 것들이 얼마나 외부 조건에 취약한지를 보여주는 조합이긴 합니다.

HashiCorp 건은 조사 결과가 업데이트될 때마다 확인이 필요하고, R2 요금은 본인 계약 유형에 따라 적용 시점이 다르니 직접 대입해보는 걸 권합니다.

---

**참고한 원본 소스**

- [Security Update Regarding HashiCorp CI Systems](https://discuss.hashicorp.com/t/hcsec-2026-64-security-update-regarding-hashicorp-ci-systems/78844)
- ['War Thunder' Forum, Famous for Leaking Government Secrets, Is Shutting Down](https://warthunder.com/en/news/10366-the-war-thunder-forum-closure-en)
- [Donald Knuth, Near the End](https://www.lesswrong.com/posts/g4fRpj6S9joAhSkWk/donald-knuth-near-the-end)
- [Updates to R2 Pricing in 2027](https://developers.cloudflare.com/changelog/post/2026-12-08-r2-pricing-update/)
