from __future__ import annotations

import contextlib
import datetime as dt
import io
import json
import os
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock


os.environ.setdefault("ANTHROPIC_API_KEY", "test-key-for-import-only")

from scripts import generate_daily_post as daily  # noqa: E402


_usage_dir = tempfile.TemporaryDirectory()


def setUpModule() -> None:
    # Token tallies must never land in the real repo's .git (tonight's run would add to them).
    daily._USAGE_DIR = Path(_usage_dir.name)
    # Fake usage accumulates across tests and the env may set a budget; tests that exercise the
    # budget patch it themselves.
    daily.DAILY_TOKEN_BUDGET = 10**12
    # A manual run passes DAILY_POST_TYPE through the launcher to this test process too
    # (2026-12-07: forced github_radar made two run() tests fail and blocked the run).
    os.environ.pop("DAILY_POST_TYPE", None)
    # Most tests below exercise the til/news/engineering paths, so they run with the Radar-only
    # switch off; the tests for the switch itself turn it back on.
    global _radar_only_before
    _radar_only_before = daily.RADAR_ONLY
    daily.RADAR_ONLY = False


def tearDownModule() -> None:
    daily.RADAR_ONLY = _radar_only_before
    _usage_dir.cleanup()
from scripts.post_meta import normalize_headings  # noqa: E402


class ContentScheduleTests(unittest.TestCase):
    def test_weekend_slots(self) -> None:
        self.assertEqual(daily.pick_content_type(dt.date(2026, 9, 19)), "github_radar")
        self.assertEqual(daily.pick_content_type(dt.date(2026, 9, 20)), "engineering")
        self.assertIn(daily.pick_content_type(dt.date(2026, 9, 21)), {"til", "news"})


class TilCandidateTests(unittest.TestCase):
    def repo(self, full_name, **extra):
        return {"title": full_name, "url": f"https://github.com/{full_name}", **extra}

    def test_til_uses_older_active_repos_and_skips_featured(self) -> None:
        queries = []

        def fake_trending(n=8, *, days=14, reference_date=None, query=None):
            queries.append(query)
            return [
                self.repo("newowner/GestaltX"),
                self.repo("one/archived", archived=True),
                self.repo("two/fresh-topic"),
            ]

        with mock.patch.multiple(
            daily,
            fetch_github_trending=fake_trending,
            get_recent_featured_repo_urls=lambda: {"https://github.com/huamidev/gestaltx"},
        ):
            picked = daily.fetch_til_candidates(dt.date(2026, 11, 23))

        self.assertEqual([p["title"] for p in picked], ["two/fresh-topic"])
        self.assertEqual(queries, ["created:2026-05-27..2026-10-24 pushed:>2026-11-16"])

    def test_til_falls_back_to_recent_repos_when_all_filtered(self) -> None:
        queries = []

        def fake_trending(n=8, *, days=14, reference_date=None, query=None):
            queries.append(query)
            return [] if query else [self.repo("new/repo")]

        with mock.patch.multiple(
            daily,
            fetch_github_trending=fake_trending,
            get_recent_featured_repo_urls=lambda: set(),
        ):
            picked = daily.fetch_til_candidates(dt.date(2026, 11, 23))

        self.assertEqual([p["title"] for p in picked], ["new/repo"])
        self.assertEqual(queries[1], None)


