"""Brand-facing source contracts; no network or publishing required."""
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
TITLE = "Senior Software Engineer & Independent AI Product Builder"


def source(name):
    return (ROOT / name).read_text(encoding="utf-8")


class BrandingContracts(unittest.TestCase):
    def test_identity_is_consistent(self):
        config = source("_config.yml")
        for key in ("bio", "job_title"):
            self.assertIn(f'{key}: "{TITLE}"', config)
        self.assertIn(f'title: "{TITLE}"', source("author.yml"))
        for path in ("index.html", "_pages/about.md", "llms.txt", "_includes/head/custom.html"):
            self.assertIn("site.author.job_title", source(path))
        self.assertIn('title: "David Baek Dev Notes"', config)

    def test_featured_data_and_privacy(self):
        data = source("_data/featured_projects.yml")
        names = re.findall(r'^- name: "([^"]+)"$', data, re.M)
        self.assertEqual(len(names), 10)
        self.assertEqual(len(set(names)), len(names))
        for name in ("AI Dispatcher", "Kids-Yeyak", "YourPick", "NULVERIQ",
                     "몽글놀이 (Monggeul Play)", "BizRadar", "Today Signal", "TRACE Explorer",
                     "Subway Driving Sim", "Jongno Mini"):
            self.assertIn(name, names)
        self.assertNotIn("github.com/bsjuuny/monggeul-play", data)
        self.assertIn("독립 보안 감사나 상용 환경 검증을 마친 제품은 아닙니다", data)
        for path in ("index.html", "_pages/projects.md"):
            self.assertIn("site.data.featured_projects", source(path))
            self.assertIn("featured-project-card.html", source(path))

    def test_routes_and_disclosure(self):
        config = source("_config.yml")
        for setting in ('url: "https://bsjuuny.github.io"', 'baseurl: "/techblog"',
                        "permalink: /:categories/:title/", "google_site_verification:", "naver_site_verification:"):
            self.assertIn(setting, config)
        for path, route in (("index.html", "/"), ("_pages/about.md", "/about/"),
                            ("_pages/projects.md", "/projects/"), ("_pages/blog.md", "/blog/"),
                            ("llms.txt", "/llms.txt")):
            self.assertRegex(source(path), rf"(?m)^permalink: {re.escape(route)}$")
        self.assertIn("사람의 사전 검토 없이", source("_pages/blog.md"))
        self.assertIn("사람의 사전 검토 없이", source("llms.txt"))


if __name__ == "__main__":
    unittest.main()
