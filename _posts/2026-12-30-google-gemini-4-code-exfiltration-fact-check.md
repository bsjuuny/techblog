---
title: "구글 Gemini 4 코드 유출, 공식 확인된 것과 아닌 것"
date: 2026-12-30 07:30:00 +0900
categories:
  - ai-coding
  - security
category_label: "AI Coding · Security"
tags:
  - AI
  - Security
  - Gemini
  - Google
  - Fact Check
excerpt: "구글이 12월 29일 Gemini 4 Hydrogen과 Carbon의 코드 사본이 외부 침입자에게 넘어갔다고 공지와 SEC 보고서로 밝혔습니다. 두 원문에 적힌 것과 적히지 않은 것, 보도마다 다른 부분을 나눠 정리합니다."
toc: true
toc_sticky: true
---

> **먼저 알아 둘 것**  
> 이 글은 구글의 공지와 Alphabet이 미국 증권거래위원회(SEC)에 낸 보고서 원문을 읽고 정리한 것입니다. 두 원문에 없는 내용은 보도를 인용했고, 그때마다 어느 매체의 말인지 적었습니다.  
> 2026년 12월 30일 오전(한국 시각)까지 나온 자료 기준입니다. 조사가 진행 중이라 이후 내용이 바뀔 수 있습니다.
{: .notice--warning}

## 한 줄 결론

"구글이 Gemini 4 코드 유출을 공식 확인했다"는 말은 **사실**입니다. 다만 공식 확인된 범위는 "두 모델의 코드 사본"까지입니다. 모델 가중치가 넘어갔는지, 코드가 얼마나 넘어갔는지, 누가 했는지는 구글이 밝히지 않았습니다.

## 구글이 직접 밝힌 것

근거는 두 건입니다.