class GithubRadarPostTests(unittest.TestCase):
    def test_recent_featured_urls_ignore_source_footer(self) -> None:
        original_posts_dir = daily.POSTS_DIR
        with tempfile.TemporaryDirectory() as temp_dir:
            daily.POSTS_DIR = Path(temp_dir)
            today = dt.date.today().isoformat()
            (daily.POSTS_DIR / f"{today}-radar.md").write_text(
                "본문 https://github.com/example/featured\n\n"
                "---\n\n**참고한 원본 소스**\n\n"
                "- [unused](https://github.com/example/unused)\n",
                encoding="utf-8",
            )
            try:
                urls = daily.get_recent_featured_repo_urls()
            finally:
                daily.POSTS_DIR = original_posts_dir

        self.assertIn("https://github.com/example/featured", urls)
        self.assertNotIn("https://github.com/example/unused", urls)

    def test_recent_titles_can_skip_previous_radar_issues(self) -> None:
        original_posts_dir = daily.POSTS_DIR
        with tempfile.TemporaryDirectory() as temp_dir:
            daily.POSTS_DIR = Path(temp_dir)
            today = dt.date.today().isoformat()
            (daily.POSTS_DIR / f"{today}-github-radar-1.md").write_text(
                '---\ntitle: "이번 주 GitHub Radar 5선"\n---\n', encoding="utf-8"
            )
            (daily.POSTS_DIR / f"{today}-news-2.md").write_text(
                '---\ntitle: "오늘의 기술 뉴스"\n---\n', encoding="utf-8"
            )
            try:
                all_titles = daily.get_recent_titles()
                non_radar = daily.get_recent_titles(exclude_content_type="github_radar")
                (daily.POSTS_DIR / f"{today}-til-3.md").write_text(
                    '---\ntitle: "저장소 살펴보기"\n---\n', encoding="utf-8"
                )
                radar_dup_titles = daily.get_recent_titles(exclude_content_type=("github_radar", "til"))
            finally:
                daily.POSTS_DIR = original_posts_dir

        self.assertEqual(sorted(all_titles), ["오늘의 기술 뉴스", "이번 주 GitHub Radar 5선"])
        self.assertEqual(non_radar, ["오늘의 기술 뉴스"])
        self.assertEqual(radar_dup_titles, ["오늘의 기술 뉴스"])

    def test_write_post_uses_radar_category_and_tags(self) -> None:
        original_posts_dir = daily.POSTS_DIR
        original_slugify = daily._slugify
        with tempfile.TemporaryDirectory() as temp_dir:
            daily.POSTS_DIR = Path(temp_dir)
            daily._slugify = lambda title, content_type, hint="": "github-radar-test"
            try:
                path = daily.write_post(
                    {
                        "title": "이번 주 GitHub 프로젝트 3선",
                        "body": "본문",
                        "sources": [
                            {
                                "title": "example/project",
                                "url": "https://github.com/example/project",
                            }
                        ],
                        "picked": None,
                    },
                    "github_radar",
                    dt.date(2026, 9, 19),
                )
                text = path.read_text(encoding="utf-8")
            finally:
                daily.POSTS_DIR = original_posts_dir
                daily._slugify = original_slugify

        self.assertIn("  - github-radar", text)
        self.assertIn('category_label: "GitHub Radar · Auto"', text)
        self.assertIn("  - Open Source", text)
        # Radar is weekly; the notice used to say "매일" (2026-12-26).
        self.assertIn("이 글은 매주 토요일 정해진 시각에 GitHub Search API에서", text)
        self.assertNotIn("매일", text)

    RADAR_ORDER = [
        {"id": 3, "title": "o1/NoModem", "url": "https://github.com/o1/NoModem", "stars": 11599,
         "stars_per_day": 1449.9, "trend_score": 2.15},
        {"id": 1, "title": "o2/blood", "url": "https://github.com/o2/blood", "stars": 11128,
         "stars_per_day": 856.0, "trend_score": 2.15},
        {"id": 2, "title": "o3/humanoit", "url": "https://github.com/o3/humanoit", "stars": 7767,
         "stars_per_day": 863.0, "trend_score": 2.15},
    ]
    RADAR_BODY = (
        "## 이번 주 선정 기준과 전제\n\n기준 문단입니다.\n\n"
        "## o1/NoModem: 무엇인가\n\n설명. URL: https://github.com/o1/NoModem\n\n"
        "## o2/blood: 무엇인가\n\n설명. URL: https://github.com/o2/blood\n\n"
        "## o3/humanoit: 무엇인가\n\n설명. URL: https://github.com/o3/humanoit\n\n"
        "## 살펴볼 때 확인할 것\n\n- 라이선스\n"
    )

    def test_radar_order_sentence_is_built_by_code_and_placed_before_the_first_repository(self) -> None:
        body = daily.insert_radar_order_note(self.RADAR_BODY, self.RADAR_ORDER)
        intro, rest = body.split("## o1/NoModem", 1)
        self.assertIn("기준 문단입니다.", intro)
        self.assertIn("이번 주 3건은 점수가 모두 같아 누적 stars가 많은 순으로 적었습니다.", intro)
        self.assertIn("그래서 나열 순서가 일평균 stars 순서와 다릅니다.", intro)
        self.assertNotIn("나열 순서는", rest)
        self.assertEqual(body.replace(daily.radar_selection.order_note(self.RADAR_ORDER) + "\n\n", ""),
                         self.RADAR_BODY)

    def test_radar_order_sentence_counts_only_repositories_the_body_covers(self) -> None:
        body = self.RADAR_BODY.replace(
            "## o2/blood: 무엇인가\n\n설명. URL: https://github.com/o2/blood\n\n", "")
        noted = daily.insert_radar_order_note(body, self.RADAR_ORDER)
        self.assertIn("이번 주 2건은", noted)
        self.assertNotIn("다릅니다", noted)  # 1449.9 then 863.0: no visible inversion
        self.assertEqual(daily.insert_radar_order_note("본문", []), "본문")

    def test_radar_code_check_rejects_verdicts_order_claims_and_reordering(self) -> None:
        def problem(body, title="제목"):
            return daily.radar_style_problem({"title": title, "summary": "", "body": body,
                                              "radar_order": self.RADAR_ORDER})

        self.assertEqual(problem(self.RADAR_BODY), "")
        self.assertEqual(problem(self.RADAR_BODY + "관심을 가질 만한 이유는 README의 진행 표입니다.\n"), "")
        for phrase in ("코드를 직접 들여다볼 만합니다.", "참고가 될 만하지만 이릅니다.", "먼저 살펴볼 만합니다.",
                       "써 볼 만한 도구입니다."):
            self.assertIn("판정 표현", problem(self.RADAR_BODY + phrase + "\n"), phrase)
        self.assertIn("나열 순서 기준", problem(self.RADAR_BODY.replace("기준 문단입니다.", "성장 속도 순으로 3건을 추렸습니다.")))
        self.assertIn("나열 순서 기준", problem(self.RADAR_BODY, title="일평균 stars 순 3선"))
        swapped = self.RADAR_BODY.replace("o2/blood", "TMP").replace("o3/humanoit", "o2/blood").replace("TMP", "o3/humanoit")
        self.assertEqual(problem(swapped), "저장소를 다룬 순서가 선정 순서와 다름")

    def test_radar_prompt_states_weekly_rules_without_asking_for_a_verdict(self) -> None:
        captured = {}
        originals = (daily.enrich_sources, daily._claude)
        daily.enrich_sources = lambda sources, max_chars=0: [dict(s, evidence=[]) for s in sources]
        daily._claude = lambda prompt, **kw: captured.setdefault("prompt", prompt) and "본문\nTITLE: 제목\nSUMMARY: 요약"
        try:
            draft = daily.generate_draft_github_radar([
                dict(item, description="d", language="C", created_at="2026-12-18T00:00:00Z",
                     pushed_at="2026-12-25T00:00:00Z", age_days=8, license="MIT") for item in self.RADAR_ORDER])
        finally:
            daily.enrich_sources, daily._claude = originals
        rules = captured["prompt"].split("Fetched source data:")[0]
        self.assertNotIn("살펴볼 만한지", rules)
        self.assertNotIn("저장소 중 성장 속도 순)", rules)
        self.assertIn("판정 표현을 쓰지 마세요", rules)
        self.assertIn("저장소는 위 목록 순서 그대로 다루세요", rules)
        self.assertEqual([r["id"] for r in draft["radar_order"]], [3, 1, 2])


