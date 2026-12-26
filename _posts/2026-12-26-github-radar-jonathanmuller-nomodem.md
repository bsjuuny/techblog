---
title: "ESP32 LTE폰, 신생 언어 Blood, 3D캐릭터 에디터 점검"
date: 2026-12-26 03:26:03 +0900
categories:
  - github-radar
  - generated
category_label: "GitHub Radar · Auto"
tags:
  - Auto Generated
  - GitHub
  - Open Source
excerpt: "SIM 없는 LTE 구현체, 소유권 검사형 시스템 언어, 브라우저 3D 캐릭터 편집기를 저장소·README 기준으로 점검합니다."
toc: false
last_modified_at: 2026-12-26 13:30:00 +0900
---

> **자동 생성 안내**  
> 이 글은 매주 토요일 정해진 시각에 GitHub Search API에서 가져와 성장 속도와 활동성을 기준으로 선정한 데이터를 근거로 AI(Claude)가 자동으로 작성하고, 자동 검수(팩트·SEO·UX 기준)를 통과한 뒤 사람의 사전 검토 없이 자동 발행됩니다. 오류가 있을 수 있습니다.
{: .notice--warning}

<!-- generator-runtime: {"sha": "5e9806fb7934b259051fe1c0fd62e46ca564c0cd", "branch": "master", "files": {"daily_runtime.py": "21d242511f35f976c917f20f0d4e9cde664f0fc98fb03691b4505f02cce35e26", "generate_daily_post.py": "d200fa0609d965ca60ea0d6d40bd758d941f877cdd92abe606d71a6172ee80e1", "make_og_image.py": "3e8cd647eec138945ebaee6f1fd25bea6d803bd2ce923c3dd63a68bd26e17908", "normalize_post_meta.py": "92346af1d91744be1ae50ba52eeb789b00ad952b978e433fae26dbc02fa9c924", "post_meta.py": "e7652b1eaff78c36af0a09ca939d6dbf3fc687f7932fbc8f7fe611fa5ba45c64", "radar_selection.py": "de08a47e6a31a0f618b281771b05caa1e11585975d3da2b4442df2e88506dc06", "source_evidence.py": "e5008204d3bc279eb2a783c954d06a96abe264fc282e4ad13ce4967aebf32f6c", "test_branding.py": "3ca4161ad87d0e8f33269c30640a8f5b8eb1330f5da1b4f1acc8282a12490ff3", "test_case_studies.py": "e3156a8ae62ac76108e21a494f2f325916142ca5fe28dfa187927d09a9b5f386", "test_daily_runtime.py": "250e050832f6604be6d5c4b8897643170f29f618013ed813260144dde9443c80", "test_generate_daily_post.py": "cde734795e7b3472746ba38dce32bce0056229219b23b2feac9fa6ad42431649", "test_publication_outcome.py": "5245ebe55018129a9d0e9c6f685674309fa7a8e8c027c8f39afcca9d38826d01", "test_source_evidence.py": "06e68452d8c41908473c67503a9722f67ccaac419d6fd5d6be2a6f6f0f66e90b", "verify_site.py": "fb650a2d2fcd749b929faf21c1555007008d7be623aca0a2ea128054526c092a"}} -->
## 이번 주 선정 기준과 전제

이번 주 브리핑은 최근 30일 내 생성, 오픈소스 라이선스 보유, 최근 활동(push 이력), README에 구체적 사용 예시가 있는 저장소 중 3건을 추려 정리합니다. 저장소 정보와 README만 확인했고 직접 설치하거나 실행해보지는 않았습니다.

'생성 후 일평균 stars'는 현재 총 stars를 생성 일수로 나눈 단순 근사치입니다. 실제 일별 증가 추이나 GitHub 공식 트렌딩 점수와는 다르다는 점을 먼저 밝혀둡니다.

나열 순서는 선정 점수가 높은 순입니다. 선정 점수는 생성 후 일평균 stars를 로그로 환산한 값에 최근 push 여부와 최근 소개한 주제와의 겹침을 반영한 것으로, 일평균 stars가 약 100개를 넘으면 상한에 걸려 같은 값이 됩니다. 이번 주 3건은 점수가 모두 같아 누적 stars가 많은 순으로 적었습니다. 그래서 나열 순서가 일평균 stars 순서와 다릅니다.

## jonathanmuller/NoModem: SIM 없이 LTE가 가능한가

GitHub 저장소 정보 기준 생성 후 8일째 현재 stars 11599개, 언어는 C, 라이선스는 AGPL-3.0입니다. 생성 후 일평균 stars는 1449.9로 이번 목록 중 가장 높습니다.

