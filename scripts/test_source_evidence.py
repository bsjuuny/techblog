from __future__ import annotations

import base64
import datetime as dt
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

os.environ.setdefault("ANTHROPIC_API_KEY", "test-key-for-import-only")
from scripts import generate_daily_post as daily
from scripts import source_evidence as evidence


_usage_dir = tempfile.TemporaryDirectory()


def setUpModule() -> None:
    # Token tallies must never land in the real repo's .git (tonight's run would add to them).
    daily._USAGE_DIR = Path(_usage_dir.name)
    # Fake usage accumulates across tests and the env may set a budget; tests that exercise the
    # budget patch it themselves.
    daily.DAILY_TOKEN_BUDGET = 10**12


def tearDownModule() -> None:
    _usage_dir.cleanup()


class SourceEvidenceTests(unittest.TestCase):
    repo = "https://github.com/example/project"
    readme = repo + "/blob/" + "a" * 40 + "/README.md"
    text = "The model has 740M parameters. It supports more than 100 languages. Windows and Linux are beta."

    def setUp(self):
        # The launcher runs these tests before every daily run, so their log lines would
        # land in the scheduler log next to the real run.
        for module in (evidence, daily):
            patcher = mock.patch.object(module, "print", create=True)
            patcher.start()
            self.addCleanup(patcher.stop)

    def source(self):
        return {"title": "example/project", "url": self.repo,
                "description": "A sufficiently descriptive local file search application",
                "language": "Swift", "stars": 200,
                "evidence": [{"url": self.readme, "kind": "official_readme", "text": self.text}]}

    def draft(self):
        return {"title": "모델 사양", "summary": "740M 모델을 살펴봅니다.",
                "body": "모델 크기는 740M입니다. " + self.readme,
                "sources": evidence.evidence_sources([self.source()]), "picked": None}

    def audit(self):
        return {"all_claims_supported": True, "claims": [
            {"claim": "모델 크기는 740M입니다.", "supported": True,
             "url": self.readme, "quote": "The model has 740M parameters."}]}

    def test_footer_only_lists_body_sources_and_deduplicates(self):
        sources = [self.source(), {"title": "unused dog brace", "url": "https://example.com/dog"}, self.source()]
        draft = {**self.draft(), "body": "원본 " + self.repo + "/#intro", "sources": sources}
        with tempfile.TemporaryDirectory() as temp, mock.patch.object(daily, "POSTS_DIR", Path(temp)):
            text = daily.write_post(draft, "news", dt.date(2026, 10, 17)).read_text(encoding="utf-8")
        footer = text.split("**참고한 원본 소스**")[1]
        self.assertEqual(footer.count(self.repo), 1)
        self.assertNotIn("dog", footer)

    def test_url_boundaries_queries_and_examples(self):
        body = (self.repo + "-other\n```\n" + self.repo + "\n```\n<!-- " + self.repo + " -->")
        self.assertEqual(evidence.used_sources(body, [self.source()]), [])
        self.assertEqual(evidence.used_sources(self.repo + "?v=2", [self.source()]), [])

    def test_readme_fetch_is_pinned_and_preserves_specs(self):
        commit, readme = mock.Mock(), mock.Mock()
        commit.json.return_value = {"sha": "a" * 40}
        readme.json.return_value = {"encoding": "base64", "path": "README.md", "size": len(self.text),
                                    "content": base64.b64encode(self.text.encode()).decode()}
        with mock.patch.object(evidence.requests, "get", side_effect=[commit, readme]) as get:
            [source] = evidence.enrich_sources([self.source()])
        self.assertEqual(get.call_args.kwargs["params"], {"ref": "a" * 40})
        self.assertEqual(source["evidence"][0]["url"], self.readme)
        self.assertIn("740M", source["evidence"][0]["text"])
        self.assertIn("100 languages", source["evidence"][0]["text"])
        self.assertIn("beta", source["evidence"][0]["text"])

    def test_fetch_failure_does_not_invent_evidence(self):
        with mock.patch.object(evidence.requests, "get", side_effect=evidence.requests.Timeout("timeout")):
            [source] = evidence.enrich_sources([self.source()])
        self.assertEqual(source["evidence"], [])
        self.assertIn("evidence_error", source)
        draft = {**self.draft(), "sources": [source], "body": self.repo}
        self.assertFalse(evidence.validate_claim_audit(self.audit(), draft))

    def test_badge_alt_text_is_quotable(self):
        # 2026-12-05 Radar: languages were only in a badge's alt text and every quote failed.
        readme = ('<p><img src="https://img.shields.io/badge/Python%20%C2%B7%20Node-x" '
                  'alt="Python, Node, TypeScript, Ruby, Java, Kotlin, Go, PHP, C, C++, C#, R, PowerShell"></p>')
        for quote in ("Python, Node, TypeScript, Ruby, Java, Kotlin, Go, PHP, C, C++, C#, R, PowerShell",
                      'alt="Python, Node, TypeScript, Ruby, Java, Kotlin, Go, PHP, C, C++, C#, R, PowerShell">'):
            self.assertTrue(evidence.quote_in_document(quote, readme), quote)
        self.assertFalse(evidence.quote_in_document("Python, Node, TypeScript, Rust", readme))

    def test_metadata_pairs_without_colons_match_json_fields(self):
        document = json.dumps({"stars": 7125, "language": "Rust", "age_days": 3, "license": "GPL-3.0"})
        self.assertTrue(evidence.quote_in_document("stars 7125, language Rust, age_days 3, license GPL-3.0", document))
        self.assertTrue(evidence.quote_in_document('"stars": 7125, "language": "Rust"', document))
        self.assertFalse(evidence.quote_in_document("stars 7126, language Rust", document))
        self.assertFalse(evidence.quote_in_document("stars 7125, language RustLang", document))

    def test_huge_commit_stat_is_capped(self):
        stat = "\n".join(f" audio/{i}.mp3 | Bin 0 -> 1 bytes" for i in range(5000))
        stat += "\n 5000 files changed, 0 insertions(+), 0 deletions(-)"
        capped = daily._cap_stat(stat)
        self.assertLess(len(capped), 3000)
        self.assertTrue(capped.endswith("5000 files changed, 0 insertions(+), 0 deletions(-)"))
        self.assertIn("4960개 목록 생략", capped)
        self.assertEqual(daily._cap_stat(" a.py | 2 +-\n 1 file changed"), " a.py | 2 +-\n 1 file changed")

    def test_api_rate_limit_falls_back_to_raw_readme(self):
        limited = mock.Mock(status_code=429)
        limited.raise_for_status.side_effect = evidence.requests.HTTPError("429 Client Error")
        missing = mock.Mock(status_code=404)
        raw = mock.Mock(status_code=200, content=self.text.encode())
        with mock.patch.object(evidence.requests, "get", side_effect=[limited, missing, raw]) as get:
            [source] = evidence.enrich_sources([self.source()])
        self.assertNotIn("evidence_error", source)
        self.assertEqual(source["evidence"][0]["kind"], "official_readme")
        self.assertEqual(source["evidence"][0]["url"], self.repo + "/blob/HEAD/readme.md")
        self.assertIn("740M", source["evidence"][0]["text"])
        self.assertIn("raw.githubusercontent.com/example/project/HEAD/readme.md", get.call_args.args[0])

    def test_raw_fallback_failure_keeps_both_errors(self):
        limited = mock.Mock(status_code=429)
        limited.raise_for_status.side_effect = evidence.requests.HTTPError("429 Client Error")
        missing = mock.Mock(status_code=404)
        with mock.patch.object(evidence.requests, "get",
                               side_effect=[limited] + [missing] * len(evidence.RAW_README_NAMES)):
            [source] = evidence.enrich_sources([self.source()])
        self.assertEqual(source["evidence"], [])
        self.assertIn("API: 429", source["evidence_error"])
        self.assertIn("raw: README not found", source["evidence_error"])

    def test_repository_metadata_stays_citable_when_readme_fetch_fails(self):
        # 2026-12-04: every README fetch hit GitHub's anonymous 429 and quoted API values
        # ("stars": 45273) were rejected although the writer had been given exactly those.
        source = {k: v for k, v in self.source().items() if k != "evidence"}
        source.update(evidence=[], evidence_error="429 Client Error: Too Many Requests")
        draft = {**self.draft(), "sources": [source], "body": "stars는 200입니다. " + self.repo}
        audit = {"all_claims_supported": True, "claims": [
            {"claim": "stars는 200입니다.", "supported": True, "quote": '"stars": 200', "url": self.repo}]}
        self.assertTrue(evidence.validate_claim_audit(audit, draft))
        # README content is still not citable without the README.
        self.assertFalse(evidence.validate_claim_audit(self.audit(), {**draft, "body": self.readme}))

    def test_failed_non_repository_source_stays_headline_only(self):
        draft = {**self.draft(), "sources": [self.failed_news()], "body": self.failed_news()["url"]}
        audit = {"all_claims_supported": True, "claims": [
            {"claim": "주가 폭포를 사려 한다.", "supported": True,
             "quote": "Lawmakers want the state to buy the waterfall.", "url": self.failed_news()["url"]}]}
        self.assertFalse(evidence.validate_claim_audit(audit, draft))

    def test_github_get_uses_token_and_falls_back_when_rejected(self):
        ok, rejected = mock.Mock(status_code=200), mock.Mock(status_code=401)
        with mock.patch.dict(os.environ, {"GITHUB_TOKEN": "t"}), \
                mock.patch.object(evidence.requests, "get", side_effect=[ok]) as get:
            self.assertIs(evidence.github_get("https://api.github.com/x"), ok)
        self.assertEqual(get.call_args.kwargs["headers"]["Authorization"], "Bearer t")
        with mock.patch.dict(os.environ, {"GITHUB_TOKEN": "t"}), \
                mock.patch.object(evidence.requests, "get", side_effect=[rejected, ok]) as get:
            self.assertIs(evidence.github_get("https://api.github.com/x"), ok)
        self.assertNotIn("Authorization", get.call_args.kwargs["headers"])
        env = {k: v for k, v in os.environ.items() if k not in {"GITHUB_TOKEN", "GH_TOKEN"}}
        with mock.patch.dict(os.environ, env, clear=True), \
                mock.patch.object(evidence.requests, "get", side_effect=[ok]) as get:
            evidence.github_get("https://api.github.com/x")
        self.assertNotIn("Authorization", get.call_args.kwargs["headers"])

    def failed_news(self):
        return {"title": "Oregon waterfall for sale", "url": "https://apnews.com/article/x", "score": 120,
                "description": "Lawmakers want the state to buy the waterfall.",
                "evidence": [], "evidence_error": "403 Client Error: Forbidden"}

    def test_article_text_is_not_replaced_by_its_metadata(self):
        url = "https://example.com/posts/docker"
        article = "Unlike VMs, containers are just processes with special restrictions on them."
        source = {"title": "Docker is weird", "url": url, "score": 300,
                  "evidence": [{"url": url, "kind": "original_article", "text": article}]}
        draft = {"title": "오늘의 소식", "summary": "",
                 "body": "컨테이너는 제약이 걸린 프로세스이고 300점을 받았습니다. " + url,
                 "sources": evidence.evidence_sources([source]), "picked": None}
        audit = {"all_claims_supported": True, "claims": [
            {"claim": "컨테이너는 제약이 걸린 프로세스", "supported": True, "url": url, "quote": article},
            {"claim": "300점", "supported": True, "url": url, "quote": "score: 300"}]}
        self.assertTrue(evidence.validate_claim_audit(audit, draft))

    def test_repository_metadata_can_be_cited_via_readme_url(self):
        source = {**self.source(), "created_at": "2026-10-12T08:41:19Z", "forks": 1207}
        draft = {"title": "저장소", "summary": "", "body": "2026-10-12에 공개됐고 별 200개입니다. " + self.readme,
                 "sources": evidence.evidence_sources([source]), "picked": None}
        audit = {"all_claims_supported": True, "claims": [
            {"claim": "2026-10-12에 공개됐고 별 200개", "supported": True, "url": self.readme,
             "quote": '"stars": 200, "created_at": "2026-10-12T08:41:19Z"'}]}
        self.assertTrue(evidence.validate_claim_audit(audit, draft))
        audit["claims"][0]["quote"] = '"stars": 4438'
        self.assertFalse(evidence.validate_claim_audit(audit, draft))

    def test_unsupported_claim_logs_auditor_reason(self):
        audit = {"all_claims_supported": False, "claims": [
            {"claim": "모델 크기는 740M입니다.", "supported": False, "url": self.readme,
             "quote": "The model has 740M parameters.", "reason": "원문은 탈옥 불필요를 말하지 않음"}]}
        evidence.print.reset_mock()
        self.assertFalse(evidence.validate_claim_audit(audit, self.draft()))
        logged = "\n".join(str(c.args[0]) for c in evidence.print.call_args_list)
        self.assertIn("이유: 원문은 탈옥 불필요를 말하지 않음", logged)

    def test_til_prompt_names_readme_url_and_draft_without_it_skips_reviewers(self):
        with mock.patch.object(daily, "enrich_sources", return_value=[self.source()]), \
             mock.patch.object(daily, "_claude", return_value="본문 " + self.readme + "\nTITLE: 제목") as claude:
            daily.generate_draft_til([self.source()])
        self.assertIn(f"README URL({self.readme})을 반드시 인용", claude.call_args.args[0])

        draft = {"title": "제목", "summary": "", "body": "README에 따르면 740M입니다. " + self.repo,
                 "sources": evidence.evidence_sources([self.source()]), "picked": self.source()}
        reviewer = mock.Mock(side_effect=AssertionError("reviewer must not be called"))
        with mock.patch.multiple(daily, generate_draft_til=lambda _s, pick_rank=0: draft,
                                 fact_check_agent=reviewer, MAX_ATTEMPTS=1):
            self.assertIsNone(daily._generate_valid_draft("til", [self.source()], []))
        logged = "\n".join(str(c.args[0]) for c in daily.print.call_args_list)
        self.assertIn("README URL 인용 누락", logged)

    def test_claim_copied_without_backticks_still_matches_draft(self):
        draft = {**self.draft(), "body": "`region_consistent`는 지역 단위 판정입니다. " + self.readme}
        audit = {"all_claims_supported": True, "claims": [
            {"claim": "region_consistent는 지역 단위 판정입니다", "supported": True,
             "url": self.readme, "quote": "The model has 740M parameters."}]}
        self.assertTrue(evidence.validate_claim_audit(audit, draft))
        audit["claims"][0]["claim"] = "region_consistent는 건물 단위 검증입니다"
        self.assertFalse(evidence.validate_claim_audit(audit, draft))

    def test_local_commit_document_includes_changed_files(self):
        sha = "30cd385f514e9bf4a517880df777331d2d160a3a"
        commit = {"title": "feat: updater", "body": "Add signed update storage.", "sha": sha, "url": "",
                  "files_changed": " src/update/capacitorStorage.ts |  55 ++++++\n src/update/storage.ts | 40 ++++"}
        draft = {"title": "개발기", "summary": "", "body": "저장소 계층을 두 파일로 나눴다.",
                 "sources": [commit], "picked": commit}
        audit = {"all_claims_supported": True, "claims": [
            {"claim": "저장소 계층을 두 파일로 나눴다", "supported": True, "url": "local:" + sha,
             "quote": "src/update/capacitorStorage.ts | 55 ++++++ src/update/storage.ts"}]}
        self.assertTrue(evidence.validate_claim_audit(audit, draft))

    def test_readme_markdown_is_compared_as_rendered_text(self):
        doc = '**Since v2.0 there is an Android version** (community port); see [HarmonyOS](#harmonyos).'
        self.assertTrue(evidence.quote_in_document(
            "Since v2.0 there is an Android version (community port); see HarmonyOS.", doc))
        self.assertTrue(evidence.quote_in_document("**Since v2.0 there is an Android version**", doc))
        self.assertFalse(evidence.quote_in_document("Since v2.0 there is an iOS version", doc))

    def test_html_link_before_hyphenated_suffix(self):
        # 2026-12-01 news: "<a>Elm</a>-inspired" was extracted as "Elm\n-inspired".
        doc = ('I started designing the language in 2018 with a goal of making an Elm\n'
               '-inspired experience for “the long tail of use cases.” Back then, Elm was focused')
        quote = ('I started designing the language in 2018 with a goal of making an '
                 'Elm-inspired experience for "the long tail of use cases."')
        self.assertTrue(evidence.quote_in_document(quote, doc))
        self.assertFalse(evidence.quote_in_document(quote.replace("2018", "2019"), doc))

    def test_inline_code_after_opening_parenthesis(self):
        # 2026-12-01 news: "core (<code>scsi_cdl_enable()</code>)" was extracted with a space.
        doc = "CVE-2026-98232 is a stack out-of-bounds bug in the Linux SCSI core (\nscsi_cdl_enable()\n). It is"
        quote = "CVE-2026-98232 is a stack out-of-bounds bug in the Linux SCSI core (scsi_cdl_enable())."
        self.assertTrue(evidence.quote_in_document(quote, doc))
        self.assertFalse(evidence.quote_in_document(quote.replace("SCSI", "NVMe"), doc))

    def test_superscript_quoted_with_caret(self):
        # 2026-12-01 news: "2<sup>1000</sup>" was extracted as "2\n1000".
        doc = "To give a sense of scale, even (say) 2\n1000\nquantum operations would be far below its cost"
        self.assertTrue(evidence.quote_in_document("even (say) 2^1000 quantum operations would be far below", doc))
        self.assertFalse(evidence.quote_in_document("even (say) 2^100 quantum operations would be far below", doc))

    def test_readme_table_with_inline_html_and_row_breaks(self):
        # 2026-12-02 Radar: xcl README table cells carry "&nbsp;" and "<br><sub>", and the quote
        # spans two rows ("– | Unicorn" vs "– |\n| **Unicorn").
        doc = (
            "| **Minecraft Preview**<br><sub>`Microsoft.MinecraftBeta` 1.18</sub> | ✅&nbsp;playable | fully playable | – |\n"
            "| **Unicorn Overlord**<br><sub>`SEGA` 1.0</sub> | ✅&nbsp;playable | fully playable | – |\n"
            "| **Fortnite**<br><sub>`436609B6.FortniteClient` 2.0</sub> | ✅&nbsp;works | works fully, as far as the game allows without its online services |\n"
        )
        quote = ("Minecraft Preview ... ✅ playable | fully playable | – | Unicorn Overlord ... fully playable"
                 " | – | Fortnite ... works fully, as far as the game allows without it")
        self.assertTrue(evidence.quote_in_document(quote, doc))
        self.assertFalse(evidence.quote_in_document(quote.replace("Unicorn Overlord", "Halo Infinite"), doc))
        self.assertTrue(evidence.quote_in_document("Fortnite | ✅ works | works fully", doc.replace("<br><sub>`436609B6.FortniteClient` 2.0</sub>", "")))
        self.assertFalse(evidence.quote_in_document("Fortnite | ✅ playable | works fully", doc))
        # Plain comparisons are not tags and stay.
        self.assertTrue(evidence.quote_in_document("if a < b > c then", "if a < b > c then"))

    def test_code_check_rejection_saves_draft_outside_work_tree(self):
        draft = {"title": "t", "summary": "s", "body": "no links here",
                 "sources": [{"url": "https://github.com/o/r", "title": "o/r"}]}
        with mock.patch.object(daily, "generate_draft_github_radar", return_value=draft), \
             mock.patch.object(daily, "fact_check_agent") as fact:
            self.assertIsNone(daily._generate_valid_draft("github_radar", [], []))
        fact.assert_not_called()
        saved = sorted((Path(_usage_dir.name) / "daily-post-rejected").glob("*-github_radar.json"))
        self.assertEqual(len(saved), daily.MAX_ATTEMPTS)
        record = json.loads(saved[-1].read_text(encoding="utf-8"))
        self.assertEqual(record["problem"], "본문 출처 인용 누락")
        self.assertEqual(record["draft"]["body"], "no links here")

    def test_utf8_page_without_charset_header(self):
        body = "<p>Linux kernel · SCSI ’quoted’</p>".encode("utf-8")

        class Response:
            is_redirect = False
            headers = {"Content-Type": "text/html"}
            encoding = "ISO-8859-1"  # what requests assumes for text/* without a charset

            def __enter__(self):
                return self

            def __exit__(self, *exc):
                return False

            def raise_for_status(self):
                pass

            def iter_content(self, size):
                yield body

        with mock.patch.object(evidence, "_public_url"), \
                mock.patch.object(evidence.requests, "get", return_value=Response()):
            text = evidence._article("https://example.com/")
        self.assertIn("Linux kernel · SCSI ’quoted’", text)

    def test_elided_quote_after_sentence_end_blockquote_and_bare_link_brackets(self):
        # 2026-11-07 Radar: both excerpts were literal README text but failed to match.
        doc = ("> [!IMPORTANT]\n> Research prototype for reference only, not an official product. More.\n>\n"
               "> > We have adapted it for publication, so it is not identical.\n\n"
               "dsh is a coding agent, packaged as a bundle for [DeepSeek Harness](https://x.dev). "
               "It listens to GitHub and, optionally, Feishu.")
        self.assertTrue(evidence.quote_in_document(
            "Research prototype for reference only, not an official product. ... "
            "We have adapted it for publication, so it is not identical", doc))
        self.assertTrue(evidence.quote_in_document(
            "packaged as a bundle for [DeepSeek Harness]... It listens to GitHub and, optionally, Feish", doc))
        self.assertFalse(evidence.quote_in_document(
            "Research prototype for reference only, not an official product. ... "
            "We have adapted it for publication, so it is identical", doc))

    def test_readme_text_can_be_cited_via_repository_url(self):
        draft = {**self.draft(), "body": "모델 크기는 740M입니다. " + self.repo}
        audit = {"all_claims_supported": True, "claims": [
            {"claim": "모델 크기는 740M입니다.", "supported": True, "url": self.repo,
             "quote": "The model has 740M parameters."}]}
        self.assertTrue(evidence.validate_claim_audit(audit, draft))
        audit["claims"][0]["quote"] = "The model has 7B parameters."
        self.assertFalse(evidence.validate_claim_audit(audit, draft))

    def test_metadata_fields_elided_out_of_json_order(self):
        doc = json.dumps({"title": "a/b", "stars": 31500, "language": "Java",
                          "created_at": "2026-10-17T08:12:35Z", "license": "NOASSERTION"})
        quote = 'language": "Java", ... created_at": "2026-10-17T08:12:35Z" ... stars": 31500 ... license": "NOASSERTION"'
        self.assertTrue(evidence.quote_in_document(quote, doc))
        self.assertFalse(evidence.quote_in_document(quote.replace("31500", "3150"), doc))

    def test_separately_quoted_metadata_fields_match_whole_fields_only(self):
        doc = json.dumps({"title": "a/b", "language": "C", "stars": 4438, "forks": 1226,
                          "description": "CSS tool"})
        self.assertTrue(evidence.quote_in_document("language: C, forks: 1226", doc))
        self.assertTrue(evidence.quote_in_document('"language": "C", "forks": 1226', doc))
        self.assertFalse(evidence.quote_in_document("language: CSS, forks: 1226", doc))
        self.assertFalse(evidence.quote_in_document("language: C, forks: 122", doc))
        self.assertFalse(evidence.quote_in_document("language: C, license: MIT", doc))

    def test_rejected_claims_are_collected_for_revision(self):
        problems = []
        audit = {"all_claims_supported": False, "claims": [
            {"claim": "모델 크기는 740M입니다.", "supported": False, "reason": "원문과 다름"}]}
        self.assertFalse(evidence.validate_claim_audit(audit, self.draft(), problems))
        self.assertEqual(problems, [{"claim": "모델 크기는 740M입니다.", "reason": "원문과 다름"}])
        problems = []
        audit = self.audit()
        audit["claims"][0]["quote"] = "The model has 7B parameters."
        self.assertFalse(evidence.validate_claim_audit(audit, self.draft(), problems))
        self.assertEqual(problems, [{"claim": "모델 크기는 740M입니다.", "reason": "원문에 없는 발췌",
                                     "audit_format": "원문에 없는 발췌"}])

    def test_every_failing_claim_is_collected_not_just_the_first(self):
        # 2026-12-02: only the first failure was reported, so each revision met the next one.
        draft = self.draft()
        draft["body"] = "모델 크기는 740M입니다. 라이선스는 MIT입니다. " + self.readme
        audit = self.audit()
        audit["claims"][0]["quote"] = "The model has 7B parameters."
        audit["claims"].append({"claim": "라이선스는 MIT입니다.", "supported": False, "reason": "원문에 없음",
                                "url": self.readme, "quote": "The model has 740M parameters."})
        problems = []
        self.assertFalse(evidence.validate_claim_audit(audit, draft, problems))
        self.assertEqual([p["claim"] for p in problems], ["모델 크기는 740M입니다.", "라이선스는 MIT입니다."])
        self.assertEqual([bool(p.get("audit_format")) for p in problems], [True, False])

    def test_bad_quotes_are_collected_even_when_auditor_reports_unsupported(self):
        # Codex review: with all_claims_supported=false (the usual shape) the other claims' quotes
        # were not checked, so the next problem surfaced only after the single revision.
        draft = self.draft()
        draft["body"] = "모델 크기는 740M입니다. 라이선스는 MIT입니다. " + self.readme
        audit = self.audit()
        audit["all_claims_supported"] = False
        audit["claims"][0]["quote"] = "The model has 7B parameters."
        audit["claims"].append({"claim": "라이선스는 MIT입니다.", "supported": False, "reason": "원문에 없음"})
        problems = []
        self.assertFalse(evidence.validate_claim_audit(audit, draft, problems))
        self.assertEqual(sorted(p["claim"] for p in problems), ["라이선스는 MIT입니다.", "모델 크기는 740M입니다."])
        self.assertEqual([p["claim"] for p in problems if p.get("audit_format")], ["모델 크기는 740M입니다."])

    def test_reaudit_must_cover_required_claims(self):
        draft = self.draft()
        draft["body"] = "모델 크기는 740M입니다. 라이선스는 MIT입니다. " + self.readme
        required = ["모델 크기는 740M입니다."]
        # Omitting the previously failed sentence fails, even if every returned claim passes.
        other = {"all_claims_supported": True, "claims": [
            {"claim": "라이선스는 MIT입니다.", "supported": True, "url": self.readme,
             "quote": "The model has 740M parameters."}]}
        problems = []
        self.assertFalse(evidence.validate_claim_audit(other, draft, problems, required_claims=required))
        self.assertEqual(problems[-1]["claim"], "모델 크기는 740M입니다.")
        self.assertTrue(evidence.validate_claim_audit(self.audit(), draft, [], required_claims=required))

        def audit_with(*claims):
            base = self.audit()["claims"][0]
            return {"all_claims_supported": True, "claims": [dict(base, claim=c) for c in claims]}

        # A sentence split into parts of at least 12 characters that cover every character passes.
        draft["body"] = "모델 크기는 740M입니다 > 라이선스는 MIT입니다. " + self.readme
        whole = ["모델 크기는 740M입니다 > 라이선스는 MIT입니다."]
        self.assertTrue(evidence.validate_claim_audit(
            audit_with("모델 크기는 740M입니다 >", "라이선스는 MIT입니다."), draft, [], required_claims=whole))
        # Dropping an operator (the relation itself) or using short fragments fails (Codex review).
        self.assertFalse(evidence.validate_claim_audit(
            audit_with("모델 크기는 740M입니다", "라이선스는 MIT입니다."), draft, [], required_claims=whole))
        self.assertFalse(evidence.validate_claim_audit(
            audit_with("모델 크기는", "740M입니다 >", "라이선스는 MIT입니다."), draft, [], required_claims=whole))
        self.assertFalse(evidence.validate_claim_audit(
            audit_with("모델 크기는 740M입니다 >"), draft, [], required_claims=whole))

    def test_html_normalization_keeps_code_generics_escaped_tags_and_autolinks(self):
        doc = "API returns `Result<T>` objects. Use &lt;br&gt; literally. See <https://example.com/x> now"
        self.assertFalse(evidence.quote_in_document("API returns Result objects.", doc))
        self.assertTrue(evidence.quote_in_document("API returns Result<T> objects.", doc))
        self.assertFalse(evidence.quote_in_document("Use literally.", doc))
        self.assertTrue(evidence.quote_in_document("Use &lt;br&gt; literally.", doc))
        # The quote is normalized the same way, so a rendered "<br>" in the quote is dropped and
        # fails closed (rejected, never a false match).
        self.assertFalse(evidence.quote_in_document("Use <br> literally.", doc))
        # One-letter generics are not tags (Codex review: "Result<S>" was stripped).
        for generic in ("S", "s", "A", "b", "P", "Br"):
            doc = f"API returns Result<{generic}> objects."
            self.assertFalse(evidence.quote_in_document("API returns Result objects.", doc), generic)
        self.assertFalse(evidence.quote_in_document(
            "type R = Result objects </s>", "type R = Result<s> objects </s>"))
        self.assertFalse(evidence.quote_in_document("type T< extends string>", "type T<s extends string>"))
        self.assertFalse(evidence.quote_in_document("type T extends string>", "type T<s extends string>"))
        # Real README HTML is still read as rendered text.
        html_doc = 'Run <code>make</code> then see <a href="x">the docs</a> and <b>bold</b>.'
        self.assertTrue(evidence.quote_in_document("Run make then see the docs and bold.", html_doc))
        self.assertFalse(evidence.quote_in_document("See now", doc))

    def test_empty_cell_inside_a_row_is_kept(self):
        doc = "| Tool | Linux ✅ | | Windows 참고 |\n| Next | row |"
        self.assertFalse(evidence.quote_in_document("Linux ✅ | Windows 참고", doc))
        self.assertTrue(evidence.quote_in_document("Linux ✅ | | Windows 참고 | Next | row", doc))

    def test_whole_markdown_table_row_quote_matches(self):
        # The audit prompt now asks for a whole table row copied verbatim (2026-12-02 llm.asm README).
        row = ("| [`01`](01-qwen3-inference/) | [`01-qwen3-inference/`](01-qwen3-inference/) · `Qwen3-0.6B` static ELF"
               " | **15.1 KB** (`15,064 B`) | Pure x86-64 NASM | `126.8 tok/s` (40T), `+18%..+36%` vs `llama.cpp` CPU |")
        doc = "| # | Project | Size | Language | Result |\n|---|---|---|---|---|\n" + row + "\n| [`02`](02-os/) | OS |"
        self.assertTrue(evidence.quote_in_document(row, doc))
        self.assertFalse(evidence.quote_in_document(row.replace("15.1 KB", "51.1 KB"), doc))

    def test_quote_failure_logs_cited_url_and_quote(self):
        audit = self.audit()
        audit["claims"][0]["quote"] = "The model has 7B parameters."
        evidence.print.reset_mock()
        self.assertFalse(evidence.validate_claim_audit(audit, self.draft()))
        logged = "\n".join(str(c.args[0]) for c in evidence.print.call_args_list)
        self.assertIn("원문에 없는 발췌", logged)
        self.assertIn("인용 URL: " + self.readme, logged)
        self.assertIn("7B parameters", logged)

    def test_unfetched_source_may_be_linked_by_headline(self):
        source = self.failed_news()
        draft = {"title": "오늘의 소식", "summary": "",
                 "body": "Oregon waterfall for sale 기사는 원문을 확인하지 못해 제목만 소개합니다. " + source["url"],
                 "sources": [source], "picked": None}
        audit = {"all_claims_supported": True, "claims": [
            {"claim": "Oregon waterfall for sale", "supported": True,
             "url": source["url"], "quote": "Oregon waterfall for sale"}]}
        self.assertTrue(evidence.validate_claim_audit(audit, draft))

    def test_unfetched_source_content_cannot_be_claimed(self):
        source = self.failed_news()
        draft = {"title": "오늘의 소식", "summary": "",
                 "body": "의원들이 주 정부의 폭포 매입을 원합니다. " + source["url"],
                 "sources": [source], "picked": None}
        audit = {"all_claims_supported": True, "claims": [
            {"claim": "의원들이 주 정부의 폭포 매입을 원합니다.", "supported": True,
             "url": source["url"], "quote": "Lawmakers want the state to buy the waterfall."}]}
        self.assertFalse(evidence.validate_claim_audit(audit, draft))

    def test_news_prompt_leaves_out_unfetched_sources(self):
        ok = [{"title": f"ok {i}", "url": f"https://example.com/{i}", "score": 10 + i,
               "evidence": [{"url": f"https://example.com/{i}", "kind": "original_article", "text": "body"}]}
              for i in range(3)]
        failed = {**self.failed_news(), "hn_discussion": "https://news.ycombinator.com/item?id=1"}
        by_url = {s["url"]: s for s in ok + [failed]}
        with mock.patch.object(daily, "enrich_sources", side_effect=lambda src, **kw: [by_url[src[0]["url"]]]), \
             mock.patch.object(daily, "_claude", return_value="본문\nTITLE: 제목") as claude:
            draft = daily.generate_draft_news([self.failed_news()] + ok)
        prompt = claude.call_args.args[0]
        self.assertNotIn("Oregon waterfall", prompt)
        self.assertNotIn("Lawmakers want", prompt)
        self.assertNotIn(self.failed_news()["url"], [s["url"] for s in draft["sources"]])

    def test_elided_and_typographic_quotes_match_in_order(self):
        doc = "We strongly recommend that you roll all variables.\nDon’t use async/.await in\nChrome\n. " \
              "The sdist leaves out the cook folder entirely."
        self.assertTrue(evidence.quote_in_document("Don't use async/.await in Chrome.", doc))
        self.assertTrue(evidence.quote_in_document("leaves out the `cook` folder", doc))
        self.assertTrue(evidence.quote_in_document(
            "We strongly recommend that you roll ... leaves out the cook folder", doc))
        self.assertTrue(evidence.quote_in_document(
            "We strongly recommend that you roll … leaves out the cook folder", doc))

    def test_elided_quote_accepts_any_order_but_rejects_short_or_invented_parts(self):
        doc = "We strongly recommend that you roll all variables. The sdist leaves out the cook folder."
        # README bullets were quoted out of order (2026-10-25 Radar); each part is still literal.
        self.assertTrue(evidence.quote_in_document(
            "leaves out the cook folder ... We strongly recommend that", doc))
        self.assertFalse(evidence.quote_in_document("We ... folder", doc))
        self.assertFalse(evidence.quote_in_document(
            "We strongly recommend that you roll ... deletes every secret it finds", doc))
        self.assertFalse(evidence.quote_in_document("...", doc))

    def test_audit_json_wrapped_in_prose_or_fence_is_parsed(self):
        wrapped = "다음은 감사 결과입니다.\n```json\n" + json.dumps(self.audit()) + "\n```"
        self.assertEqual(daily._parse_json_object(wrapped), self.audit())
        with self.assertRaises(ValueError):
            daily._parse_json_object("감사 결과 없음")

    def test_til_researches_only_picked_subject_and_shares_original(self):
        unused = {**self.source(), "title": "unused/other", "url": "https://github.com/unused/other",
                  "description": "Shorter description still long enough"}
        with mock.patch.object(daily, "enrich_sources", return_value=[self.source()]) as enrich, \
             mock.patch.object(daily, "_claude", return_value="본문 " + self.readme + "\nTITLE: 제목") as claude:
            draft = daily.generate_draft_til([self.source(), unused])
        self.assertEqual(len(enrich.call_args.args[0]), 1)
        self.assertIn(self.text, claude.call_args.args[0])
        self.assertNotIn("unused/other", claude.call_args.args[0])
        self.assertIn(self.readme, {s["url"] for s in draft["sources"]})

    def test_valid_literal_grounding_passes(self):
        self.assertTrue(evidence.validate_claim_audit(self.audit(), self.draft()))

    def test_unsupported_claim_is_rejected(self):
        audit = self.audit()
        audit["all_claims_supported"] = False
        self.assertFalse(evidence.validate_claim_audit(audit, self.draft()))
        audit = self.audit()
        audit["claims"][0]["supported"] = False
        self.assertFalse(evidence.validate_claim_audit(audit, self.draft()))

    def test_fabricated_quote_url_or_claim_is_rejected(self):
        for key, value in [("quote", "The model has 7B parameters."),
                           ("url", "https://example.com/not-fetched"),
                           ("claim", "초안에 없는 주장")]:
            audit = self.audit()
            audit["claims"][0][key] = value
            self.assertFalse(evidence.validate_claim_audit(audit, self.draft()), key)

    def test_malformed_or_empty_audit_fails_closed(self):
        for audit in [None, [], {}, {"all_claims_supported": "true", "claims": []},
                      {"all_claims_supported": True, "claims": []}]:
            self.assertFalse(evidence.validate_claim_audit(audit, self.draft()))

    def test_fact_checker_requires_grounding_after_checklist_pass(self):
        checklist = "팩트: PASS\n최신성: PASS\n공식출처: PASS\n중복충돌: PASS\n사유: 없음"
        for audit, expected in [(self.audit(), True), ({"all_claims_supported": False}, False)]:
            with mock.patch.object(daily, "_claude", side_effect=[checklist, json.dumps(audit)]) as claude:
                result = daily.fact_check_agent(self.draft(), [])
            self.assertEqual(result["팩트"], expected)
            self.assertIn(self.text, claude.call_args.args[0])
            self.assertIn("740M 모델을", claude.call_args.args[0])

    def test_wrong_unknown_specs_fail_audit(self):
        draft = self.draft()
        draft["body"] = "파라미터 수와 지원 언어는 확인되지 않습니다. " + self.readme
        checklist = "팩트: PASS\n최신성: PASS\n공식출처: PASS\n중복충돌: PASS"
        with mock.patch.object(daily, "_claude", side_effect=[checklist, json.dumps({
            "all_claims_supported": False, "claims": [{"claim": draft["body"], "supported": False}]})]) as claude:
            result = daily.fact_check_agent(draft, [])
        self.assertFalse(result["팩트"])
        self.assertIn("부정 주장", claude.call_args.args[0])

    def test_invalid_audit_json_blocks_publication(self):
        checklist = "팩트: PASS\n최신성: PASS\n공식출처: PASS\n중복충돌: PASS"
        with mock.patch.object(daily, "_claude", side_effect=[checklist, "not JSON"]):
            self.assertFalse(daily.fact_check_agent(self.draft(), [])["팩트"])

    def test_original_article_text_not_just_metadata_is_retained(self):
        with mock.patch.object(evidence, "_article", return_value="Original verified technical details."):
            [source] = evidence.enrich_sources([{"title": "news", "url": "https://example.com/news"}])
        self.assertEqual(source["evidence"][0]["kind"], "original_article")
        self.assertIn("technical details", source["evidence"][0]["text"])

    def test_private_source_addresses_are_blocked(self):
        for url in ["file:///etc/passwd", "https://user:secret@example.com", "http://127.0.0.1/test"]:
            with mock.patch.object(evidence.socket, "getaddrinfo", return_value=[(2, 1, 6, "", ("127.0.0.1", 80))]):
                with self.assertRaises(ValueError):
                    evidence._public_url(url)

    def test_html_scripts_and_navigation_are_not_evidence(self):
        parser = evidence._ArticleText()
        parser.feed("<nav>menu</nav><script>invented</script><article><p>Actual facts</p></article>")
        self.assertEqual(parser.parts, ["Actual facts"])

    def test_unsupported_claim_cannot_reach_quality_gate(self):
        checklist = "팩트: PASS\n최신성: PASS\n공식출처: PASS\n중복충돌: PASS"
        with mock.patch.object(daily, "generate_draft_til", side_effect=lambda *_a, **_k: self.draft()), \
             mock.patch.object(daily, "_claude", side_effect=[checklist, '{"all_claims_supported": false}'] * 3), \
             mock.patch.object(daily, "quality_check_agent") as quality:
            draft = daily._generate_valid_draft("til", [self.source()], [])
        self.assertIsNone(draft)
        quality.assert_not_called()
        self.assertEqual(daily.MAX_ATTEMPTS, 3)

    def test_unused_subject_does_not_reach_fact_checker(self):
        draft = self.draft()
        draft["sources"].append({"title": "dog", "url": "https://example.com/dog"})
        with mock.patch.object(daily, "generate_draft_news", return_value=draft), \
             mock.patch.object(daily, "fact_check_agent", return_value={
                 "팩트": False, "최신성": True, "공식출처": True, "중복충돌": True}) as fact:
            daily._generate_valid_draft("news", draft["sources"], [])
        self.assertNotIn("dog", {s["title"] for s in fact.call_args.args[0]["sources"]})

    def test_local_commit_remains_a_valid_evidence_source(self):
        source = {"title": "repo: fixed parsing", "body": "Fixed parser failure", "sha": "abc123", "url": ""}
        draft = {"title": "파서 수정", "summary": "", "body": "파서를 수정했다.", "sources": [source]}
        audit = {"all_claims_supported": True, "claims": [{"claim": "파서를 수정했다.", "supported": True,
                 "url": "local:abc123", "quote": "Fixed parser failure"}]}
        self.assertTrue(evidence.validate_claim_audit(audit, draft))

    def test_corrected_post_has_only_two_used_primary_sources(self):
        path = daily.POSTS_DIR / "2026-10-17-til-1792168366.md"
        text = path.read_text(encoding="utf-8")
        body, footer = text.split("**참고한 원본 소스**")
        self.assertEqual(evidence.body_urls(footer), evidence.body_urls(body))
        self.assertEqual(len(evidence.body_urls(footer)), 2)
        self.assertIn("740M", body)
        self.assertIn("100개 이상", body)
        self.assertIn("베타", body)
        self.assertNotIn("openai/math", text)