class RunRetryAndFallbackTests(unittest.TestCase):
    """요일 슬롯의 재시도·대체 경로와 watchdog 상태 마커. 외부 호출(API·Claude·git)은 전부 막는다."""

    saturday = dt.date(2026, 10, 10)
    sunday = dt.date(2026, 10, 11)
    url = "https://github.com/example/project"
    PASS_FACT = {"팩트": True, "최신성": True, "공식출처": True, "중복충돌": True}
    FAIL_FACT = {**PASS_FACT, "중복충돌": False, "_reason": "최근 글과 주제가 사실상 동일"}
    PASS_QUALITY = {
        "검색의도": True, "반복제거": True, "제목/CTR": 90, "네이버SEO": 90,
        "모바일UX": 90, "차별성": 90, "생성형검색": 90,
    }

    def draft(self, body: str | None = None) -> dict:
        return {
            "title": "제목", "summary": "", "body": body or f"본문 {self.url}",
            "sources": [{"title": "example/project", "url": self.url}], "picked": None,
        }

    def run_day(self, target_date, *, facts, radar_bodies=None, radar_sources=None,
                radar_error=None, commits=None, forced=""):
        sources = [{"title": "example/project", "url": self.url}]
        calls = {"radar": 0, "excluded": []}
        fact_iter = iter(facts)
        bodies = iter(radar_bodies or [])

        def recent_titles(*_args, **kwargs):
            calls["excluded"].append(kwargs.get("exclude_content_type"))
            return []

        def radar_candidates(_date):
            if radar_error:
                raise radar_error
            return sources if radar_sources is None else radar_sources

        def radar_draft(_sources):
            calls["radar"] += 1
            return self.draft(next(bodies, None))

        out = io.StringIO()
        with tempfile.TemporaryDirectory() as temp_dir, mock.patch.multiple(
            daily,
            _STATUS_DIR=Path(temp_dir),
            get_recent_titles=recent_titles,
            fetch_github_radar_candidates=radar_candidates,
            generate_draft_github_radar=radar_draft,
            fetch_project_commits=lambda: commits or [],
            generate_draft_engineering=lambda _s, pick_rank=0: self.draft(),
            fetch_til_candidates=lambda: sources,
            fetch_hackernews_top=lambda: sources,
            generate_draft_til=lambda _s, pick_rank=0: self.draft(),
            generate_draft_news=lambda _s: self.draft(),
            fact_check_agent=lambda _d, _t: next(fact_iter),
            quality_check_agent=lambda _d, _c: self.PASS_QUALITY,
            write_post=lambda _d, c, _t: Path(temp_dir) / f"{c}.md",
            commit_and_push=lambda _p: None,
        ), mock.patch.dict(os.environ, {"DAILY_POST_TYPE": forced}), contextlib.redirect_stdout(out):
            daily.run(target_date)
            [marker_path] = Path(temp_dir).glob("techblog-*.json")
            marker = json.loads(marker_path.read_text(encoding="utf-8"))
        calls["marker_name"] = marker_path.name
        return marker, calls, out.getvalue()

    def test_forced_radar_on_a_weekday_does_not_fall_back(self) -> None:
        monday = dt.date(2026, 12, 7)
        marker, calls, log = self.run_day(monday, facts=[self.FAIL_FACT] * 3, forced="github_radar")
        self.assertEqual(calls["radar"], 3)
        self.assertIn("대체 없이 종료", log)
        self.assertFalse(marker["published"])
        self.assertEqual(calls["marker_name"], "techblog-%s-manual-github_radar.json" % dt.date.today().strftime("%Y%m%d"))

    def test_forced_til_publishes_til_on_a_news_day(self) -> None:
        news_day = next(dt.date(2026, 12, d) for d in range(7, 12)
                        if daily._fallback_content_type(dt.date(2026, 12, d)) == "news")
        marker, calls, _ = self.run_day(news_day, facts=[self.PASS_FACT], forced="til")
        self.assertTrue(marker["published"])
        self.assertEqual(marker["contentType"], "til")
        self.assertIn("-manual-til", calls["marker_name"])

    def test_radar_retries_until_a_draft_passes(self) -> None:
        marker, calls, log = self.run_day(
            self.saturday,
            radar_bodies=["본문 度 " + self.url, "본문 https://example.com/invented", None],
            facts=[self.PASS_FACT],
        )
        self.assertEqual(calls["radar"], 3)
        self.assertIn(("github_radar", "til"), calls["excluded"])
        self.assertIn("한자 오염 감지", log)
        self.assertIn("링크 검증 실패", log)
        self.assertEqual(marker["published"], True)
        self.assertEqual(marker["contentType"], "github_radar")
        self.assertNotIn("fallbackFrom", marker)

    def test_radar_validation_failure_falls_back_and_is_recorded(self) -> None:
        marker, calls, log = self.run_day(self.saturday, facts=[self.FAIL_FACT] * 3 + [self.PASS_FACT])
        self.assertEqual(calls["radar"], 3)
        self.assertIn("GitHub Radar 3번 시도 모두 검증 실패, 평소 유형으로 대체", log)
        self.assertEqual(marker["published"], True)
        self.assertEqual(marker["contentType"], daily._fallback_content_type(self.saturday))
        self.assertEqual(marker["fallbackFrom"], "github_radar(3번 시도 모두 검증 실패)")

    def test_radar_fallback_reason_distinguishes_shortage_and_fetch_error(self) -> None:
        marker, calls, _ = self.run_day(self.saturday, radar_sources=[], facts=[self.PASS_FACT])
        self.assertEqual(calls["radar"], 0)
        self.assertEqual(marker["fallbackFrom"], "github_radar(선정 2개 미만)")

        marker, _, _ = self.run_day(
            self.saturday, radar_error=RuntimeError("rate limit"), facts=[self.PASS_FACT]
        )
        self.assertEqual(marker["fallbackFrom"], "github_radar(소재 수집 실패: rate limit)")

    def test_engineering_gets_one_attempt_then_falls_back(self) -> None:
        commits = [{"repo": "r", "title": "t", "body": "b" * 100, "files_changed": "", "url": ""}]
        marker, _, out = self.run_day(self.sunday, commits=commits,
                                      facts=[self.FAIL_FACT, self.PASS_FACT])
        self.assertEqual(marker["fallbackFrom"], "engineering(검증 실패(1회 시도))")
        self.assertTrue(marker["published"])
        self.assertIn("생성 시도 1/1", out)

    def test_engineering_without_commits_falls_back(self) -> None:
        marker, _, _ = self.run_day(self.sunday, commits=[], facts=[self.PASS_FACT])
        self.assertEqual(marker["fallbackFrom"], "engineering(이번 주 커밋 소재 없음)")
        self.assertEqual(marker["contentType"], daily._fallback_content_type(self.sunday))

    def test_skip_after_every_attempt_fails_keeps_type_in_marker(self) -> None:
        marker, _, log = self.run_day(self.saturday, facts=[self.FAIL_FACT] * 6)
        self.assertIn("오늘은 발행을 건너뜀", log)
        self.assertEqual(marker["published"], False)
        self.assertEqual(marker["reason"], "3번 시도 모두 검증 실패")
        self.assertEqual(marker["fallbackFrom"], "github_radar(3번 시도 모두 검증 실패)")


    def test_radar_only_skips_non_saturday_without_publishing(self) -> None:
        with mock.patch.object(daily, "RADAR_ONLY", True):
            for day in (dt.date(2026, 12, 21), dt.date(2026, 12, 23), dt.date(2026, 12, 27)):
                marker, calls, log = self.run_day(day, facts=[self.PASS_FACT])
                self.assertFalse(marker["published"])
                self.assertEqual(marker["outcome"], "skipped")
                self.assertEqual(calls["radar"], 0)
                self.assertIn("건너뜀", log)

    def test_radar_only_still_publishes_saturday_radar(self) -> None:
        with mock.patch.object(daily, "RADAR_ONLY", True):
            marker, calls, _ = self.run_day(self.saturday, facts=[self.PASS_FACT])
        self.assertTrue(marker["published"])
        self.assertEqual(marker["contentType"], "github_radar")

    def test_radar_only_failed_radar_skips_instead_of_falling_back(self) -> None:
        with mock.patch.object(daily, "RADAR_ONLY", True):
            marker, calls, log = self.run_day(self.saturday, facts=[self.FAIL_FACT] * 6)
        self.assertFalse(marker["published"])
        self.assertEqual(marker["contentType"], "github_radar")
        self.assertNotIn("평소 유형으로 대체", log)

    def test_radar_only_does_not_block_forced_manual_run(self) -> None:
        with mock.patch.object(daily, "RADAR_ONLY", True):
            marker, _, _ = self.run_day(dt.date(2026, 12, 23), facts=[self.PASS_FACT], forced="til")
        self.assertTrue(marker["published"])


