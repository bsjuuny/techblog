---
title: "NULVERIQ 연구 과제: 영지식 증명, 열쇠 나누기, 콜드월렛이 실제로 막은 것과 못 막은 것"
date: 2026-12-11 09:20:00 +0900
last_modified_at: 2026-12-11 09:20:00 +0900
categories:
  - security
  - architecture
  - NULVERIQ
permalink: /security/architecture/nulveriq-research-zk-split-key-cold-wallet/
category_label: "Security · Architecture"
tags:
  - Privacy
  - Zero Knowledge
  - BBS Signature
  - CSP
  - Security
excerpt: "BBS 서명으로 연결 단서를 줄이고, 주소 열쇠를 둘로 나누고, 아무것도 불러오지 못하는 서명 화면을 만들었습니다. 각각 얻은 것과 대신 잃은 것, 리뷰에서 발견한 CSP 빈틈까지."
toc: true
toc_sticky: true
---

> **NULVERIQ 시리즈 (4/5)**  
> 1. [개념 설계](/techblog/security/architecture/nulveriq-privacy-resilient-identity/)  
> 2. [구현: DB 유출 공격 실험](/techblog/security/architecture/nulveriq-demo-passkey-disclosure-delivery/)  
> 3. [계정 복구](/techblog/security/architecture/nulveriq-account-recovery/)  
> 4. **연구 과제** (이 글)  
> 5. [아는 것만으로는 안 된다는 말의 범위](/techblog/security/architecture/nulveriq-knowledge-is-not-authority-limits/)
{: .notice--primary}

