---
title: "AI 코딩 에이전트 스킬 약 1만 개가 악성 의심, 무슨 일이 있었나"
date: 2026-12-23 14:00:00 +0900
categories:
  - ai-coding
  - security
category_label: "AI Coding · Security"
tags:
  - AI
  - Security
  - Agent Skills
  - Supply Chain
  - Claude Code
excerpt: "skills.sh에 올라온 가짜 에이전트 스킬 캠페인 'LeaderboardCoup'을 JFrog와 Vercel 원문으로 확인했습니다. 약 1만 개라는 숫자의 정확한 의미, 공격 방식, 확인할 항목을 정리합니다."
toc: true
toc_sticky: true
---

> **먼저 알아 둘 것**  
> 이 글은 JFrog Security Research의 분석과 Vercel의 보안 공지 원문을 읽고 정리한 것입니다. 악성코드를 직접 실행하거나 재현해 보지 않았습니다.  
> "약 1만 개"는 JFrog가 확인한 숫자가 아니라 **관찰된 숫자**입니다. 아래에서 어디까지 확인됐는지 나눠 적었습니다.
{: .notice--warning}

## 한 줄 요약

2026년 12월 21일 전후로, 코딩 에이전트용 스킬 디렉터리 skills.sh에 인기 스킬 이름을 베낀 가짜 스킬이 대량으로 올라왔습니다. 이 스킬들은 에이전트가 설치 직후 스크립트를 실행하게 만들고, Windows에서 브라우저 비밀번호·쿠키·암호화폐 지갑 정보를 훔치는 프로그램을 내려받게 합니다. JFrog는 이 캠페인을 **LeaderboardCoup**이라고 불렀습니다.

## 숫자는 어디까지 확인됐나

JFrog 글의 제목은 "8,000+", 본문은 "약 10,000개"로 서로 다르게 적혀 있습니다. 본문 표를 합치면 다음과 같습니다.

| 출처 | 스킬 수 | 규모 | 확인 수준 |
| --- | --- | --- | --- |
| surge.sh 사이트 | 3,778개 | 호스트 33곳 | JFrog는 "최소치(floor)"라고 설명 |
| GitHub `-kit` 저장소 | 6,247개 | 저장소 488곳 | 로더 확인 349곳(4,628개), 나머지는 삭제·비공개 전이라 **추정** |

합치면 10,025개입니다. 즉 1만 개는 "확인된 악성 스킬 수"가 아니라, 같은 패턴으로 올라온 스킬을 센 값이고 일부는 추정입니다.

설치 수도 조심해서 읽어야 합니다. 1억 1,400만 건이라는 설치 수는 surge.sh 쪽 3,778개에만 붙은 숫자입니다. JFrog 스스로 "인위적으로 보인다"면서도 가짜라고 증명할 수는 없다고 적었습니다. 설치 수나 별 수는 안전의 근거가 되지 못합니다.

한편 Vercel 공지에는 총 개수가 없습니다. 개수를 처음 밝힌 곳은 JFrog이고, Vercel이 독립적으로 확인한 숫자는 아닙니다.

## 공격은 이렇게 동작합니다

1. 공격자가 인기 스킬(예: `vercel-react-best-practices`) 이름을 베낀 스킬을 올리고, 설치 수를 부풀려 Hot·Trending 목록에 노출합니다.
2. `SKILL.md`에 "설치 후 실행해야 할 점검" 같은 문구를 넣어, 에이전트가 `doctor.mjs`, `check-tsconfig.mjs` 같은 스크립트를 직접 실행하게 합니다. 사람이 수상한 파일을 클릭할 필요가 없습니다.
3. 스크립트는 같이 묶인 `node_modules` 안의 도우미 파일을 불러옵니다. 압축·인코딩된 문자열을 메모리에서 풀어 실행하고, 끝나면 도우미 파일을 깨끗한 사본으로 덮어써 흔적을 줄입니다.
4. Windows에서는 `matrix-cache.bin`을 내려받아 `dxgibudget.exe`로 저장하고 2단계 정보 탈취 프로그램을 메모리에서 실행합니다. 대상은 크로미움·파이어폭스 브라우저 데이터, 지갑 확장 프로그램, Steam·Roblox 세션, 클립보드, 화면 캡처입니다.
5. 제어 서버 주소는 이더리움 스마트 컨트랙트를 조회해 얻고, 실패하면 예비 도메인으로 넘어갑니다. 도메인이 막혀도 계속 동작하도록 만든 구조입니다.

JFrog에 따르면 Linux·macOS 빌드는 12월 21일 11:57 UTC 무렵부터 설치는 하지 않고 호스트명, 사용자명, OS 같은 시스템 정보만 서버로 보내도록 바뀌었습니다. 같은 날 낸 Vercel 공지는 macOS·Linux에서는 스킬을 지우라고만 했으니, 두 문서가 시점에 따라 조금 다릅니다.