class SlugTest(unittest.TestCase):
    """자동 글 주소: 시각 숫자 대신 소재 이름, 겹치면 번호, 소재가 없으면 예전 방식."""

    def _slug(self, draft: dict, content_type: str, existing: tuple[str, ...] = ()) -> str:
        original_posts_dir = daily.POSTS_DIR
        with tempfile.TemporaryDirectory() as temp_dir:
            daily.POSTS_DIR = Path(temp_dir)
            for name in existing:
                (Path(temp_dir) / name).write_text("---\n---\n", encoding="utf-8")
            try:
                return daily._slugify(draft.get("title", ""), content_type, daily._slug_hint(draft))
            finally:
                daily.POSTS_DIR = original_posts_dir

    def test_til_uses_repo_name(self) -> None:
        draft = {"title": "GestaltX로 보는 구조", "picked": {"title": "owner/GestaltX"}, "body": "", "sources": []}
        self.assertEqual(self._slug(draft, "til"), "til-gestaltx")

    def test_engineering_uses_local_repo(self) -> None:
        draft = {"title": "개발기", "picked": {"repo": "risk-alert-bot", "title": "fix: x"}, "body": "", "sources": []}
        self.assertEqual(self._slug(draft, "engineering"), "engineering-risk-alert-bot")

    def test_news_uses_first_cited_english_source_and_limits_words(self) -> None:
        url = "https://news.ycombinator.com/item?id=1"
        draft = {"title": "오늘의 뉴스", "picked": None, "body": f"본문 [링크]({url})",
                 "sources": [{"title": "Show HN: A tiny Rust database for embedded devices today", "url": url}]}
        self.assertEqual(self._slug(draft, "news"), "news-show-hn-a-tiny-rust-database")

    def test_collision_gets_number(self) -> None:
        draft = {"title": "t", "picked": {"title": "o/GestaltX"}, "body": "", "sources": []}
        slug = self._slug(draft, "til", existing=("2026-11-01-til-gestaltx.md", "2026-11-05-til-gestaltx-2.md"))
        self.assertEqual(slug, "til-gestaltx-3")

    def test_no_english_hint_falls_back_to_timestamp(self) -> None:
        draft = {"title": "한국어 제목", "picked": None, "body": "", "sources": [{"title": "한국어 출처", "url": ""}]}
        self.assertRegex(self._slug(draft, "github_radar"), r"^github-radar-\d{10}$")

    def test_slug_prefix_still_matches_recent_title_filter(self) -> None:
        draft = {"title": "t", "picked": {"title": "o/Repo"}, "body": "", "sources": []}
        self.assertTrue(self._slug(draft, "github_radar").startswith("github-radar-"))


class PostMetaTest(unittest.TestCase):
    """excerpt / 본문 H1 정규화 — 생성형 엔진이 인용할 근거가 되는 메타데이터."""

    def _write(self, draft: dict, content_type: str = "news") -> str:
        original_posts_dir = daily.POSTS_DIR
        original_slugify = daily._slugify
        with tempfile.TemporaryDirectory() as temp_dir:
            daily.POSTS_DIR = Path(temp_dir)
            daily._slugify = lambda title, content_type, hint="": "meta-test"
            try:
                path = daily.write_post(draft, content_type, dt.date(2026, 10, 6))
                return path.read_text(encoding="utf-8")
            finally:
                daily.POSTS_DIR = original_posts_dir
                daily._slugify = original_slugify

    def test_split_meta_separates_summary_and_demotes_body_h1(self) -> None:
        title, summary, body = daily._split_meta(
            "# 오늘의 브리핑\n\n첫 문단입니다.\n\nTITLE: 오늘의 개발 뉴스 3가지\nSUMMARY: 세 가지 소식을 각각 왜 봐둘 만한지로 정리했습니다."
        )
        self.assertEqual(title, "오늘의 개발 뉴스 3가지")
        self.assertEqual(summary, "세 가지 소식을 각각 왜 봐둘 만한지로 정리했습니다.")
        self.assertNotIn("TITLE:", body)
        self.assertNotIn("SUMMARY:", body)
        # 레이아웃이 이미 제목을 H1으로 출력하므로 본문 H1은 남으면 안 된다.
        self.assertNotIn("\n# ", "\n" + body)
        self.assertIn("## 오늘의 브리핑", body)

    def test_write_post_uses_model_summary_as_excerpt(self) -> None:
        text = self._write(
            {
                "title": "오늘의 개발 뉴스 3가지",
                "summary": "세 가지 소식을 각각 왜 봐둘 만한지로 정리했습니다.",
                "body": "첫 문단입니다.",
                "sources": [],
                "picked": None,
            }
        )
        self.assertIn('excerpt: "세 가지 소식을 각각 왜 봐둘 만한지로 정리했습니다."', text)

    def test_write_post_falls_back_to_first_paragraph(self) -> None:
        # 모델이 SUMMARY를 빠뜨리거나 제목을 그대로 되풀이하면 본문에서 뽑는다.
        for summary in ("", "오늘의 개발 뉴스 3가지"):
            text = self._write(
                {
                    "title": "오늘의 개발 뉴스 3가지",
                    "summary": summary,
                    "body": "## 소제목\n\n오늘은 보안 사고와 인프라 도구 소식이 섞여 있습니다.",
                    "sources": [],
                    "picked": None,
                }
            )
            self.assertIn('excerpt: "오늘은 보안 사고와 인프라 도구 소식이 섞여 있습니다."', text)

    def test_code_fence_comments_are_not_treated_as_headings(self) -> None:
        body = "본문입니다.\n\n```bash\n# 설치 스크립트\nbrew install foo\n```\n"
        self.assertIn("# 설치 스크립트", normalize_headings(body, "제목"))

    def test_heading_without_space_after_hashes_gets_one(self) -> None:
        # 2026-12-10 til-filee: "##파일 변환기를…" showed as plain text on GitHub Pages (GFM).
        body = "##파일 변환기를 왜 또 만들었을까\n\n본문\n\n### 이미 공백\n\n#123 이슈\n\n```\n##코드\n```"
        out = normalize_headings(body, "제목")
        self.assertIn("## 파일 변환기를 왜 또 만들었을까", out)
        self.assertIn("### 이미 공백", out)
        self.assertIn("#123 이슈", out)
        self.assertIn("##코드", out)


class MixedWordTests(unittest.TestCase):
    def test_korean_prefix_with_acronym_is_not_broken(self) -> None:
        body = "비ASCII 문자와 맥OS, 웹API 지원. GPT가 iPhone에서 동작한다."
        self.assertEqual(daily.find_broken_mixed_words(body), [])

    def test_language_switch_inside_word_is_still_caught(self) -> None:
        self.assertEqual(daily.find_broken_mixed_words("암azon 서비스"), ["암azon"])


class TilPromptTests(unittest.TestCase):
    def test_prompt_does_not_suggest_an_age_and_forbids_elapsed_periods(self) -> None:
        source = {"title": "example/project", "url": "https://github.com/example/project",
                  "description": "A sufficiently descriptive project", "created_at": "2026-10-12T00:00:00Z",
                  "evidence": [{"url": "https://github.com/example/project/blob/" + "a" * 40 + "/README.md", "kind": "official_readme", "text": "README"}]}
        with mock.patch.object(daily, "enrich_sources", return_value=[source]), \
             mock.patch.object(daily, "_claude", return_value="본문\nTITLE: 제목") as claude:
            daily.generate_draft_til([source])
        prompt = claude.call_args.args[0]
        self.assertNotIn("14일", prompt)
        self.assertIn("경과 기간은 쓰지 말고", prompt)

    def test_repository_without_readme_is_skipped_before_any_paid_call(self) -> None:
        # 2026-12-04: README 429 led to a published TIL that only listed stars and language.
        source = {"title": "example/project", "url": "https://github.com/example/project",
                  "description": "A sufficiently descriptive project", "stars": 10,
                  "evidence": [], "evidence_error": "429 Client Error: Too Many Requests"}
        with mock.patch.object(daily, "enrich_sources", return_value=[source]),              mock.patch.object(daily, "_claude") as claude:
            with self.assertRaisesRegex(ValueError, "README 미확보"):
                daily.generate_draft_til([source])
        claude.assert_not_called()


