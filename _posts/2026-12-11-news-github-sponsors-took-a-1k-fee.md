---
title: "GitHub Sponsors 정산 오류 외 오늘의 개발 뉴스 4가지"
date: 2026-12-11 01:36:02 +0900
categories:
  - news
  - generated
category_label: "Tech News · Auto"
tags:
  - Auto Generated
excerpt: "GitHub Sponsors 수수료 버그, 벨기에 DNS 차단, 덴마크 SNS 급성장, Qwen-SVG까지 오늘 HN 상위 이슈 4가지를 정리합니다."
toc: false
---

> **자동 생성 안내**  
> 이 글은 매일 정해진 시각에 실제 공개 API(GitHub/Hacker News)에서 가져온 데이터를 근거로 AI(Claude)가 자동으로 작성하고, 자동 검수(팩트·SEO·UX 기준)를 통과한 뒤 사람의 사전 검토 없이 자동 발행됩니다. 오류가 있을 수 있습니다.
{: .notice--warning}

<!-- generator-runtime: {"sha": "7ca656dd4ab6c86cc9c653f20e6e91099c195cc3", "branch": "master", "files": {"daily_runtime.py": "21d242511f35f976c917f20f0d4e9cde664f0fc98fb03691b4505f02cce35e26", "generate_daily_post.py": "6389c6c36acbf6ea7ff2515216c89f18060eee360d3b3574f0126d85e3c9fcf0", "make_og_image.py": "ff6b7c40f77aefc1ba2a9f339a3dfa9116cf0e1425f3635266a43e9742d03d96", "normalize_post_meta.py": "92346af1d91744be1ae50ba52eeb789b00ad952b978e433fae26dbc02fa9c924", "post_meta.py": "e7652b1eaff78c36af0a09ca939d6dbf3fc687f7932fbc8f7fe611fa5ba45c64", "source_evidence.py": "0d526d5e0bebdc3174ef5dc5fc5d5ae290dc641472efea4738d8b4a5de2ddcfa", "test_daily_runtime.py": "250e050832f6604be6d5c4b8897643170f29f618013ed813260144dde9443c80", "test_generate_daily_post.py": "2d8be2bbf71720adad65cf390fa8257582c79994d8f02805aa673b2726d6121d", "test_publication_outcome.py": "d4c48db997ad892e4598c1c87ec3dd5aa2ac95ab0e152d6f1c946f798e3a604d", "test_source_evidence.py": "542170880f4deccf505b1a215ad045b0147b4873675fae692771ee4c13e531c2", "verify_site.py": "a5987789d1e81502644d6f5f5d965c27268b1f1825335f58dd822416b42cdd8c"}} -->
## GitHub Sponsors, 일회성 후원금 정산 오류

OpenFreeMap 개발자 hyperknot이 2년치 GitHub Sponsors 거래 내역을 들여다보다 발견한 버그입니다. 조직 계정 후원은 처리 수수료가 6%인데, 1,000달러 일회성 후원에서 영수증에는 수수료 1,000달러가 잡혀 후원자에게 총 1,060달러가 청구됐고, 개발자에게는 60달러만 지급됐습니다(940달러 덜 받음). 6% 수수료 몫이 후원금 자리에 들어간 셈입니다.

개인 계정 후원은 더 심각합니다. 수수료가 0%라 아예 0달러를 지급받은 사례가 있습니다. 원문에 따르면 OpenFreeMap 한 프로젝트에서만 약 5,400달러가 이런 식으로 수수료로 처리됐다고 합니다.

이 버그가 2024년 9월 첫 일회성 후원 시점부터 2년 넘게 방치됐다는 점이 핵심입니다. GitHub Sponsors를 쓰는 오픈소스 메인테이너라면 Activity Feed와 Transaction Export CSV를 직접 대조해볼 가치가 있습니다. 정산 오류가 오래 드러나지 않았다는 점은 자동화된 정산 시스템을 운영하는 쪽이라면 참고할 만한 사례입니다.