> **먼저 알아 둘 것**  
> 가상 데이터로 돌리는 개념 검증용 데모다. 사용한 영지식 라이브러리와 데모 코드는 보안 감사를 받지 않았다. 코드는 [GitHub](https://github.com/bsjuuny/nulveriq)에 있다. 코드와 이 글의 초안은 AI(Claude)가 작성했고, 별도 세션의 Claude와 Codex로 리뷰했다.
{: .notice--warning}

앞의 두 편에서 남은 문제가 셋 있었다.

1. 발급자와 판매자가 기록을 맞대면 누구인지 드러난다.
2. 배송업체의 DB와 열쇠를 훔치면 주소가 모두 열린다.
3. 웹 지갑은 배포하는 쪽이 코드를 바꾸면 열쇠를 악용할 수 있다.

## 1. 영지식 성인 확인

**영지식 증명**은 비밀 자체를 보여 주지 않고 그것을 갖고 있다는 것, 또는 조건을 만족한다는 것을 증명하는 방법이다. 여기서는 [BBS 서명](https://datatracker.ietf.org/doc/draft-irtf-cfrg-bbs-signatures/)(IRTF 초안 단계)을 썼다. 발급자가 여러 항목에 한 번 서명하면, 보유자는 원래 서명을 내보이지 않고 "서명받은 항목 중 이 값"만 증명할 수 있다. 보여 줄 때마다 증명이 새로 섞인다.

범위를 분명히 해 둔다. 이 데모는 생년월일로 나이를 **계산해 증명하지 않는다.** 발급자가 미리 계산해 서명한 "19세 이상" 값을 선택해 공개한다.

공격자 실험실의 "기록 맞대기"는 판매자가 몰래 저장한 증명과 발급자의 발급 기록을 비교한다.

| 방식 | 맞대기 결과 |
| --- | --- |
| SD-JWT | 증명 번호로 누구인지 나온다 |
| BBS 영지식 | 발급 서명과 일치 0건. 단, **만료 시각이 같은 사람**의 목록은 나온다 |

"0건"은 증명 안에서 발급 서명의 조각이 보이지 않는다는 뜻일 뿐, 비연결성을 증명한 시험이 아니다. 그 성질의 근거는 BBS 방식의 설계다.

대신 잃은 것이 있다.

- **기기에 묶이지 않는다.** 지갑에서 꺼내 간 자격증명은 만료까지 남이 쓸 수 있고, 본인이 빌려줄 수도 있다. SD-JWT 방식은 이것을 막았다.
- **만료 시각이 단서다.** 같은 구간에 발급받은 사람이 적으면 추려진다.
- **폐기가 즉시가 아니다.** 폐기 목록 대신 짧은 만료와 재발급 거부를 썼다.
- **처음부터 악의적인 발급자**가 사람마다 다른 서명 열쇠를 쓰면 다시 연결된다.

연결 단서를 줄이자 도용 방지가 약해졌다. 어느 하나가 더 좋은 것이 아니라 무엇을 우선할지의 선택이다.

## 2. 열쇠 나누기

주소마다 새 열쇠를 만들고, 그 열쇠를 두 조각의 XOR로 나눈다. 한 조각은 배송업체만, 다른 조각은 열쇠 보관소만 열 수 있게 HPKE로 감싼다.

```ts
const mine = crypto.getRandomValues(new Uint8Array(32));   // 배송업체 몫
const theirs = crypto.getRandomValues(new Uint8Array(32)); // 보관소 몫
const key = await crypto.subtle.importKey(
  'raw', mine.map((byte, i) => byte ^ theirs[i]), 'AES-GCM', false, ['encrypt']);
```

조각 하나로는 열쇠에 대해 아무것도 알 수 없다. 실험 결과는 둘로 갈렸다.

| 공격자가 가진 것 | 결과 |
| --- | --- |
| 배송업체의 DB와 열쇠 파일 | 주소 0건 |
| 여기에 **보관소 접속 권한**까지 | 한도 안의 주소가 모두 열린다 |

두 번째 줄을 일부러 버튼으로 만들었다. "열쇠를 나눠서 안전합니다"만 보여 주면 거짓에 가깝기 때문이다. 보관소는 올바른 접속 권한을 가진 요청이면 배송 상태나 사람의 승인을 확인하지 않고 조각을 내준다. 하는 일은 속도 제한(시간당 30번)과 기록뿐이다. 한도 아래로 천천히 가져가면 막히지 않고, 알려 주는 장치도 없다.

나누기가 의미를 가지려면 보관소가 **다른 회사에, 다른 접속 권한으로** 있고 독립적인 판단을 해야 한다. 한 PC의 데모에서는 확인할 수 없는 부분이다.

## 3. 콜드월렛 화면

별도 장치 대신, **어떤 주소도 불러올 수 없는 화면**에서 서명하게 만들었다. 요청과 응답은 코드를 복사해 옮긴다. 열쇠는 그 화면에서 만들어지고 밖으로 나가지 않으며, 네트워크를 끊어도 서명된다.

방법은 [CSP(Content Security Policy)](https://www.w3.org/TR/CSP3/)다. 스크립트와 스타일을 HTML 파일 하나에 넣고, 그 내용의 해시만 허용했다.

### 해시만 허용하면 밖으로 나가는 요청이 없을까

그렇지 않았다. 리뷰에서 지적받아 Edge와 Chrome에서 확인한 내용이다. `script-src 'sha256-…'`는 **`integrity` 속성에 같은 해시를 단 외부 스크립트**도 후보로 받아들인다. 내용이 해시와 맞는지는 내려받은 뒤에 비교하므로, **요청은 이미 나간다.** URL의 쿼리에 데이터를 실으면 그대로 빠져나간다.

해결은 정책을 두 개 보내는 것이었다.

```js
'Content-Security-Policy': [
  `default-src 'none'; script-src ${hashes('script')}; style-src ${hashes('style')}; …`,
  "script-src 'unsafe-inline'; style-src 'unsafe-inline'",
]
```

브라우저는 두 정책을 **모두** 만족하는 것만 허용한다. 두 번째 정책에는 URL도 해시도 없어서 주소를 가진 로드는 전부 거부되고, 첫 번째 정책이 있으므로 `'unsafe-inline'`이 아무 인라인 스크립트나 허용하게 되지는 않는다.

### 그래도 콜드월렛이라 부르기 어려운 이유

- **물리적 분리가 아니다.** 같은 PC의 브라우저다. 페이지 이동이나 WebRTC처럼 CSP 밖의 통로가 남는다.
- 페이지를 주는 서버가 처음부터 악의적이면 페이지와 정책을 함께 바꿀 수 있다.
- **중계 피싱에는 오히려 약하다.** 온라인 지갑은 브라우저가 알려 주는 주소로 요청자를 확인하지만, 콜드월렛은 코드에 적힌 주소를 믿는다. 가짜 사이트가 진짜 판매자의 요청 코드를 보여 주면 서명할 수 있다.

"오프라인이면 더 안전하다"는 직관은 원격 접근에 대해서만 맞다.

## 정리

| 과제 | 얻은 것 | 잃거나 남은 것 |
| --- | --- | --- |
| BBS 영지식 | 증명마다 서명·번호·열쇠가 되풀이되지 않음 | 기기 결합, 즉시 폐기 |
| 열쇠 나누기 | 한 곳의 저장 파일만으로는 안 열림 | 접속 권한이 새면 열림 |
| 콜드월렛 화면 | 서명 열쇠를 온라인 화면과 분리 | 물리 분리 아님, 중계 피싱 |

세 가지 모두 공격을 없애지 않고 **공격자가 가져야 하는 것을 바꿨다.** 설명할 때 "무엇을 막는다"보다 "무엇까지 훔쳐야 뚫린다"로 말하는 편이 정확했다.

마지막 편은 이 시리즈의 첫 문장으로 돌아간다. [아는 것만으로는 아무것도 할 수 없다는 말은 어디까지 맞을까](/techblog/security/architecture/nulveriq-knowledge-is-not-authority-limits/).