- 구글 공식 블로그 공지 [Unauthorized exfiltration from a testing environment](https://blog.google/innovation-and-ai/technology/safety-security/unauthorized-exfiltration-testing-environment/) (2026-12-29). 작성자는 Heather Adkins(VP, Security Engineering)와 Chris Betz(CISO, Google Cloud)로 표시돼 있습니다.
- Alphabet의 [Form 8-K](https://www.sec.gov/Archives/edgar/data/1652044/000165204426000091/goog-20261224.htm). 항목은 Item 1.05 "Material Cybersecurity Incidents" 하나이고, 보고 대상 사건일은 12월 24일, 서명일은 12월 29일입니다.

두 문서의 사건 설명은 같은 내용입니다.

| 항목 | 원문 내용 |
| --- | --- |
| 언제 | 2026년 12월 24일과 25일 |
| 어디서 | Gemini 모델을 올려 둔 독립된 클라우드 테스트 환경 |
| 어떻게 | 직원 인증 정보와 관련된 취약점을 이용 |
| 무엇을 | Gemini 4 Hydrogen과 Gemini 4 Carbon, 두 모델의 "버전들"에서 나온 코드 사본 |
| 조치 | 보안팀이 테스트 환경에 대한 공격자의 접근을 차단 |
| 영향 없다고 한 것 | 모델 변조, 내부자 관여, 고객·사용자·학습 데이터에 대한 무단 접근의 징후가 없음 |
| 다른 모델 | 미출시 차세대 모델을 포함해 다른 모델에 접근한 정황을 보지 못함 |
| 서비스 | 제품과 운영은 정상 |
| 수사 | 수사기관과 함께 조사하고 공격자를 찾는 중 |

넘어간 대상을 적은 원문 표현은 "copies of code from versions of two widely available AI models"입니다. 이 문장에서 두 가지를 읽을 수 있습니다.

- 구글은 두 모델을 이미 널리 쓰이는 모델이라고 설명합니다. 출시 전 모델이 대상이었다는 뜻이 아닙니다.
- "코드 사본"이라고만 적었습니다. 두 문서 어디에도 가중치(weights)나 소스 코드(source code)라는 단어는 없습니다. "훔쳤다(stole)"는 표현도 원문에는 없고, 보도 제목에서 쓴 말입니다.

공지 뒷부분에는 이번 사건과 별개로, 구글과 다른 AI 회사의 모델 코드에 접근하거나 증류·반출하려는 시도를 여러 차례 봐 왔다는 문장과 구글의 대응 수단 목록이 있습니다. 이 문단은 이번 침입이 어떻게 탐지됐는지를 설명한 것이 아닙니다.

### 8-K로 냈다는 것의 의미

Item 1.05는 회사가 **중대하다고 판단한** 사이버 보안 사고를 보고하는 항목입니다. SEC 기업금융국은 2024년 [설명문](https://www.sec.gov/newsroom/speeches-statements/gerding-cybersecurity-incidents-05212024)에서 중대하지 않거나 아직 판단하지 못한 사고는 이 항목이 아닌 다른 항목으로 알리라고 안내했습니다. Alphabet이 이 항목을 골랐다는 점에서 회사가 사건을 가볍게 보지 않았다는 것은 알 수 있습니다.

다만 무엇 때문에 중대하다고 봤는지는 보고서에 없습니다. 본문에는 피해 규모나 비용 추정이 없고, 첨부 문서도 없습니다.

## 확인되지 않은 것

아래는 12월 30일 오전 기준으로 구글이 밝히지 않은 내용입니다.

- **가중치가 넘어갔는지.** 가중치는 학습이 끝난 모델의 매개변수이고, 이것이 있어야 모델을 그대로 돌릴 수 있습니다. 구글은 넘어갔다고도, 넘어가지 않았다고도 하지 않았습니다. 원문에 단어가 없다는 것만 사실입니다. "가중치는 안전하다"와 "가중치도 털렸다" 모두 지금은 근거가 없습니다.
- **"코드"가 무엇인지.** 모델 구조 코드인지, 추론·서빙 코드인지, 평가 도구인지 알 수 없습니다. 분량도 밝히지 않았습니다.
- **어느 "버전"인지.** 테스트 환경에 있던 버전이 실제 서비스 중인 버전과 같은지 다른지 설명이 없습니다.
- **공격자와 동기.** 이름이 나온 개인이나 조직은 없습니다. 특정 국가와 연결한 공식 발표도 찾지 못했습니다.
- **취약점의 정체.** 직원 인증 정보와 관련됐다는 것 외에는 설명이 없습니다. 비밀번호가 새어 나간 것인지, 인증 절차의 결함인지 알 수 없습니다.
- **코드가 공개됐는지.** 넘어간 코드가 인터넷에 올라왔다는 내용은 두 원문과 제가 읽은 보도 어디에도 없습니다.

## "유출"이라는 말이 가리키는 것

한국어로 "유출"이라고 하면 세 가지가 섞여 들립니다. 이번 사건이 어느 쪽인지 나눠 보면 이렇습니다.

1. **외부 침입으로 빼 간 것.** 구글이 설명한 내용이 이것입니다. 공지 제목도 "무단 반출"입니다.
2. **내부자가 흘린 것.** 구글은 내부자 관여의 징후가 없다고 적었습니다.
3. **누구나 볼 수 있게 퍼진 것.** 그런 일이 있었다는 근거는 없습니다.

그리고 올해 내내 돌던 "Gemini 4 유출" 글들과는 다른 사건입니다. 출시 전에 SDK나 웹 화면 코드에서 모델 이름 문자열이 발견됐다는 글들이 여러 번 나왔는데, 그것은 공개된 코드에서 이름을 찾아낸 추측이었고 구글이 확인한 적도 없습니다. 이번 건은 구글이 직접 SEC에 보고한 침입 사고입니다. 검색하면 두 종류가 함께 나오므로 날짜와 출처를 보고 구분해야 합니다.

## 보도마다 다른 부분

원문이 짧아서 보도는 대부분 해석을 덧붙였습니다. 읽으면서 원문과 어긋나거나 원문에 없던 부분입니다.

- **모델 수.** [Security Affairs 기사](https://securityaffairs.com/206852/ai/hackers-breach-google-testing-environment-and-steal-gemini-code.html)는 본문 한 곳에 다섯 개 모델의 코드라고 적었습니다. 같은 기사가 인용한 구글 성명과 두 원문은 모두 두 개입니다.
- **탐지 경위.** 구글의 방어 체계가 복사가 끝난 뒤에 침입자를 잡아냈다고 쓴 글이 있습니다. 원문은 어떤 장치가 침입을 탐지했는지 말하지 않습니다.
- **가중치.** [TNW](https://thenextweb.com/news/google-gemini-4-code-stolen-hydrogen-carbon-breach)를 비롯한 여러 매체가 성명에 가중치 언급이 없다는 점을 짚었습니다. 이것은 원문과 맞습니다. 여기서 더 나아가 가중치가 넘어갔다고 단정하는 글은 근거를 대지 못합니다.
- **"최초" 표현.** 주요 AI 기업에서 코드를 도난당한 사실이 공개된 첫 사례라는 표현이 여러 기사에 있습니다. 구글이 한 말이 아니고, 제가 따로 확인하지도 못했습니다.
- **주가.** [CNBC](https://www.cnbc.com/2026/12/29/google-says-attacker-stole-code-of-gemini-ai-models-in-cyber-breach.html)는 발표 당일 Alphabet 주가가 1.6% 내렸다고 전했습니다. 다른 기사에는 2% 가까이 내렸다가 일부 회복했다고 돼 있습니다.

## 개발자가 볼 부분

- **Gemini API 사용자가 당장 할 일은 공지에 없습니다.** 구글은 고객·사용자 데이터 접근 징후가 없고 제품이 정상이라고 했으며, 키 교체나 비밀번호 변경을 요청하지 않았습니다. 이 판단은 조사 초기의 것이므로, 프로덕션에서 Gemini를 쓴다면 구글의 후속 공지를 확인하는 정도가 지금 할 수 있는 일입니다.
- **침입 경로는 테스트 환경과 직원 인증 정보였습니다.** 구글이 밝힌 것은 이 두 단어뿐이어서 구체적인 교훈을 뽑기는 이릅니다. 그래도 운영 환경과 분리된 테스트 환경에 실제 자산을 올려 두면 그 환경도 운영 환경만큼 지켜야 한다는 점은 이번 공지만으로도 읽힙니다.
- **후속 자료가 나올 수 있습니다.** 8-K는 내용이 달라지면 수정 보고서를 낼 수 있습니다. 가중치나 범위에 대한 답은 구글의 추가 공지나 수정 보고서에서 나올 가능성이 높습니다.

## 확인하지 못한 것

- Reuters 기사 원문은 읽지 못했습니다. 여러 매체가 Reuters를 인용했지만, 이 글에서는 Reuters에만 있는 내용을 사실로 옮기지 않았습니다.
- 두 모델의 출시일과 이후 교체 이력은 매체마다 날짜 표기가 달라 본문에 넣지 않았습니다.
- 넘어간 코드의 내용을 본 사람의 증언이나 분석은 찾지 못했습니다.

## 출처

- Google, [Unauthorized exfiltration from a testing environment](https://blog.google/innovation-and-ai/technology/safety-security/unauthorized-exfiltration-testing-environment/) (2026-12-29)
- Alphabet Inc., [Form 8-K, Item 1.05](https://www.sec.gov/Archives/edgar/data/1652044/000165204426000091/goog-20261224.htm) (서명일 2026-12-29)
- SEC, [Disclosure of Cybersecurity Incidents Determined To Be Material and Other Cybersecurity Incidents](https://www.sec.gov/newsroom/speeches-statements/gerding-cybersecurity-incidents-05212024) (2024-05-21)
- CNBC, [Google says attacker stole code of Gemini AI models in cyber breach](https://www.cnbc.com/2026/12/29/google-says-attacker-stole-code-of-gemini-ai-models-in-cyber-breach.html) (2026-12-29)
- TNW, [Google says an attacker stole code from two Gemini AI models](https://thenextweb.com/news/google-gemini-4-code-stolen-hydrogen-carbon-breach) (2026-12-29)
- Security Affairs, [Hackers Breach Google Testing Environment and Steal Gemini Code](https://securityaffairs.com/206852/ai/hackers-breach-google-testing-environment-and-steal-gemini-code.html) (2026-12-29)