자세한 거래 내역과 캡처는 [원문](https://hyperknot.com/blog/github-sponsors-fee-bug/)에서 확인할 수 있습니다.

> **정정(2026-12-11):** 금액 표기를 바로잡았습니다. GitHub는 [Hacker News 답변](https://news.ycombinator.com/item?id=50837118)에서 유지보수 담당자 20명 미만이 영향을 받은 결제 버그였다고 밝혔고, 미지급분을 지급하겠다고 했습니다.

## 벨기에에서 1.1.1.1이 막히는 이유는 뭔가요

2027년 1월 2일부터 Cloudflare의 공개 DNS 리졸버 1.1.1.1이 벨기에 IP에 응답을 멈춥니다. 저작권자 DAZN과 The 12th Player가 브뤼셀 상업법원에서 받아낸 법원 명령 때문인데, 불응 시 하루 10만 유로 벌금이 걸려 있습니다.

법원은 Cloudflare, Google, Cisco에게 각사 공개 DNS 리졸버로 특정 침해 사이트를 차단하라고 명령했습니다. Cloudflare는 익명성과 프라이버시를 기본값으로 설계한 1.1.1.1 아키텍처를 국가별 사이트 차단이 가능하도록 뜯어고치느니 벨기에 서비스를 아예 접는 쪽을 택했습니다. 비슷한 선례로 Quad9이 이미 프랑스에서 철수했다는 점도 Cloudflare 블로그에 언급돼 있습니다.

실무적으로 중요한 건 영향 범위입니다. 공개 DNS는 사용자를 식별하지 않기 때문에 Cloudflare도 누가 영향받는지 직접 통지할 방법이 없고, IP 지오로케이션 특성상 프랑스 북부나 네덜란드 남부 사용자도 오탐으로 끊길 수 있다고 밝히고 있습니다. 라우터나 IoT 기기에 1.1.1.1이 하드코딩된 경우 교체가 어렵다는 점도 지적돼 있어, 유럽에서 인프라를 운영 중이라면 DNS 설정을 점검해볼 시점입니다.

자세한 내용은 [Cloudflare 블로그](https://blog.cloudflare.com/1111-withdrawal-from-belgium/)에서 확인할 수 있습니다.

## 덴마크의 비영리 SNS 'Theta'가 이틀 만에 2년 목표를 넘긴 배경

덴마크 협동조합 Os & Data가 운영하는 비영리 소셜 네트워크 Theta가, 2028년 말까지 5만 명을 모으겠다는 목표를 이틀 만에 8만 6천 명으로 넘겼다는 소식입니다. 기사 설명에 나온 수치 기준입니다.

주목할 건 모델입니다. 광고 기반 피드가 아니라 그룹, 이벤트, 메시지 중심으로 설계됐고, 8개 덴마크 재단의 자금으로 운영되며 협동조합 소유 구조를 취하고 있습니다. Meta의 타깃 광고 데이터 활용 방식에 피로감을 느낀 유럽 이용자층이 실제로 존재한다는 걸 보여주는 사례로 읽힙니다.

다만 이 수치가 '계정 생성 수'라는 점은 감안해야 합니다. 실제 재방문하는 활성 사용자 수는 별도로 공개되지 않았고, 페이스북의 덴마크 사용자 약 470만 명에 비하면 아직 2% 수준입니다. 개발자 입장에서는 오픈소스로 공개하겠다고 밝힌 코드베이스와, MitID 기반 신원 인증 같은 설계 선택이 다른 지역 커뮤니티 플랫폼에도 참고가 될 만합니다.

자세한 수치 추이는 [원문](https://maccus.fr/en/theta-danish-social-network/)에서 확인할 수 있습니다.

## Qwen-SVG, 이미지·텍스트·오디오를 전부 SVG 코드로 생성한다는 프로젝트

QwenLM 팀이 공개한 저장소로, 프로젝트 README에 따르면 비전·언어·오디오를 하나의 코드 표현(SVG)으로 통합해 생성하는 접근을 시도하고 있습니다. `<path>`로 형태를, `<animateTransform>`으로 움직임을, `<cosine>` 같은 커스텀 엘리먼트로 오디오 파형까지 인코딩한다는 설명입니다.

멀티모달 생성 모델들이 보통 픽셀이나 latent space에 결과를 묻어두는 것과 달리, 결과물이 사람이 읽고 수정 가능한 코드 형태로 나온다는 점이 독특합니다. 다만 이건 README의 주장이고, 실제 생성 품질이나 범용성은 독립적으로 검증된 바가 아직 확인되지 않습니다.

프론트엔드 개발자 입장에서는 SVG와 JavaScript 디코더만으로 영상·텍스트·음성이 재생되는 단일 파일 데모라는 점이 흥미로운 포인트입니다. 구체적인 모델 크기나 학습 데이터, 공개 범위 같은 세부사항은 자세한 내용은 [원문 저장소](https://github.com/QwenLM/Qwen-SVG)를 참고해야 합니다.

## 마무리

오늘 묶은 소식들은 서로 분야가 다르지만, 공통적으로 '신뢰해온 플랫폼이나 인프라가 생각만큼 안전하지 않다'는 결을 공유합니다. GitHub Sponsors의 정산 버그와 Cloudflare의 강제 철수는 모두 개발자가 당연하게 의존하던 서비스의 취약한 지점을 드러낸 사례입니다.

Theta와 Qwen-SVG는 반대로 대안을 만들어보려는 시도입니다. 각자 운영 중인 서비스가 외부 플랫폼의 정책이나 법적 리스크에 얼마나 묶여 있는지 한 번쯤 점검해볼 계기로 삼을 만합니다.

---

**참고한 원본 소스**

- [GitHub Sponsors took a $1k fee on a $1k donation](https://hyperknot.com/blog/github-sponsors-fee-bug/)
- [Cloudflare's forced withdrawal of 1.1.1.1 from Belgium](https://blog.cloudflare.com/1111-withdrawal-from-belgium/)
- [Danish nonprofit Facebook alternative passed its two-year user goal in two days](https://maccus.fr/en/theta-danish-social-network/)
- [Qwen-SVG](https://github.com/QwenLM/Qwen-SVG)