프로젝트 README에 따르면 ESP32-S3의 Wi-Fi 라디오를 소프트웨어 정의 LTE 단말로 바꿔 SoftSIM, 실제 IP, UDP/TCP 소켓을 구현한다고 설명합니다(https://github.com/jonathanmuller/NoModem/blob/9d2c0de44b8a285ef93622aacff0a7deec94aa25/README.md). README의 진행 표를 보면 4G 폰 기능은 14개 항목 중 9개가 완료 상태이고, 5G는 아직 0개, 3G는 시도조차 안 된 상태로 표기되어 있습니다. 또한 모든 테스트가 차폐된 실험실에서 케이블 연결로만 이뤄졌다고 명시하고 있어, 공중파 환경에서 실제 동작 여부와 각국 전파법 저촉 여부는 README만으로 확인되지 않습니다. 하드웨어 보안 연구나 셀룰러 프로토콜을 다루는 개발자가 볼 지점은 README의 진행 표와 구현 코드입니다. 공중파 환경에서 쓰려면 전파 규정 저촉 여부를 먼저 확인해야 합니다.

URL: https://github.com/jonathanmuller/NoModem

## anomalyco/blood: 러스트 대안을 표방하는 시스템 언어인가

GitHub 저장소 정보 기준 생성 후 13일째 현재 stars 11128개, 언어는 C, 라이선스는 MIT입니다. 생성 후 일평균 stars는 856.0입니다.

프로젝트 README에 따르면 네이티브 코드와 WebAssembly로 컴파일되는 시스템 프로그래밍 언어이며, 가비지 컬렉터나 라이프타임 매개변수 없이 컴파일 타임에 소유권을 검사한다고 설명합니다(https://github.com/anomalyco/blood/blob/aed5f4cdc1e420b4660338572b1bdbcf8b9e279e/README.md). README는 자체 경고문에서 "early pre-alpha이며 1.0 이전에는 하위 호환성이 없다"고 명시하고, 소유권 검사기에 알려진 허점이 있으며 암호화와 TLS는 감사받지 않아 프로덕션에 쓰지 말라고 직접 적어두었습니다. WebAssembly 빌드가 Rust 버전 대비 25~27% 작다는 벤치마크도 README에 있지만 이는 프로젝트 자체 측정치로, 외부 검증 결과는 아닙니다. 새 언어의 소유권 모델이나 구조적 동시성 설계를 다루는 개발자가 볼 지점은 소유권 검사 방식과 README가 직접 적은 경고문입니다. 적용을 검토한다면 README가 밝힌 단계(pre-alpha, 프로덕션 사용 금지)를 먼저 확인해야 합니다.

URL: https://github.com/anomalyco/blood

## azakhary/humanoit: 브라우저 3D 캐릭터 편집기가 어디까지 되는가

GitHub 저장소 정보 기준 생성 후 9일째 현재 stars 7767개, 언어는 JavaScript, 라이선스는 MIT입니다. 생성 후 일평균 stars는 863.0입니다.

프로젝트 README에 따르면 바디·얼굴 조각, 가닥 기반 헤어 그루밍, 패턴 기반 의상 디자인과 애니메이션을 하나의 브라우저 편집기에 통합했다고 설명하며, MetaHuman Creator, Ornatrix, Marvelous Designer의 작업 흐름을 한곳에 모았다고 비유합니다(https://github.com/azakhary/humanoit/blob/31ebd492d41543327421d4ff33850549b15a675b/README.md). 실행에는 Node.js 22.12 이상이 필요하고, 로컬 미리보기는 데스크톱 Chrome·Edge에서만 동작하며 첫 실행 시 약 83MB의 캐릭터 데이터를 내려받는다고 README에 적혀 있습니다. 옷감 시뮬레이션 같은 일부 네이티브 기능은 별도 "Companion" 구성요소가 필요하다는 언급도 있어, 브라우저만으로 전체 기능이 완결되는지는 추가로 확인해야 합니다. 3D 캐릭터 파이프라인이나 아티스트 도구를 다루는 팀이 볼 지점은 데모 영상과 코드 구조입니다. 도입 전에 Companion 없이 브라우저만으로 쓸 수 있는 기능 범위를 확인해야 합니다.

URL: https://github.com/azakhary/humanoit

## 살펴볼 때 확인할 것

- 라이선스 조건을 프로젝트별로 다시 확인하세요. AGPL-3.0과 MIT는 배포·연동 의무가 다릅니다.
- 유지보수 활동이 꾸준한지 커밋 빈도와 이슈 대응 속도를 직접 리포지토리에서 확인하세요.
- 보안 관련 코드(특히 암호화, 네트워크 스택)는 README의 경고문을 그대로 신뢰하지 말고 별도 감사 여부를 찾아보세요.
- 프로덕션 적용 전에는 각 프로젝트가 스스로 명시한 단계(pre-alpha, 실험실 테스트 전용 등)를 반드시 확인하세요.

---

**참고한 원본 소스**

- [jonathanmuller/NoModem](https://github.com/jonathanmuller/NoModem)
- [anomalyco/blood](https://github.com/anomalyco/blood)
- [azakhary/humanoit](https://github.com/azakhary/humanoit)
- [jonathanmuller/NoModem — official_readme](https://github.com/jonathanmuller/NoModem/blob/9d2c0de44b8a285ef93622aacff0a7deec94aa25/README.md)
- [anomalyco/blood — official_readme](https://github.com/anomalyco/blood/blob/aed5f4cdc1e420b4660338572b1bdbcf8b9e279e/README.md)
- [azakhary/humanoit — official_readme](https://github.com/azakhary/humanoit/blob/31ebd492d41543327421d4ff33850549b15a675b/README.md)

*2026-12-26 수정: 발행 주기 표기(매주 토요일)와 나열 순서 설명을 바로잡고, 직접 실행해 보지 않은 글에 맞지 않는 판정 표현을 뺐습니다. 소개한 저장소와 수치는 그대로입니다.*