class CostControlTests(unittest.TestCase):
    """원문 중복 제거·길이 상한·토큰 기록·하루 상한. 외부 호출은 전부 가짜로 대신한다."""

    readme_text = "README-BODY " * 50
    repo = "https://github.com/example/project"
    readme_url = repo + "/blob/" + "a" * 40 + "/README.md"

    def setUp(self) -> None:
        self.usage_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.usage_dir.cleanup)
        patcher = mock.patch.object(daily, "_USAGE_DIR", Path(self.usage_dir.name))
        patcher.start()
        self.addCleanup(patcher.stop)

    def picked(self) -> dict:
        return {"title": "example/project", "url": self.repo, "stars": 10, "created_at": "2026-10-12",
                "description": "A sufficiently descriptive project",
                "evidence": [{"url": self.readme_url, "kind": "official_readme", "text": self.readme_text}]}

    def test_til_prompt_carries_readme_once_and_uses_readme_cap(self) -> None:
        with mock.patch.object(daily, "enrich_sources", return_value=[self.picked()]) as enrich, \
             mock.patch.object(daily, "_claude", return_value="본문\nTITLE: 제목") as claude:
            draft = daily.generate_draft_til([self.picked()])
        self.assertEqual(enrich.call_args.kwargs["max_chars"], daily.README_MAX_CHARS)
        self.assertEqual(claude.call_args.args[0].count(self.readme_text), 1)
        self.assertEqual(json.dumps(draft["sources"], ensure_ascii=False).count(self.readme_text), 1)
        self.assertIn(self.readme_url, {s["url"] for s in draft["sources"]})

    def test_enrich_respects_max_chars(self) -> None:
        from scripts import source_evidence
        with mock.patch.object(source_evidence, "_article", return_value="x" * 50_000), \
             mock.patch.object(source_evidence, "print", create=True):
            [source] = source_evidence.enrich_sources([{"title": "t", "url": "https://example.com/a"}],
                                                      max_chars=daily.NEWS_ARTICLE_MAX_CHARS)
        self.assertEqual(len(source["evidence"][0]["text"]), daily.NEWS_ARTICLE_MAX_CHARS)

    def test_news_fetches_only_top_scored_originals(self) -> None:
        items = [{"title": f"story {i}", "url": f"https://example.com/{i}", "score": i, "description": ""}
                 for i in range(8)]

        def fake_enrich(sources, max_chars):
            # story 6 fails (e.g. 403): the next-best story takes its place.
            return [{**s, "evidence": [] if s["score"] == 6 else
                     [{"url": s["url"], "kind": "original_article", "text": "body"}]} for s in sources]

        with mock.patch.object(daily, "enrich_sources", side_effect=fake_enrich) as enrich, \
             mock.patch.object(daily, "_claude", return_value="본문\nTITLE: 제목") as claude:
            draft = daily.generate_draft_news(items)
        self.assertEqual([c.args[0][0]["score"] for c in enrich.call_args_list], [7, 6, 5, 4, 3, 2])
        self.assertTrue(all(c.kwargs["max_chars"] == daily.NEWS_ARTICLE_MAX_CHARS for c in enrich.call_args_list))
        # Only fetched originals reach the writer (2026-12-07): no link-only subjects.
        self.assertEqual([s["score"] for s in draft["sources"]], [7, 5, 4, 3, 2])
        self.assertNotIn("story 6", claude.call_args.args[0])
        self.assertNotIn("story 1", claude.call_args.args[0])

    def test_news_without_enough_originals_is_skipped_before_any_paid_call(self) -> None:
        items = [{"title": f"story {i}", "url": f"https://example.com/{i}", "score": i} for i in range(8)]

        def fake_enrich(sources, max_chars):
            return [{**s, "evidence": [] if s["score"] < 6 else
                     [{"url": s["url"], "kind": "original_article", "text": "body"}]} for s in sources]

        with mock.patch.object(daily, "enrich_sources", side_effect=fake_enrich), \
             mock.patch.object(daily, "_claude") as claude:
            with self.assertRaisesRegex(ValueError, "2건뿐"):
                daily.generate_draft_news(items)
        claude.assert_not_called()

    def test_reviewers_get_sources_once_without_indent(self) -> None:
        draft = {"title": "제목", "summary": "", "body": "본문", "sources": [self.picked()],
                 "picked": self.picked(), "review_context": [self.picked()]}
        prompts = []

        def fake_claude(prompt, **_kw):
            prompts.append(prompt)
            return "팩트: PASS\n최신성: PASS\n공식출처: PASS\n중복충돌: PASS\n사유: 없음" if len(prompts) == 1 \
                else '{"all_claims_supported": false}'

        with mock.patch.object(daily, "_claude", side_effect=fake_claude):
            daily.fact_check_agent(draft, [])
        checklist, audit = prompts
        self.assertEqual(checklist.count(self.readme_text), 1)
        self.assertNotIn('\n  "', checklist)  # no indent=2 JSON
        self.assertEqual(audit.count(self.readme_text), 1)

    def fake_response(self, inp: int, out: int) -> SimpleNamespace:
        return SimpleNamespace(content=[SimpleNamespace(type="text", text="ok")], stop_reason="end_turn",
                               usage=SimpleNamespace(input_tokens=inp, output_tokens=out))

    def test_usage_is_logged_and_accumulated_per_day(self) -> None:
        out = io.StringIO()
        responses = iter([self.fake_response(1000, 200), self.fake_response(3000, 400)])
        with mock.patch.object(daily._client.messages, "create", lambda **_kw: next(responses)), \
                contextlib.redirect_stdout(out):
            daily._claude("a")
            daily._claude("b")
        self.assertEqual(daily.today_usage(), {"input": 4000, "output": 600, "calls": 2})
        self.assertIn("토큰: 입력 3,000 / 출력 400 (오늘 누적 4,600", out.getvalue())

    def test_budget_stops_remaining_attempts_and_marker_records_tokens(self) -> None:
        daily._usage_path().write_text(json.dumps({"input": 140_000, "output": 20_000, "calls": 9}),
                                       encoding="utf-8")
        out = io.StringIO()
        # 상한은 환경변수로 바뀔 수 있다 — 고정하지 않으면 DAILY_TOKEN_BUDGET 을 준 실행에서 이 테스트가
        # 실패해 런처가 생성을 시작하지 못한다(2026-10-25 수동 실행).
        with tempfile.TemporaryDirectory() as status_dir, mock.patch.multiple(
            daily, _STATUS_DIR=Path(status_dir), get_recent_titles=lambda *a, **k: [], DAILY_TOKEN_BUDGET=150_000,
            fetch_til_candidates=lambda: [self.picked()], fetch_hackernews_top=lambda: [self.picked()],
            generate_draft_til=mock.Mock(side_effect=AssertionError("must not generate")),
            generate_draft_news=mock.Mock(side_effect=AssertionError("must not generate")),
        ), contextlib.redirect_stdout(out):
            daily.run(dt.date(2026, 10, 21))
            [marker_path] = Path(status_dir).glob("techblog-*.json")
            marker = json.loads(marker_path.read_text(encoding="utf-8"))
        self.assertEqual(marker["reason"], "토큰 상한 도달")
        self.assertEqual(marker["tokens"]["input"], 140_000)
        self.assertIn("남은 시도 중단", out.getvalue())

    def test_oversized_call_is_never_sent(self) -> None:
        # 2026-12-06: a 446,000-character commit list went out as ~292,000 input tokens.
        create = mock.Mock(side_effect=AssertionError("must not send"))
        with mock.patch.object(daily._client.messages, "create", create), \
                mock.patch.object(daily, "_budget_blocked", False), \
                contextlib.redirect_stdout(io.StringIO()):
            with self.assertRaises(daily.TokenBudgetExceeded):
                daily._claude("x" * (daily.MAX_CALL_INPUT_TOKENS * 2 + 2))
            self.assertTrue(daily.over_token_budget())
        create.assert_not_called()

    def test_call_that_would_pass_the_daily_budget_is_never_sent(self) -> None:
        # 2026-12-05 reached 360,000 of 300,000 because the budget was only checked per attempt.
        daily._usage_path().write_text(json.dumps({"input": 280_000, "output": 10_000, "calls": 9}),
                                       encoding="utf-8")
        create = mock.Mock(side_effect=AssertionError("must not send"))
        with mock.patch.object(daily._client.messages, "create", create), \
                mock.patch.multiple(daily, _budget_blocked=False, DAILY_TOKEN_BUDGET=300_000), \
                contextlib.redirect_stdout(io.StringIO()):
            with self.assertRaises(daily.TokenBudgetExceeded):
                daily._claude("x" * 40_000)  # ~20,000 estimated
        create.assert_not_called()
        with mock.patch.object(daily._client.messages, "create", lambda **_kw: self.fake_response(10, 1)), \
                mock.patch.multiple(daily, _budget_blocked=False, DAILY_TOKEN_BUDGET=300_000), \
                contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(daily._claude("x" * 10_000), "ok")  # ~5,000 still fits

    def test_budget_refusal_mid_attempt_ends_the_day_without_crashing(self) -> None:
        draft = {"title": "t", "summary": "s", "body": "b", "sources": [], "picked": None}
        with mock.patch.multiple(
            daily, _budget_blocked=False,
            generate_draft_news=mock.Mock(return_value=draft), _code_check_problem=lambda *a: "",
            fact_check_agent=mock.Mock(side_effect=daily.TokenBudgetExceeded("over")),
        ), contextlib.redirect_stdout(io.StringIO()):
            self.assertIsNone(daily._generate_valid_draft("news", [], []))
            self.assertEqual(daily.fact_check_agent.call_count, 1)


