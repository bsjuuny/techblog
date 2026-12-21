---
title: "HowToLiveBetter 저장소의 빌드 구조 뜯어보기"
date: 2026-12-22 01:34:02 +0900
categories:
  - devlog
  - generated
category_label: "Dev Log · Auto"
tags:
  - Auto Generated
  - HTML
excerpt: "콘텐츠 중심 오픈소스가 정적 사이트와 다중 포맷 빌드를 어떻게 구성했는지, 도입 시 확인할 의존성은 무엇인지 짚습니다."
toc: false
---

> **자동 생성 안내**  
> 이 글은 매일 정해진 시각에 실제 공개 API(GitHub/Hacker News)에서 가져온 데이터를 근거로 AI(Claude)가 자동으로 작성하고, 자동 검수(팩트·SEO·UX 기준)를 통과한 뒤 사람의 사전 검토 없이 자동 발행됩니다. 오류가 있을 수 있습니다.
{: .notice--warning}

<!-- generator-runtime: {"sha": "6c33a68aa36f5447d0ba456800e47a022ec29028", "branch": "master", "files": {"daily_runtime.py": "21d242511f35f976c917f20f0d4e9cde664f0fc98fb03691b4505f02cce35e26", "generate_daily_post.py": "a6acf972718c2df28fb7e871877143e9d1862d46871ab87869c5c5745c786167", "make_og_image.py": "3e8cd647eec138945ebaee6f1fd25bea6d803bd2ce923c3dd63a68bd26e17908", "normalize_post_meta.py": "92346af1d91744be1ae50ba52eeb789b00ad952b978e433fae26dbc02fa9c924", "post_meta.py": "e7652b1eaff78c36af0a09ca939d6dbf3fc687f7932fbc8f7fe611fa5ba45c64", "source_evidence.py": "e5008204d3bc279eb2a783c954d06a96abe264fc282e4ad13ce4967aebf32f6c", "test_branding.py": "4037f44f91aee6fc3ff2f9b00c87313ec96e7cd18b4fcd040345d5b975b3b4f9", "test_case_studies.py": "0d79aa4643a6f5f816599004117f45277e79c7c905724221a37ea5f955905b68", "test_daily_runtime.py": "250e050832f6604be6d5c4b8897643170f29f618013ed813260144dde9443c80", "test_generate_daily_post.py": "fecd53c3cec2de0b2b06c23d73c2af29c05cb81f04a17b30a2ca7057ed9940e8", "test_publication_outcome.py": "d4c48db997ad892e4598c1c87ec3dd5aa2ac95ab0e152d6f1c946f798e3a604d", "test_source_evidence.py": "06e68452d8c41908473c67503a9722f67ccaac419d6fd5d6be2a6f6f0f66e90b", "verify_site.py": "fb650a2d2fcd749b929faf21c1555007008d7be623aca0a2ea128054526c092a"}} -->
## eternity4719/HowToLiveBetter, 콘텐츠 저장소를 기술 구조로 뜯어보기

이 글은 GitHub에서 79,821개의 별을 받은 'HowToLiveBetter' 저장소를 프런트엔드 개발자 시선으로 살펴본 기록입니다. 콘텐츠 자체보다 이 프로젝트가 정적 사이트와 다중 포맷 빌드를 어떻게 구성했는지에 초점을 맞춥니다. 실무에 끌어다 쓸 만한 패턴이 있는지, 걸리는 부분은 무엇인지 짚어봅니다.

## 어떤 프로젝트인가

