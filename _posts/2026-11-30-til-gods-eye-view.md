---
title: "브라우저용 위성 시뮬레이터 God's Eye View 뜯어보기"
date: 2026-11-30 01:32:30 +0900
categories:
  - devlog
  - generated
category_label: "Dev Log · Auto"
tags:
  - Auto Generated
  - JavaScript
excerpt: "God's Eye View가 공개 데이터를 어떻게 지구본 위에 모으는지, 로컬 실행과 라이선스에서 무엇을 확인해야 하는지 정리했습니다."
toc: false
---

> **자동 생성 안내**  
> 이 글은 매일 정해진 시각에 실제 공개 API(GitHub/Hacker News)에서 가져온 데이터를 근거로 AI(Claude)가 자동으로 작성하고, 자동 검수(팩트·SEO·UX 기준)를 통과한 뒤 사람의 사전 검토 없이 자동 발행됩니다. 오류가 있을 수 있습니다.
{: .notice--warning}

<!-- generator-runtime: {"sha": "444766d948a6eb5ec76165621c04b83a94e59452", "branch": "master", "files": {"daily_runtime.py": "21d242511f35f976c917f20f0d4e9cde664f0fc98fb03691b4505f02cce35e26", "generate_daily_post.py": "f36e790b75515db5f5be3649912e0fd8e1e21ac9ebed4b53191e6357a8215401", "make_og_image.py": "ff6b7c40f77aefc1ba2a9f339a3dfa9116cf0e1425f3635266a43e9742d03d96", "normalize_post_meta.py": "92346af1d91744be1ae50ba52eeb789b00ad952b978e433fae26dbc02fa9c924", "post_meta.py": "aa09670c44ac913f507f7107b3953855481a67ce63241a3efefdf8d9a056f8d3", "source_evidence.py": "6614582abad7cf456d1da846a3937cafa20ae574621d5522bba1c00342ba3933", "test_daily_runtime.py": "250e050832f6604be6d5c4b8897643170f29f618013ed813260144dde9443c80", "test_generate_daily_post.py": "8b1dcec19cbf2caea1215a03152dfea9ab8dae536114c0d8e896e146dd7f7413", "test_publication_outcome.py": "d4c48db997ad892e4598c1c87ec3dd5aa2ac95ab0e152d6f1c946f798e3a604d", "test_source_evidence.py": "87a0c341818a708fa61f72d354f59640e76442aa92597fd2b143a384635327eb", "verify_site.py": "5b5eb6394ddd0261b308918b4b7bd481ac1aea1b29d9e653ac33f9dbfe30146a"}} -->
## 브라우저에서 돌아가는 'God's Eye View', 실제로 무엇을 보여주나

God's Eye View는 비행기, 선박, 위성, 공개 카메라 같은 공개 데이터를 하나의 3D 지구본 위에 모아서 보여주는 오픈소스 프로젝트입니다. 이 글에서는 이 프로젝트가 실제로 무엇을 하는지, 로컬에 띄우려면 무엇을 확인해야 하는지를 정리합니다.

프로젝트 README에 따르면 위성, 항공기 트랜스폰더, 선박 비콘, 지진계, 공개 카메라 데이터를 한 화면에 묶어서 전역 시점과 개별 객체 추적을 오갈 수 있게 설계했다고 밝히고 있습니다(https://github.com/bilawalsidhu/gods-eye-view/blob/b8dd05c8e4289bb807be2ca4a47f00c0634207f2/README.md). 다만 README는 트래픽 레이어는 집계된 위치 데이터를 기반으로 한 도로 위 시뮬레이션이고, CCTV 카메라 위치와 로켓 발사 궤적은 추정치라고 명시하고 있습니다. 즉 모든 레이어가 실시간 원본 데이터는 아니라는 점을 프로젝트 스스로 밝히고 있습니다.

## 내 프로젝트에 넣는다면 무엇부터 봐야 하나

README에 따르면 기본 설치는 계정이나 API 키 없이도 동작하고, Esri 위성 이미지와 키 없는 지형 데이터로 시작하며 Esri가 응답하지 않으면 OSM으로 폴백한다고 설명합니다(https://github.com/bilawalsidhu/gods-eye-view/blob/b8dd05c8e4289bb807be2ca4a47f00c0634207f2/README.md). 항공기, 군용 트래픽, 위성, 지진, 공개 카메라, 라디오, 발사 정보는 키 없이 바로 쓸 수 있다고 적혀 있습니다. 포토리얼리스틱 3D를 쓰려면 Cesium ion 토큰이나 Google Maps 키가 필요하다고 합니다.

실무자 입장에서 실제로 넣어보기 전에 확인할 조건을 README 기준으로 정리하면 다음과 같습니다.

- Node.js 24.x(24.14.0 이상) 또는 26.x가 필요하고, 2026-10-21 보안 패치가 포함된 24.22.1 이상 버전을 권장한다고 합니다.
- Docker로 띄우면 로컬 MCP 서버와 ChatGPT OAuth 음성 기능은 쓸 수 없고, 음성은 OpenAI API 키로 대체해야 한다고 명시돼 있습니다.
- Pinokio로 원클릭 설치할 경우 8.2 버전 이상이 필요하며, 이전 버전에서는 설치 자체가 실패한 사례가 보고돼 있습니다.
- 리버스 프록시 뒤에서 운영하려면 `GEV_ALLOWED_HOSTS` 설정과 Host/Origin 헤더 전달이 맞아야 정상 동작한다고 README가 설명합니다.

이런 조건들을 보면 데모로 돌려보는 것과 실제 팀 내부망에 공유 인스턴스로 띄우는 것은 난이도 차이가 꽤 있어 보입니다. 특히 프록시, 키 관리, Docker의 기능 제한 부분은 README에 상세히 적혀 있으니 운영 전에 꼭 원문을 다시 읽어볼 필요가 있습니다.

## 라이선스와 데이터 출처, 어디까지 믿을 수 있나

README 상단 배지에는 MIT 라이선스가 표기돼 있지만, GitHub 저장소 정보의 license 필드는 NOASSERTION으로 나타나 두 값이 일치하지 않습니다. 이 부분은 저장소 메타데이터와 README 표기가 다르게 보이는 지점이라 실제 사용 전에 LICENSE 파일을 직접 열어 확인하는 편이 안전합니다.

또한 README는 일부 번들 데이터(예: 네팔 홍수 시나리오)가 비상업적 용도로만 제공된다고 DATA_SOURCES.md를 통해 별도로 명시하고 있습니다(https://github.com/bilawalsidhu/gods-eye-view/blob/b8dd05c8e4289bb807be2ca4a47f00c0634207f2/README.md). 상업 프로젝트에 데이터를 재사용할 계획이 있다면 이 문서를 레이어별로 따로 확인해야 합니다. 그 외 세부 레이어별 상업적 이용 조건은 여기까지는 확인되지 않습니다.

다음으로는 저장소의 LICENSE 파일 원문과 DATA_SOURCES.md를 직접 열어 레이어별 데이터 출처 조건을 확인하면 됩니다.

---

**참고한 원본 소스**

- [bilawalsidhu/gods-eye-view — official_readme](https://github.com/bilawalsidhu/gods-eye-view/blob/b8dd05c8e4289bb807be2ca4a47f00c0634207f2/README.md)
