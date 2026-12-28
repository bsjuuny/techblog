# David Baek Dev Notes

백승준(David Baek)의 기술 블로그이자 개인 포트폴리오입니다. Senior Software Engineer & Independent AI Product Builder로서 엔터프라이즈 개발 경험과 독립 AI 제품 개발, 기술 선택 및 검증 기록을 정리합니다.

## 페이지

- Home: 개인 브랜드, 실무 전문성, 대표 프로젝트, AI 개발 원칙, 최신 글
- Blog: 실무 기술 기록과 자동 생성 안내를 표시한 글
- GitHub Radar: 최근 새로 떠오르는 오픈소스 프로젝트를 주 1회 큐레이션
- Categories: 주제별 글 탐색
- Projects: 대표 개인 프로젝트와 공개 서비스, 실무 프로젝트 (단계·제약 구분)
- About: 작성자의 전문 영역과 경력 흐름

## 기술 구성

- Jekyll
- Minimal Mistakes remote theme
- GitHub Pages
- Sass

## 자동 발행

`scripts/generate_daily_post.py`는 토요일에 GitHub Radar, 일요일에 실제 프로젝트 개발기,
그 밖의 날에는 개발 노트와 기술 뉴스를 번갈아 생성합니다. GitHub Radar는 최근 30일 내
생성된 저장소를 성장 속도·최근 활동·언어 및 소유자 다양성으로 선정하며, 기존 글과 같은
링크 허용 목록·팩트 검증·품질 점수 기준을 모두 통과한 경우에만 발행합니다.

직접 실행 시 생성 전에 원격 기본 브랜치로 fast-forward하고, 회귀 테스트를 통과한
새 Python 프로세스에서 생성합니다. 로컬 수정·다른 브랜치·동시 실행은 중단합니다.
발행 없는 운영 점검은 `python scripts/generate_daily_post.py --check-runtime`입니다.
최초 배포에는 실제 Windows 실행 폴더에서 한 번의 `git pull --ff-only`가 필요합니다.
실행 SHA와 코드 해시는 글의 `generator-runtime` 주석과 watchdog 상태에 기록됩니다.
사고 근거·운영 적용 확인 절차는 [실행 환경 검증 기록](scripts/RUNTIME_INCIDENT_20261018.md)을 참고하세요.

발행 전 안전 검사(`scripts/content_guard.py`)는 사이트와 같은 kramdown(GFM)으로 렌더링해 확인하므로
생성 PC에 Ruby와 `kramdown`, `kramdown-parser-gfm` gem이 있어야 합니다(`TECHBLOG_RUBY`로 실행 파일
지정 가능, `liquid` gem 포함). 원시 HTML·이미지·수집하지 않은 링크·개인정보 형식이 있으면 발행하지 않고
exit 1로 알립니다. 본문의 `{{`·`{%`는 `{% raw %}`로 감싸 글자 그대로 게시합니다. 개발기 소재는 `ENGINEERING_PUBLIC_REPOS`(쉼표 구분 폴더 이름)에 적은 공개
저장소에서만 읽으며, 값이 없으면 읽지 않습니다.

## 검색·AI 인용 (GEO)

생성형 검색 엔진이 글을 인용할 수 있도록 다음을 유지합니다.

- `_includes/head/custom.html` — 글 페이지는 `BlogPosting` JSON-LD(제목·요약·작성일·
  작성자·대표 이미지), 홈은 `Blog` JSON-LD를 내보냅니다.
- `llms.txt` — 사이트 개요, 자동 생성 글에 대한 고지, 카테고리별 전체 글 목록
  (`/llms.txt`로 발행, Liquid가 글 목록을 자동으로 채웁니다).
- `og_image` (`assets/images/og-default.png`, 생성: `scripts/make_og_image.py`) —
  공유·AI 카드용 기본 이미지.
- `excerpt`는 제목 복사본이 아니라 글의 한 줄 요약입니다. 자동 생성 글은 모델이 본문과
  별도로 내놓은 `SUMMARY`를 쓰고, 없으면 본문 첫 문단에서 뽑습니다
  (`scripts/post_meta.py`). 과거 글 소급 보정은 `scripts/normalize_post_meta.py`.
- 본문에는 H1(`# `)을 쓰지 않습니다. 레이아웃이 글 제목을 H1으로 출력하므로 본문
  소제목은 `##`부터 시작합니다.

## 로컬 실행

Ruby와 Bundler 설치 후:

```bash
bundle install
bundle exec jekyll serve --baseurl /techblog
```

`http://localhost:4000/techblog/`에서 확인할 수 있습니다.

## 검토 문서

사이트에 올라가지 않는 작업 문서는 `docs/notes/`에 둡니다(`_config.yml`의 `exclude`).

- `docs/notes/PORTFOLIO_REVIEW.md`
- `docs/notes/CAREER_DATA_REVIEW.md`
- `docs/notes/SECURITY_CONTENT_REVIEW.md`
- `docs/notes/CONTENT_PLAN.md`
- `docs/notes/AI_REVIEW_LOOP_CONTENT_IDEAS.md`

## 본문 정보 박스

글의 핵심 요약, 체크리스트, 참고자료는 Markdown에서 다음처럼 사용할 수 있습니다.

```html
<div class="summary-box">
  <strong>핵심 요약</strong>
  <p>이 글에서 기억할 가장 중요한 내용을 적습니다.</p>
</div>

<div class="checklist-box">
  <strong>실무 체크리스트</strong>
  <ul><li>배포 전에 확인할 항목</li></ul>
</div>
```

사용 가능한 클래스는 `note-box`, `summary-box`, `checklist-box`, `reference-box`, `warning-box`, `ai-note`입니다. 기존 Minimal Mistakes 알림 문법(`{: .notice--info }` 등)도 같은 디자인 체계로 표시됩니다.