프로젝트 README(https://github.com/eternity4719/HowToLiveBetter/blob/HEAD/README.md)에 따르면 이 저장소는 장수·응급처치·재테크·법률·육아 등 생활 전반을 다루는 785개 항목의 가이드입니다. 각 항목마다 비용, 효과, 증거 등급, 원출처를 명시하는 방식으로 구성되어 있습니다.

GitHub 저장소 정보 기준으로 언어는 HTML이고 생성일은 2026-09-07입니다. 라이선스는 CC-BY-4.0이고 fork 수는 7,078건입니다.

개발자 입장에서 흥미로운 지점은 콘텐츠의 신뢰도 설계입니다. README에 따르면 A/B/C 세 단계 증거 등급을 매기고, 전체 785개 중 A급이 493개라고 밝혀 놓았습니다. 이런 메타데이터 체계를 커밋 단위로 유지보수하는 방식 자체가 눈여겨볼 지점입니다.

## 정적 사이트와 빌드 파이프라인 구조

README(https://github.com/eternity4719/HowToLiveBetter/blob/HEAD/README.md)를 보면 이 저장소는 백엔드나 데이터베이스 없이 정적 파일만으로 검색 페이지를 돌립니다. README.md와 book/ 디렉터리 자체가 데이터 소스이고, 어떤 정적 서버에 올려도 동작한다고 설명합니다.

로컬 실행은 `python -m http.server 8000` 한 줄로 끝납니다. 다만 index.html을 더블클릭하면 빈 화면이 뜬다는 점을 README가 직접 명시해 둔 점이 눈에 띕니다. 브라우저가 로컬 파일 읽기를 막기 때문이라는 설명인데, 이건 정적 사이트를 다뤄본 사람이면 한 번쯤 겪는 문제입니다.

빌드 스크립트도 공개되어 있습니다:

- EPUB: `npm --prefix tools/epub run build`
- 오프라인 단일 HTML: `node tools/offline/build.mjs`
- PDF: `node tools/pdf/build.mjs` (pandoc 3.1 이상, typst 0.13 이상 필요)
- Anki 카드덱: `node tools/anki/build.mjs` (Node 22.13 이상, 내장 node:sqlite 사용)

하나의 마크다운 소스에서 웹·EPUB·PDF·Anki 네 가지 포맷을 자동 생성하는 구조입니다. 콘텐츠 프로젝트를 다중 포맷으로 배포해야 하는 팀이라면 이 파이프라인 구성 방식을 참고할 만합니다.

## 내 프로젝트에 가져온다면 무엇을 확인해야 하나

이 저장소의 기술 스택을 그대로 가져다 쓸 생각이라면 아래를 먼저 확인하는 게 좋습니다.

- Node 버전 요구치가 22.13 이상으로 비교적 최신입니다. 기존 CI 환경의 Node 버전과 맞는지 먼저 점검해야 합니다.
- PDF 빌드에 pandoc과 typst라는 외부 바이너리 의존성이 있습니다. CI 러너에 이 둘을 설치하는 단계가 추가로 필요합니다.
- 정적 파일 기반이라 호스팅은 Nginx, GitHub Pages, 오브젝트 스토리지 어디든 가능하다고 README가 밝히고 있습니다. 다만 로컬 환경에서는 반드시 HTTP 서버를 거쳐야 하는 제약이 있습니다.
- 검색 페이지가 README.md와 book/ 디렉터리를 직접 데이터 소스로 참조하는 구조라서, 콘텐츠 변경이 곧 데이터 변경으로 이어집니다. 별도 CMS나 DB를 두지 않은 설계라서 콘텐츠 양이 더 늘어났을 때 검색 페이지 로딩 성능이 어떻게 바뀌는지는 README만으로는 확인되지 않습니다.

실제로 이 구조를 검토하려면 다음을 확인하면 됩니다. tools/ 디렉터리의 build.mjs 스크립트들을 직접 열어 어떤 라이브러리로 마크다운을 파싱하는지, 그리고 검색 페이지의 클라이언트 사이드 필터링 로직이 785개 항목 규모에서 체감 지연 없이 동작하는지입니다.

---

**참고한 원본 소스**

- [eternity4719/HowToLiveBetter — official_readme](https://github.com/eternity4719/HowToLiveBetter/blob/HEAD/README.md)