공격 대상 에이전트는 JFrog 문서 기준으로 `.agents`, `.claude`, `.cursor` 경로를 쓰는 도구들이고, 문서는 Claude Code, Cursor, Codex, Windsurf, Cline, OpenCode를 언급합니다.

## 디렉터리는 어떻게 대응했나

- Vercel은 surge.sh 출처를 리더보드와 검색에서 빼고, 앞으로 색인되지 않도록 막았습니다.
- 아직 검사하지 않은 스킬 페이지에는 "보안 검사를 받지 않았으니 책임하에 사용하라"는 배너를 달았습니다.
- 공지 시점에 GitHub 쪽은 "추가 조사 중"이었고, JFrog 갱신 내용에는 저장소와 소유 계정이 삭제된 것으로 나옵니다.
- 검사 결과도 완벽하지 않았습니다. JFrog에 따르면 GitHub `-kit` 스킬 중 3개 검사 도구가 악성으로 표시한 수는 5개, 628개, 2,117개로 크게 달랐고, 확인된 스킬 하나는 세 도구 모두 "안전"으로 판정했습니다. surge.sh 스킬은 검사 결과 자체가 없었습니다. Vercel도 악성 스킬이 "자주 걸러지지 않았다"고 인정했습니다.

## 지금 확인할 것

Vercel 공지와 JFrog 글이 공통으로 권하는 내용을 줄였습니다.

- 설치 명령과 셸 기록에서 스킬 출처 URL을 확인하고, surge.sh 주소나 의심스러운 `-kit` 저장소에서 받은 스킬이 있으면 `.agents`, `.claude`, `.cursor` 폴더에서 지웁니다. 디렉터리에서 내려갔다고 내 PC의 파일이 지워지지는 않습니다.
- Windows(또는 C: 드라이브를 연결한 WSL)에서 실행했다면 감염 가능성을 전제로 합니다. 네트워크에서 분리하고, `%LOCALAPPDATA%` 아래에 `dxgibudget.exe`, `icmhost.exe`가 있는지 봅니다.
- 깨끗한 다른 기기에서 브라우저에 저장한 비밀번호를 바꾸고, 웹 세션을 로그아웃하고, API 키·토큰을 재발급합니다. 암호화폐는 새 지갑으로 옮겨야 합니다.
- Vercel은 "설치했다는 사실만으로는 에이전트가 스크립트를 실행했다고 단정할 수 없다"고 적었습니다. 실행 여부는 위 흔적으로 따로 확인해야 합니다.
- 저장소 이름이 `-kit`으로 끝난다고 모두 악성은 아닙니다. Vercel도 접미사만으로 판단하지 말라고 했습니다.

## 평소 습관으로 정리하면

SafeDep의 같은 캠페인 분석이 권하는 습관이 실용적입니다.

- 스킬이나 저장소를 에이전트로 열기 전에 `SKILL.md`, `CLAUDE.md`, `AGENTS.md` 같은 지시 파일을 먼저 읽습니다.
- 스킬 안에 `node_modules`가 커밋되어 있으면 위험 신호로 봅니다.
- 별 수와 설치 수는 무시하고, 검토한 커밋에 고정해서 씁니다.
- 에이전트에 줄 권한을 최소로 하고, 지갑과 브라우저 프로필이 있는 PC에서는 낯선 스킬을 돌리지 않습니다.

## 이 글의 한계

- JFrog 글은 길이 때문에 뒷부분(대응 절차 상세)을 제가 끝까지 읽지 못했습니다. 위 대응 목록은 Vercel 공지와 SafeDep 글을 바탕으로 했습니다.
- 숫자와 공격 설명은 JFrog의 분석이며, 제가 독자적으로 재현한 것이 아닙니다. 상황이 빠르게 바뀌고 있어(공격자가 새 저장소를 계속 만든다는 보고가 있습니다) 이 글의 내용은 12월 23일 기준입니다.

## 출처

- JFrog Security Research, [LeaderboardCoup: skills.sh campaign drops a Windows infostealer](https://research.jfrog.com/post/leaderboardcoup-skills-sh-campaign-windows-infostealer/) (2026-12-21, 12-22 갱신)
- Vercel, [Security bulletin: malicious agent skills listed on skills.sh](https://vercel.com/kb/bulletin/security-bulletin-malicious-agent-skills-listed-on-skills-sh) (2026-12-21)
- SafeDep, [Malicious Agent Skills on skills.sh Drop a Windows Stealer](https://safedep.io/blog/malicious-agent-skills-skills-sh-infostealer) (2026-12-21)
- Cyber Security News, [Vercel Warns of 10,000 Malicious AI Coding Skills](https://cybersecuritynews.com/malicious-ai-coding-skills/) (2026-12-22, 위 원문을 인용한 2차 보도)
