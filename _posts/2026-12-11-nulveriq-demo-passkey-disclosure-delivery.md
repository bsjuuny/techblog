---
title: "NULVERIQ 구현편: DB를 통째로 넘겨줘도 로그인되지 않는지 직접 공격해 봤다"
date: 2026-12-11 09:00:00 +0900
last_modified_at: 2026-12-11 09:00:00 +0900
categories:
  - security
  - architecture
  - NULVERIQ
permalink: /security/architecture/nulveriq-demo-passkey-disclosure-delivery/
category_label: "Security · Architecture"
tags:
  - Privacy
  - WebAuthn
  - Passkey
  - SD-JWT
  - HPKE
  - Spring Boot
excerpt: "패스키 로그인, 생년월일 없는 성인 증명, 판매자가 주소를 갖지 않는 배송을 로컬 데모로 만들고, DB를 유출시킨 뒤 무엇이 막히고 무엇이 남는지 확인한 기록입니다."
toc: true
toc_sticky: true
---

> **NULVERIQ 시리즈 (2/5)**  
> 1. [개념 설계](/techblog/security/architecture/nulveriq-privacy-resilient-identity/)  
> 2. **구현: DB 유출 공격 실험** (이 글)  
> 3. [계정 복구](/techblog/security/architecture/nulveriq-account-recovery/)  
> 4. [연구 과제: 영지식·열쇠 나누기·콜드월렛](/techblog/security/architecture/nulveriq-research-zk-split-key-cold-wallet/)  
> 5. [아는 것만으로는 안 된다는 말의 범위](/techblog/security/architecture/nulveriq-knowledge-is-not-authority-limits/)
{: .notice--primary}

