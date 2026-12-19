---
title: "Claude Code용 영상 스킬 video-shotcraft 살펴보기"
date: 2026-12-20 01:32:09 +0900
categories:
  - devlog
  - generated
category_label: "Dev Log · Auto"
tags:
  - Auto Generated
  - TypeScript
excerpt: "Claude Code·Codex로 Remotion 기반 프로모 영상을 코드로 조립하는 video-shotcraft의 구조와 도입 시 점검할 라이선스·환경 이슈를 다룹니다"
toc: false
---

> **자동 생성 안내**  
> 이 글은 매일 정해진 시각에 실제 공개 API(GitHub/Hacker News)에서 가져온 데이터를 근거로 AI(Claude)가 자동으로 작성하고, 자동 검수(팩트·SEO·UX 기준)를 통과한 뒤 사람의 사전 검토 없이 자동 발행됩니다. 오류가 있을 수 있습니다.
{: .notice--warning}

<!-- generator-runtime: {"sha": "b5174cea7cab8003f34cf1308a24dd01beda8506", "branch": "master", "files": {"daily_runtime.py": "21d242511f35f976c917f20f0d4e9cde664f0fc98fb03691b4505f02cce35e26", "generate_daily_post.py": "a6acf972718c2df28fb7e871877143e9d1862d46871ab87869c5c5745c786167", "make_og_image.py": "3e8cd647eec138945ebaee6f1fd25bea6d803bd2ce923c3dd63a68bd26e17908", "normalize_post_meta.py": "92346af1d91744be1ae50ba52eeb789b00ad952b978e433fae26dbc02fa9c924", "post_meta.py": "e7652b1eaff78c36af0a09ca939d6dbf3fc687f7932fbc8f7fe611fa5ba45c64", "source_evidence.py": "e5008204d3bc279eb2a783c954d06a96abe264fc282e4ad13ce4967aebf32f6c", "test_branding.py": "4037f44f91aee6fc3ff2f9b00c87313ec96e7cd18b4fcd040345d5b975b3b4f9", "test_case_studies.py": "0d79aa4643a6f5f816599004117f45277e79c7c905724221a37ea5f955905b68", "test_daily_runtime.py": "250e050832f6604be6d5c4b8897643170f29f618013ed813260144dde9443c80", "test_generate_daily_post.py": "fecd53c3cec2de0b2b06c23d73c2af29c05cb81f04a17b30a2ca7057ed9940e8", "test_publication_outcome.py": "d4c48db997ad892e4598c1c87ec3dd5aa2ac95ab0e152d6f1c946f798e3a604d", "test_source_evidence.py": "06e68452d8c41908473c67503a9722f67ccaac419d6fd5d6be2a6f6f0f66e90b", "verify_site.py": "fb650a2d2fcd749b929faf21c1555007008d7be623aca0a2ea128054526c092a"}} -->
## Claude Code나 Codex로 제품 프로모 영상을 자동 생성한다는 게 어떤 의미인가

video-shotcraft는 Claude Code와 Codex용 AI 영상 스킬입니다. GitHub 저장소 정보 기준으로 2026-07-19에 생성됐고, TypeScript로 작성됐으며 stars는 27957, forks는 2531입니다.

프로젝트 README에 따르면 이 도구는 영상 생성기가 아니라 코드로 프레임을 그리는 방식입니다(https://github.com/Vincentwei1021/video-shotcraft/blob/HEAD/README.md). 사용자의 실제 페이지를 캡처하고, 124개 숏 레시피 카드 중에서 연출을 고르고, Remotion으로 애니메이션을 만들어 비트에 맞춰 편집한 뒤 MP4로 내보냅니다.

여기서 중요한 지점은 "AI가 영상을 생성"하는 게 아니라 "AI가 React 컴포넌트로 영상을 조립"한다는 점입니다. 결과물이 전부 코드이기 때문에 브랜드 톤이나 카피를 바꾸고 싶을 때 다시 프롬프트를 쓰는 대신 코드를 직접 고칠 수 있습니다. 실무에서 마케팅 영상의 일관성을 유지해야 하는 팀이라면 이 구조가 더 매력적일 수 있습니다.

## 숏 라이브러리와 Motion Workbench는 실제로 뭘 제공하나

README에 명시된 숫자를 그대로 옮기면 다음과 같습니다(https://github.com/Vincentwei1021/video-shotcraft/blob/HEAD/README.md).

- 숏 레시피 카드 124개, 10개 카테고리, 총 150개 모션 프리뷰
- 카테고리 예시: Opening & Brand, Camera, Transitions, Typography, UI Entrance, Interaction, Data, Light & Emphasis, Rhythm, Outro
- Motion Workbench: 전달된 영상을 CapCut 스타일 브라우저 에디터에서 다시 편집 가능, 2026-09에 추가된 기능
- JianYing(CapCut CN) export: 숏별 클립, 캡션 트랙, SFX/BGM 트랙을 분리해 내보냄, macOS의 JianYing Pro 11.2에서 검증됨

숏 카드 하나하나가 `references/shots/<category>/<card>.md`에 문서화돼 있고 Remotion 구현은 `demos/` 아래에 있다고 README는 설명합니다. 실제로 프로젝트에 끌어다 쓰려면 이 카드 이름을 그대로 프롬프트에 넣는 방식이라, 숏 네이밍 규칙을 먼저 Gallery에서 훑어보는 작업이 선행돼야 합니다.

## 내 프로젝트에 넣는다면 무엇이 걸릴까

설치 자체는 가볍습니다. README에 따르면 `npx skills add Vincentwei1021/video-shotcraft`나 심볼릭 링크 방식으로 Claude Code/Codex에 붙일 수 있습니다(https://github.com/Vincentwei1021/video-shotcraft/blob/HEAD/README.md). 다만 실무 도입 전에 확인할 점이 몇 가지 있습니다.

- 렌더링 환경: Remotion이 첫 렌더링 시 헤드리스 Chrome을 따로 받습니다. macOS에서 테스트됐고 Linux는 concurrency 제한, 헤드리스 모드 변경, CDN 차단 문제를 README가 별도로 안내합니다.
- 라이선스: 코드는 Apache-2.0이지만 Remotion 자체는 별도 라이선스로, 기업 사용 시 유료 라이선스가 필요할 수 있다고 README가 명시합니다.
- 오디오 저작권: SFX는 Freesound에서 프로젝트별로 다운로드하며 CC0/CC BY 필터링과 크레딧 관리가 필요하다고 README는 안내합니다. 공유 SFX 라이브러리는 제거됐다는 점도 확인해야 합니다.
- 템플릿에 포함된 제품 스크린샷은 데모용이라, 실제 배포 전에 자사 제품 화면과 개인정보 포함 여부를 교체·점검해야 한다고 README가 강조합니다.

이 도구를 실제로 써볼 사람이라면 다음으로 Gallery 페이지에서 숏 카드 이름과 실제 모션을 먼저 눈으로 확인하고, 사내 CI가 헤드리스 Linux 환경인지부터 점검하는 게 순서일 것 같습니다. Remotion 라이선스가 회사 규모에 걸리는지도 미리 체크해야 나중에 막히지 않습니다.

---

**참고한 원본 소스**

- [Vincentwei1021/video-shotcraft — official_readme](https://github.com/Vincentwei1021/video-shotcraft/blob/HEAD/README.md)
