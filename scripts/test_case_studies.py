"""Regression checks for case-study routes, evidence and card connections."""
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
SLUGS = ("ai-dispatcher", "nulveriq", "bizradar", "yourpick", "kids-yeyak")


def read(relative):
    return (ROOT / relative).read_text(encoding="utf-8")


class CaseStudyContracts(unittest.TestCase):
    def test_exact_case_study_routes_and_order(self):
        data = read("_data/featured_projects.yml")
        urls = re.findall(r'(?m)^  case_study_url: "(/projects/[^"]+/)"$', data)
        self.assertEqual(urls, [f"/projects/{slug}/" for slug in SLUGS])
        pages = sorted(p.stem for p in (ROOT / "_pages/projects").glob("*.md"))
        self.assertEqual(pages, sorted(SLUGS))
        self.assertEqual(len(re.findall(r'(?m)^- name: ', data)), 10)
        self.assertNotIn("github.com/bsjuuny/monggeul-play", data)
        self.assertIn('project.case_study_url | relative_url', read("_includes/featured-project-card.html"))

    def test_page_identity_sections_and_pinned_evidence(self):
        for slug in SLUGS:
            with self.subTest(slug=slug):
                content = read(f"_pages/projects/{slug}.md")
                self.assertIn(f"permalink: /projects/{slug}/", content)
                self.assertIn("layout: project-case", content)
                self.assertIn(f"project_repo: https://github.com/bsjuuny/{slug}", content)
                sha = re.search(r"(?m)^project_commit: ([0-9a-f]{40})$", content).group(1)
                for anchor in ("problem", "solution", "decisions", "evidence", "limitations", "english"):
                    self.assertEqual(content.count("{: #" + anchor + "}"), 1)
                self.assertIn("{% include case-study-flow.html %}", content)
                self.assertGreaterEqual(content.count(f"https://github.com/bsjuuny/{slug}/blob/{sha}/"), 3)
                self.assertEqual(content.count("\n- title: "), 4)

    def test_layout_and_preserved_navigation(self):
        card = read("_includes/featured-project-card.html")
        self.assertIn('if include.project.repo', card)
        self.assertIn('if include.project.product', card)
        self.assertIn('if include.project.notes', card)
        projects = read("_pages/projects.md")
        for anchor in ("featured-projects", "more-projects", "live-projects", "open-source-tools", "selected-client-work"):
            self.assertIn('href="#' + anchor + '"', projects)
        self.assertIn("project.case_study_url | absolute_url", read("llms.txt"))
        layout = read("_layouts/project-case.html")
        self.assertIn("{{ content }}", layout)
        self.assertIn("page.project_commit", layout)
        self.assertIn("제품 테스트 재실행", layout)


if __name__ == "__main__":
    unittest.main()