class SponsorsCaseTests(unittest.TestCase):
    """2026-12-11 news: a correct draft fell on the auditor's copy typo, a wrong "$940" one passed."""

    url = "https://example.com/sponsors-bug"
    article = ("Sponsorship Amount $60.00, Sponsorship Fees $1,000.00, Total $1,060.00. "
               "They paid me $60 instead of $1,000.")
    wrong = "GitHub이 60달러만 지급하고 나머지 940달러를 자기 손에 쥐고 있었다고 합니다."
    right = "영수증에는 수수료 1,000달러가 잡혀 후원자에게 총 1,060달러가 청구됐고 60달러만 지급됐습니다."

    def setUp(self):
        for module in (evidence, daily):
            patcher = mock.patch.object(module, "print", create=True)
            patcher.start()
            self.addCleanup(patcher.stop)

    def draft(self, body):
        source = {"title": "GitHub Sponsors took a $1k fee", "url": self.url,
                  "evidence": [{"url": self.url, "kind": "original_article", "text": self.article}]}
        return {"title": "GitHub Sponsors 정산 오류", "summary": "", "body": body + " " + self.url,
                "sources": [source], "picked": None}

    def claim(self, text, quote="They paid me $60 instead of $1,000."):
        return {"claim": text, "supported": True, "url": self.url, "quote": quote}

    def test_copy_typo_in_claim_still_matches_the_draft(self):
        text = "조직 계정 수수료가 6%인데, 시스템이 후원금과 수수료를 뒤바꿔 처리한 겁니다."
        garbled = text.replace("꿔", "꬀")
        self.assertEqual(evidence.match_in_draft(garbled, "앞 문장. " + text),
                         evidence._normalize_text(text))
        audit = {"all_claims_supported": True, "claims": [self.claim(garbled)]}
        self.assertTrue(evidence.validate_claim_audit(audit, self.draft(text)))

    def test_claims_that_differ_more_or_are_short_still_fail(self):
        text = "조직 계정 수수료가 6%인데, 시스템이 후원금과 수수료를 뒤바꿔 처리한 겁니다."
        self.assertIsNone(evidence.match_in_draft(text.replace("수수료", "수익금"), text))
        self.assertIsNone(evidence.match_in_draft("60달러 지급됨", "61달러 지급됨"))

    def test_number_missing_from_sources_is_listed(self):
        found = evidence.unsourced_number_sentences(self.draft(self.right + " " + self.wrong))
        self.assertEqual(found, [{"sentence": self.wrong, "numbers": ["940"]}])

    def test_uncovered_computed_number_fails_the_audit(self):
        draft = self.draft(self.wrong)
        numbers = evidence.unsourced_number_sentences(draft)
        # The auditor skipped the sentence as an inference: only the title was checked.
        audit = {"all_claims_supported": True, "claims": [
            self.claim("GitHub Sponsors 정산 오류", "They paid me $60 instead of $1,000.")]}
        problems = []
        self.assertFalse(evidence.validate_claim_audit(audit, draft, problems, number_sentences=numbers))
        self.assertEqual(problems[-1]["audit_format"], "숫자 미확인")
        # Checked explicitly (and judged supported) it passes the code check.
        audit["claims"].append(self.claim("나머지 940달러를 자기 손에 쥐고 있었다고"))
        self.assertTrue(evidence.validate_claim_audit(audit, draft, number_sentences=numbers))

    def test_numbers_in_links_rounded_values_and_single_digits_are_not_listed(self):
        source_draft = self.draft("https://example.com/2026/12/940 링크와 3가지 소식.")
        self.assertEqual(evidence.unsourced_number_sentences(source_draft), [])
        source_draft["sources"][0]["stars_per_day"] = 2900.6
        source_draft["body"] = "하루 약 2,900개, 반올림하면 2,901개입니다."
        self.assertEqual(evidence.unsourced_number_sentences(source_draft), [])

    def test_audit_prompt_names_the_sentence_and_keeps_the_audit(self):
        draft = self.draft(self.wrong)
        checklist = {"팩트": True, "최신성": True, "공식출처": True, "중복충돌": True}
        audit = {"all_claims_supported": True, "claims": [self.claim("GitHub Sponsors 정산 오류")]}
        with mock.patch.object(daily, "_claude", return_value=json.dumps(audit)) as claude:
            result = daily.fact_check_agent(draft, [], checklist=checklist)
        self.assertIn(f"- {self.wrong} (원문에 없는 숫자: 940)", claude.call_args.args[0])
        self.assertFalse(result["팩트"])
        self.assertEqual(result["_audit"], audit)
        self.assertNotIn("_audit", daily._brief(result))

    def test_accusing_slang_in_title_or_heading_fails_code_check(self):
        draft = self.draft("## 기부금을 수수료로 먹다\n\n" + self.right)
        draft["title"] = "GitHub 기부금 먹튀 버그 외 4가지"
        self.assertEqual(daily.find_accusing_slang(draft), ["금을 수수료로 먹다", "먹튀"])
        self.assertIn("고의를 단정하는 속어", daily._code_check_problem(draft, "news"))
        draft["title"] = "GitHub Sponsors 정산 오류 외 4가지"
        draft["body"] = "## 일회성 후원금 정산 오류\n\n원문은 '먹튀'라는 표현을 쓰지 않습니다. " + self.url
        self.assertEqual(daily.find_accusing_slang(draft), [])


if __name__ == "__main__":
    unittest.main()