class PromptRuleTests(unittest.TestCase):
    """Radar 원문 상한·저장소 정보 출처 표기·engineering 지어내기 금지가 프롬프트에 들어가는지."""

    def capture(self, fn, *args, enrich_result=None):
        with mock.patch.object(daily, "enrich_sources", return_value=enrich_result or []) as enrich, \
             mock.patch.object(daily, "_claude", return_value="본문\nTITLE: 제목") as claude:
            fn(*args)
        return enrich, claude.call_args.args[0]

    def radar_source(self) -> dict:
        return {"title": "a/b", "url": "https://github.com/a/b", "description": "desc", "language": "Java",
                "stars": 10, "created_at": "2026-10-01", "pushed_at": "2026-10-20", "stars_per_day": 1,
                "license": "MIT", "evidence": []}

    def test_radar_uses_short_readme_cap_and_metadata_rule(self) -> None:
        enrich, prompt = self.capture(daily.generate_draft_github_radar, [self.radar_source()],
                                      enrich_result=[self.radar_source()])
        self.assertEqual(enrich.call_args.kwargs["max_chars"], daily.RADAR_README_MAX_CHARS)
        self.assertLess(daily.RADAR_README_MAX_CHARS, daily.README_MAX_CHARS)
        self.assertIn("GitHub 저장소 정보 기준", prompt)

    def test_til_has_metadata_rule(self) -> None:
        source = {**self.radar_source(), "description": "A sufficiently descriptive project",
                  "evidence": [{"url": "https://github.com/example/project/blob/" + "a" * 40 + "/README.md", "kind": "official_readme", "text": "README"}]}
        _, prompt = self.capture(daily.generate_draft_til, [source], enrich_result=[source])
        self.assertIn("'README에 따르면'으로 쓰지 마세요", prompt)

    def test_til_and_engineering_are_short_and_summary_first(self) -> None:
        source = {**self.radar_source(), "description": "A sufficiently descriptive project",
                  "evidence": [{"url": "https://github.com/example/project/blob/" + "a" * 40 + "/README.md", "kind": "official_readme", "text": "README"}]}
        _, til = self.capture(daily.generate_draft_til, [source], enrich_result=[source])
        self.assertIn("900~1300자", til)
        self.assertIn("README에 있는 사실을 먼저 요약", til)
        self.assertNotIn("1600~2200자", til)
        commit = {"repo": "today-signal", "title": "fix", "body": "b" * 100, "files_changed": "a.py", "url": ""}
        with mock.patch.object(daily, "_claude", return_value="본문\nTITLE: 제목") as claude:
            daily.generate_draft_engineering([commit])
        engineering = claude.call_args.args[0]
        self.assertIn("700~1000자", engineering)
        self.assertNotIn("어떻게 원인을 찾았는지 → 어떻게 고쳤는지", engineering)

    def test_engineering_forbids_filling_gaps(self) -> None:
        commit = {"repo": "today-signal", "title": "fix", "body": "b" * 100, "files_changed": "a.py", "url": ""}
        with mock.patch.object(daily, "_claude", return_value="본문\nTITLE: 제목") as claude:
            daily.generate_draft_engineering([commit])
        prompt = claude.call_args.args[0]
        self.assertIn("코드 식별자(상태 이름·함수명)", prompt)
        self.assertIn("커밋에는 나와 있지 않다", prompt)