> **먼저 알아 둘 것**  
> 한 대의 PC에서 가상 데이터로 돌리는 **개념 검증용 데모**다. 독립 보안 감사를 받지 않았고 실제 서비스가 아니다. 통신사·은행·발급기관은 흉내다. 코드는 [GitHub](https://github.com/bsjuuny/nulveriq)에 있다. 코드와 이 글의 초안은 AI(Claude)가 작성했고, 별도 세션의 Claude와 Codex로 리뷰했다.
{: .notice--warning}

[1편](/techblog/security/architecture/nulveriq-privacy-resilient-identity/)은 "개인정보를 아는 것과 권한을 행사하는 것을 분리한다"는 설계였고, 구현된 것은 없었다. 이번에는 만들어서 공격해 봤다. 질문은 하나다. **서비스의 DB가 통째로 넘어가면 공격자는 무엇을 할 수 있는가?**

## 구성

```text
브라우저                          로컬 프록시                    서비스 (127.0.0.1)
shop-a.localhost      ------->                     ------>  판매자 A (자체 DB)
shop-b.localhost      ------->                     ------>  판매자 B (자체 DB)
wallet.localhost      ------->                     ------>  발급자, 배송업체 공개키
carrier.localhost     ------->                     ------>  배송업체 (복호화 열쇠)
lab.localhost         ------->  (공격자 역할)
```

- 서버: Java 21, Spring Boot. 서비스마다 프로세스, DB(H2), 열쇠가 따로다.
- 화면: React, TypeScript, Vite.
- 도메인을 `*.localhost`로 나눈 이유는 브라우저의 origin 경계를 그대로 쓰기 위해서다. 패스키의 RP ID, 지갑이 요청자를 판단하는 기준이 모두 여기에 걸린다.

## 판매자 DB에 무엇을 남기지 않는가

패스키 계정 쪽 테이블은 이게 전부다.

```sql
-- Passkey accounts: no name, phone, birth date or address.
CREATE TABLE accounts    (user_handle, nickname, created_at);
CREATE TABLE credentials (credential_id, user_handle, public_key_cose, sign_count);
CREATE TABLE orders      (order_ref, user_handle, item, status, created_at);
```

이름, 전화번호, 생년월일, 주소 열이 없다. 비교를 위해 전화번호와 생년월일로 계정을 찾아 주는 "기존 방식" 테이블을 옆에 하나 두었다.

## 실험 1: DB를 유출시키고 공격하기

공격자 실험실 화면에서 두 판매자의 DB 전체를 받아 온 뒤 네 가지를 시도했다.

| 시도 | 결과 |
| --- | --- |
| 유출된 전화번호 + 생년월일로 기존 방식 계정 찾기 | **성공.** 이름과 주소가 나온다 |
| 유출된 credential ID + 공개키로 패스키 로그인 위조 | 거부. 개인키가 DB에 없다 |
| 공격자 사이트에서 판매자 A의 패스키를 요청 | 브라우저가 `SecurityError`로 차단 |
| 두 판매자의 DB를 맞대 같은 사람 찾기 | 패스키 데이터의 공통 값 0개 |

위조는 말로만 하지 않았다. 진짜 서버에서 challenge를 받고, 피해자의 credential ID를 넣고, origin과 RP ID 해시까지 맞춘 응답을 **공격자의 열쇠로** 서명해 보냈다. 틀린 것은 개인키 하나다.

반대 방향도 시험했다. 서명이 맞아도 origin, RP ID, challenge, 사용자 확인 플래그 중 하나가 틀리면 서버가 거부해야 한다. 시험용 소프트웨어 인증기로 값을 하나씩 틀리게 만들어 모두 거부되는 것을 확인했다. 올바른 응답이 통과하는 대조군을 같이 두었다. 대조군이 없으면 "전부 거부"하는 고장 난 서버도 시험을 통과하기 때문이다.

마지막 줄의 "0개"는 좁은 뜻이다. 계정·키·주문 식별자가 겹치지 않는다는 것이고, 상태·상품·서명 횟수·시각 같은 열은 비교에서 뺐다. 같은 별명을 쓰거나 가입 시각, IP, 구매 패턴을 맞추면 연결될 수 있다.

## 실험 2: 생년월일 없이 성인 증명

발급자가 서명한 자격증명에서 `age_over_19` 하나만 꺼내 제출한다. 형식은 [SD-JWT(RFC 9901)](https://www.rfc-editor.org/rfc/rfc9901)에 키 바인딩을 붙인 것이다.

```ts
const presented = `${jwt}~${age}~`;
const binding = await new SignJWT({ nonce, sd_hash: toB64u(await sha256(utf8(presented))) })
  .setProtectedHeader({ alg: 'ES256', typ: 'kb+jwt' })
  .setAudience(audience)   // 이 판매자용
  .setIssuedAt()
  .sign(stored.privateKey); // 지갑 밖으로 못 꺼내는 열쇠
```

판매자는 발급자 서명, 만료, 공개 항목이 정확히 하나인지, 보유자 서명, audience, nonce, 폐기 여부를 확인한다. 그래서 다음은 모두 거부된다.

- 방금 통과한 증명을 다시 보내기 (nonce가 다르다)
- 다른 판매자용으로 만든 증명 (audience가 다르다)
- 미성년 가상 인물, 폐기된 자격증명

지갑은 요청자를 메시지에 적힌 이름이 아니라 **브라우저가 알려 주는 origin**으로 판단한다. 공격자 사이트가 판매자인 척 지갑을 열면 지갑에는 공격자의 주소가 표시되고 승인 버튼이 없다.

한계가 하나 크다. 지갑은 판매자마다 다른 열쇠와 자격증명을 쓰지만, **발급자와 판매자가 기록을 맞대면 누구인지 드러난다.** 폐기를 위해 발급자가 "몇 번 증명이 누구 것인지"를 저장하기 때문이다. 이 문제는 [4편](/techblog/security/architecture/nulveriq-research-zk-split-key-cold-wallet/)에서 다룬다.

## 실험 3: 판매자가 주소를 갖지 않는 배송

주소는 지갑에서 암호화해 배송업체만 열 수 있게 보낸다. [HPKE(RFC 9180)](https://www.rfc-editor.org/rfc/rfc9180)를 썼고, 브라우저의 hpke-js로 암호화해 Java의 Bouncy Castle로 푼다. 배송업체 공개키는 판매자를 거치지 않고 지갑이 직접 받는다. 판매자는 암호문을 전달만 하고 저장하지 않는다.

배송업체의 열람에도 제한을 뒀다.

- 배송 중이거나 반품 중일 때만, 구간마다 최대 3회
- 배송이 끝나거나 취소되면 열람 불가
- 암호문을 다른 주문에 옮겨 붙이면 복호화 실패 (판매자 origin과 주문 번호를 AAD에 묶었다)

"주소가 안 남는다"는 시험으로 확인했다. 표식 문자열을 주소에 넣어 전 과정을 돌린 뒤, 서버를 끄고 **모든 서비스의 DB 파일과 로그에서 평문을 검색**했다. 나오지 않았다. 검색 방법이 고장 나서 "없음"이 나오는 것을 막으려고, 같은 방법으로 저장되어야 할 값은 찾아지는지도 확인했다.

여기서 지켜진 것은 "판매자 쪽에 평문 주소가 없다"까지다. **배송업체는 주소를 본다.** 화면을 본 사람이 옮겨 적는 것은 막을 수 없다.

## 시험 결과와 남은 것

Edge와 Chrome에서 가상 인증기로 전체 흐름을 돌리는 E2E 시험 20개와 Java 단위 시험이 통과한다. 통과가 뜻하는 것은 "정해 둔 공격이 실패했다"이지 "안전하다"가 아니다.

| 막은 것 | 막지 못하는 것 |
| --- | --- |
| DB 유출만으로 하는 로그인 | 로그인한 뒤의 세션 탈취 |
| 다른 사이트의 패스키·지갑 요청 | 침해된 서버, 악성 브라우저 확장 |
| 증명 재전송·중계 | 발급자와 판매자의 결합 추적 |
| 판매자 DB의 주소 유출 | 배송업체 화면에서 본 주소 |

그리고 이 데모는 한 PC에서 돈다. 관리자 한 명이 모든 DB와 열쇠를 볼 수 있으므로 "서로 다른 회사가 나눠 가진다"는 분산 신뢰는 검증되지 않았다.

패스키 자체는 새 기술이 아니다. 이 실험이 보여 주는 것은 **유출되어도 피해가 덜 번지는 구조**가 어떤 모양이고 어디서 끝나는지다. 그리고 로그인을 이렇게 막으면 공격은 다음 장소로 간다. 기기를 모두 잃었을 때의 [계정 복구](/techblog/security/architecture/nulveriq-account-recovery/)다.