class ReviseStepTests(unittest.TestCase):
    """검수 실패 시 지적된 문장만 고쳐 쓰고 다시 검수하는 단계. 외부 호출은 가짜로 대신한다."""

    url = "https://example.com/a"
    PASS = {"팩트": True, "최신성": True, "공식출처": True, "중복충돌": True}
    QUALITY = {"검색의도": True, "반복제거": True, "제목/CTR": 90, "네이버SEO": 90,
               "모바일UX": 90, "차별성": 90, "생성형검색": 90}

    def setUp(self) -> None:
        self.usage_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.usage_dir.cleanup)
        for patcher in (mock.patch.object(daily, "_USAGE_DIR", Path(self.usage_dir.name)),
                        mock.patch.object(daily, "print", create=True)):
            patcher.start()
            self.addCleanup(patcher.stop)

    def draft(self, body: str) -> dict:
        return {"title": "제목", "summary": "요약", "body": body + " " + self.url,
                "sources": [{"title": "a", "url": self.url}], "picked": None}

    def run_attempts(self, facts, revised_body="고친 본문"):
        revise = mock.Mock(return_value=self.draft(revised_body))
        with mock.patch.multiple(daily, generate_draft_news=lambda _s: self.draft("원래 본문"),
                                 fact_check_agent=mock.Mock(side_effect=facts), revise_draft=revise,
                                 quality_check_agent=lambda _d, _c: self.QUALITY, MAX_ATTEMPTS=1):
            result = daily._generate_valid_draft("news", [], [])
        return result, revise

    def saved_rejections(self) -> list[dict]:
        folder = Path(self.usage_dir.name) / "daily-post-rejected"
        return [json.loads(p.read_text(encoding="utf-8")) for p in sorted(folder.glob("*.json"))]

    def test_audit_rejection_saves_draft_with_findings_and_notes_attempt(self) -> None:
        # 2026-12-07: only code-check failures were kept, so audit verdicts could not be rechecked.
        daily._attempt_log.clear()
        problems = [{"claim": "원래 본문", "reason": "원문에 없음"}]
        failed = {**self.PASS, "팩트": False, "_reason": "지어낸 수치", "_problems": problems}
        result, _revise = self.run_attempts([failed, failed])
        self.assertIsNone(result)
        [saved] = self.saved_rejections()
        self.assertEqual(saved["stage"], "고쳐 쓴 뒤 팩트·근거 감사")
        self.assertEqual(saved["review"]["_problems"], problems)
        self.assertIn("고친 본문", saved["draft"]["body"])
        [entry] = daily._attempt_log
        self.assertEqual((entry["attempt"], entry["stage"], entry["reason"]),
                         (1, "고쳐 쓴 뒤 팩트·근거 감사", "지어낸 수치"))
        self.assertEqual(entry["subjects"], ["a"])

    def test_passing_draft_is_saved_with_its_review(self) -> None:
        # 2026-12-11: why the published "940" sentence passed could not be seen afterwards.
        result, _revise = self.run_attempts([dict(self.PASS, _audit={"claims": ["c"]})])
        self.assertIsNotNone(result)
        folder = Path(self.usage_dir.name) / "daily-post-passed"
        [saved] = [json.loads(p.read_text(encoding="utf-8")) for p in folder.glob("*.json")]
        self.assertEqual(saved["stage"], "통과")
        self.assertEqual(saved["review"]["fact"]["_audit"], {"claims": ["c"]})
        self.assertEqual(saved["review"]["quality"]["차별성"], 90)
        self.assertEqual(self.saved_rejections(), [])

    def test_quality_rejection_saves_draft_with_scores(self) -> None:
        daily._attempt_log.clear()
        low = {**self.QUALITY, "차별성": 10}
        with mock.patch.multiple(daily, generate_draft_news=lambda _s: self.draft("원래 본문"),
                                 fact_check_agent=lambda *_a, **_k: self.PASS,
                                 quality_check_agent=lambda _d, _c: low, MAX_ATTEMPTS=1):
            self.assertIsNone(daily._generate_valid_draft("news", [], []))
        [saved] = self.saved_rejections()
        self.assertEqual(saved["stage"], "품질")
        self.assertEqual(saved["review"]["차별성"], 10)
        self.assertIn("차별성 10", daily._attempt_log[0]["reason"])

    def test_marker_lists_attempts(self) -> None:
        failed = {**self.PASS, "팩트": False, "_reason": "지어낸 수치", "_problems": []}
        with tempfile.TemporaryDirectory() as status_dir, mock.patch.multiple(
            daily, _STATUS_DIR=Path(status_dir), get_recent_titles=lambda *a, **k: [],
            fetch_hackernews_top=lambda: [{"title": "a", "url": self.url}],
            fetch_til_candidates=lambda: [{"title": "a", "url": self.url}],
            generate_draft_news=lambda _s: self.draft("원래 본문"),
            generate_draft_til=lambda _s, pick_rank=0: self.draft("원래 본문"),
            fact_check_agent=mock.Mock(return_value=failed),
            revise_draft=mock.Mock(return_value=None), MAX_ATTEMPTS=2,
        ):
            daily.run(dt.date(2026, 12, 7))
            [marker_path] = Path(status_dir).glob("techblog-*.json")
            marker = json.loads(marker_path.read_text(encoding="utf-8"))
        self.assertFalse(marker["published"])
        self.assertEqual([a["attempt"] for a in marker["attempts"]], [1, 2])
        self.assertEqual({a["stage"] for a in marker["attempts"]}, {"팩트·근거 감사"})

    def test_unsupported_claims_are_revised_then_rechecked(self) -> None:
        problems = [{"claim": "원래 본문", "reason": "원문에 없음"}]
        failed = {**self.PASS, "팩트": False, "_reason": "원문 근거 감사 실패", "_problems": problems}
        result, revise = self.run_attempts([failed, self.PASS])
        self.assertEqual(revise.call_args.args[1], problems)
        self.assertIn("고친 본문", result["body"])

    def test_revised_draft_that_still_fails_is_not_published(self) -> None:
        failed = {**self.PASS, "팩트": False, "_reason": "지어낸 수치", "_problems": []}
        result, revise = self.run_attempts([failed, failed])
        self.assertIsNone(result)
        self.assertEqual(revise.call_args.args[1], [{"claim": "", "reason": "지어낸 수치"}])

    def test_audit_citation_failures_are_reaudited_without_rewriting(self) -> None:
        # 2026-12-02: the auditor judged the sentence supported but its own quote was not verbatim;
        # rewriting then deleted true figures. Re-audit the same draft instead.
        problems = [{"claim": "원래 본문", "reason": "원문에 없는 발췌", "audit_format": "원문에 없는 발췌"}]
        failed = {**self.PASS, "팩트": False, "_reason": "원문 근거 감사 실패", "_problems": problems,
                  "_checklist": dict(self.PASS)}
        facts = mock.Mock(side_effect=[failed, self.PASS])
        revise = mock.Mock()
        with mock.patch.multiple(daily, generate_draft_news=lambda _s: self.draft("원래 본문"),
                                 fact_check_agent=facts, revise_draft=revise,
                                 quality_check_agent=lambda _d, _c: self.QUALITY, MAX_ATTEMPTS=1):
            result = daily._generate_valid_draft("news", [], [])
        revise.assert_not_called()
        self.assertIn("원래 본문", result["body"])
        # The re-audit reuses the checklist and must re-cover the flagged sentence.
        self.assertEqual(facts.call_args.kwargs, {"checklist": self.PASS, "required_claims": ["원래 본문"]})

    def test_reaudit_reuses_checklist_and_names_required_claims(self) -> None:
        draft = self.draft("원래 본문")
        audit = json.dumps({"all_claims_supported": False, "claims": []})
        with mock.patch.object(daily, "_claude", return_value=audit) as claude:
            result = daily.fact_check_agent(draft, [], checklist=dict(self.PASS), required_claims=["원래 본문"])
        self.assertEqual(claude.call_count, 1)  # audit only, no checklist call
        self.assertIn("- 원래 본문", claude.call_args.args[0])
        self.assertFalse(result["팩트"])

    def test_format_only_problem_without_claim_text_is_not_reaudited(self) -> None:
        problems = [{"claim": "", "reason": "필드 누락", "audit_format": "필드 누락"}]
        failed = {**self.PASS, "팩트": False, "_reason": "원문 근거 감사 실패", "_problems": problems,
                  "_checklist": dict(self.PASS)}
        result, revise = self.run_attempts([failed])
        self.assertIsNone(result)
        revise.assert_not_called()

    def test_only_content_problems_are_sent_to_revision(self) -> None:
        problems = [{"claim": "a", "reason": "원문에 없는 발췌", "audit_format": "원문에 없는 발췌"},
                    {"claim": "원래 본문", "reason": "원문과 다름"}]
        failed = {**self.PASS, "팩트": False, "_reason": "원문 근거 감사 실패", "_problems": problems}
        facts = mock.Mock(side_effect=[failed, self.PASS])
        revise = mock.Mock(return_value=self.draft("고친 본문"))
        with mock.patch.multiple(daily, generate_draft_news=lambda _s: self.draft("원래 본문"),
                                 fact_check_agent=facts, revise_draft=revise,
                                 quality_check_agent=lambda _d, _c: self.QUALITY, MAX_ATTEMPTS=1):
            daily._generate_valid_draft("news", [], [])
        self.assertEqual(revise.call_args.args[1], [{"claim": "원래 본문", "reason": "원문과 다름"}])
        # The format-only sentence must still be re-covered by the audit of the revised draft (Codex review).
        self.assertEqual(facts.call_args.kwargs, {"required_claims": ["a"]})

    def test_claim_invented_by_auditor_is_not_required_in_reaudit(self) -> None:
        problems = [{"claim": "초안에 없는 문장", "reason": "초안에 없는 주장", "audit_format": "초안에 없는 주장"}]
        failed = {**self.PASS, "팩트": False, "_reason": "원문 근거 감사 실패", "_problems": problems,
                  "_checklist": dict(self.PASS)}
        facts = mock.Mock(side_effect=[failed, self.PASS])
        with mock.patch.multiple(daily, generate_draft_news=lambda _s: self.draft("원래 본문"),
                                 fact_check_agent=facts, revise_draft=mock.Mock(),
                                 quality_check_agent=lambda _d, _c: self.QUALITY, MAX_ATTEMPTS=1):
            daily._generate_valid_draft("news", [], [])
        self.assertEqual(facts.call_args.kwargs["required_claims"], [])

    def test_topic_duplication_is_not_revised(self) -> None:
        duplicate = {**self.PASS, "중복충돌": False, "_reason": "최근 글과 주제 동일"}
        result, revise = self.run_attempts([duplicate])
        self.assertIsNone(result)
        revise.assert_not_called()

    def test_revise_prompt_lists_problems_and_forbids_new_facts(self) -> None:
        draft = self.draft("원래 본문")
        with mock.patch.object(daily, "_claude", return_value="고친 본문 " + self.url) as claude:
            revised = daily.revise_draft(draft, [{"claim": "원래 본문", "reason": "원문에 없음"}])
        prompt = claude.call_args.args[0]
        self.assertIn("지적: 원문에 없음", prompt)
        self.assertIn("새로운 사실·수치·이름·링크를 추가하지 마세요", prompt)
        self.assertIn("'확인하지 못했다'", prompt)
        self.assertEqual(revised["title"], "제목")  # TITLE 줄이 없으면 원래 제목 유지
        self.assertIn("고친 본문", revised["body"])

    def test_revise_rejects_added_preamble(self) -> None:
        # 2026-12-02: 고친 방법을 설명하는 문장이 본문 첫 줄로 발행됐다.
        draft = {**self.draft("x"), "body": "## 소제목\n\n맞는 문장.\n\n틀린 문장."}
        problem = [{"claim": "틀린 문장.", "reason": "원문에 없음"}]
        cases = {
            "지적 사항은 하나이므로 해당 문장만 좁혀 수정합니다.\n\n## 소제목\n\n맞는 문장.\n\n고친 문장.": False,
            "## 소제목\n\n맞는 문장.\n\n고친 문장.": True,   # 고치기
            "## 소제목\n\n맞는 문장.": True,                 # 지우기
        }
        for reply, accepted in cases.items():
            with self.subTest(reply=reply[:12]), mock.patch.object(daily, "_claude", return_value=reply):
                self.assertEqual(daily.revise_draft(draft, problem) is not None, accepted)


class FactCheckAuditTests(unittest.TestCase):
    """근거 감사 호출의 토큰 한도와 잘린 응답 처리. Claude 호출은 가짜 응답으로 대신한다."""

    CHECKLIST = "팩트: PASS\n최신성: PASS\n공식출처: PASS\n중복충돌: PASS\n사유: 없음"
    draft = {"title": "제목", "summary": "", "body": "본문", "sources": []}

    def run_fact_check(self, audit_text: str, audit_stop: str):
        calls = []

        def create(**kw):
            calls.append(kw)
            text, stop = (self.CHECKLIST, "end_turn") if len(calls) == 1 else (audit_text, audit_stop)
            return SimpleNamespace(
                content=[SimpleNamespace(type="text", text=text)],
                stop_reason=stop, usage=SimpleNamespace(output_tokens=kw["max_tokens"]),
            )

        out = io.StringIO()
        with mock.patch.object(daily._client.messages, "create", create), \
                contextlib.redirect_stdout(out):
            result = daily.fact_check_agent(self.draft, [])
        return result, calls, out.getvalue()

    def test_audit_has_room_for_measured_response_length(self) -> None:
        # 실측 감사 응답은 6.3~7.1k 출력 토큰이었다(2026-10-22). 4096이면 매번 잘린다.
        _, calls, _ = self.run_fact_check('{"all_claims_supported": false}', "end_turn")
        self.assertGreaterEqual(calls[1]["max_tokens"], 12000)

    def test_checklist_accepts_unlinked_private_commits(self) -> None:
        _, calls, _ = self.run_fact_check('{"all_claims_supported": false}', "end_turn")
        checklist = calls[0]["messages"][0]["content"]
        self.assertIn("링크가 없다는 이유로 FAIL하지 마세요", checklist)

    def test_audit_scope_matches_checklist_background_rule(self) -> None:
        # 체크리스트가 허용하는 일반 배경 지식을 감사만 실패로 보면 til/news가 통과할 수 없다.
        _, calls, _ = self.run_fact_check('{"all_claims_supported": false}', "end_turn")
        audit_prompt = calls[1]["messages"][0]["content"]
        self.assertIn("판정에서 제외", audit_prompt)
        self.assertNotIn("근거 없는 배경 사실", audit_prompt)

    def test_truncated_audit_fails_closed_and_logs_why(self) -> None:
        result, _, log = self.run_fact_check('{"all_claims_supported": true, "claims": [{"cl', "max_tokens")
        self.assertFalse(result["근거검증"])
        self.assertFalse(result["팩트"])
        self.assertIn("max_tokens", log)
        self.assertIn("근거 감사 응답 처리 실패", log)


if __name__ == "__main__":
    unittest.main()
