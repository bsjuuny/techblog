"""발행 전 안전 검사 (네트워크·LLM 없음).

본문은 사람 확인 없이 공개되므로, 글을 고쳐 주지 않고 위험한 것이 있으면 그 글을 발행하지 않는다.
마크다운 해석 차이로 새는 것을 막으려고 사이트와 같은 kramdown(GFM)으로 렌더링한 HTML을
허용 목록으로 검사한다. 렌더러를 쓸 수 없으면 발행하지 않는다.
"""
from __future__ import annotations

import atexit
import html
import json
import os
import re
import shutil
import subprocess
import threading
from typing import Iterable
from urllib.parse import urlsplit

_NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)
_SECRET_ENV_RE = re.compile(r"KEY|TOKEN|SECRET|PASSWORD|PASSWD|CREDENTIAL", re.IGNORECASE)


class RendererUnavailable(RuntimeError):
    """kramdown으로 렌더링할 수 없어 본문을 검사하지 못했다."""


def env_without_secrets() -> dict[str, str]:
    """비밀값이 필요 없는 자식 프로세스(시험·렌더러)에 넘길 환경."""
    return {k: v for k, v in os.environ.items() if not _SECRET_ENV_RE.search(k)}


# ── 렌더링 ─────────────────────────────────────────────────────────────

# 한 줄에 요청 하나(JSON 배열), 한 줄에 응답 하나. ruby 기동이 수 초라 프로세스를 재사용한다.
_RUBY = """
require 'json'; require 'kramdown'; require 'kramdown-parser-gfm'; require 'liquid'
# liquid.rb 는 태그를 파일 검색으로 불러온다. 검색이 비는 환경에서도 raw 가 등록되게 직접 부른다.
require 'liquid/tags/raw'
STDIN.binmode; STDOUT.sync = true
while (line = STDIN.gets)
  req = JSON.parse(line.force_encoding('UTF-8'))
  out = req['docs'].map do |t|
    begin
      # Jekyll 과 같은 순서: Liquid 먼저, 그 다음 kramdown.
      text = req['liquid'] ? Liquid::Template.parse(t).render : t
      { 'text' => text, 'html' => Kramdown::Document.new(text, input: 'GFM', hard_wrap: false,
        syntax_highlighter: nil).to_html }
    rescue StandardError, SystemStackError => e
      { 'error' => e.class.name }
    end
  end
  puts JSON.generate(out, ascii_only: true)
end
"""
RENDER_TIMEOUT = 60
_worker: subprocess.Popen | None = None
_lock = threading.Lock()


def _start() -> subprocess.Popen:
    global _worker
    if _worker is None or _worker.poll() is not None:
        ruby = os.getenv("TECHBLOG_RUBY") or shutil.which("ruby")
        if not ruby:
            raise RendererUnavailable("ruby 실행 파일을 찾지 못함")
        _worker = subprocess.Popen([ruby, "-W0", "-e", _RUBY], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                   stderr=subprocess.DEVNULL, env=env_without_secrets(), creationflags=_NO_WINDOW)
    return _worker


def _stop() -> None:
    global _worker
    if _worker is not None:
        _worker.kill()
        _worker.communicate()
        _worker = None


atexit.register(_stop)


def _process(texts: list[str], *, liquid: bool) -> list[dict[str, str]]:
    """문서마다 {"text": Liquid 결과, "html": kramdown 결과} 또는 {"error": 예외 이름}."""
    with _lock:
        try:
            worker = _start()
            timer = threading.Timer(RENDER_TIMEOUT, worker.kill)
            timer.start()
            try:
                worker.stdin.write((json.dumps({"docs": texts, "liquid": liquid}) + "\n").encode("ascii"))
                worker.stdin.flush()
                line = worker.stdout.readline()
            finally:
                timer.cancel()
            out = json.loads(line)
        except (OSError, ValueError) as e:
            _stop()
            raise RendererUnavailable(f"kramdown 실행 실패: {type(e).__name__}") from e
    return out


def render(texts: list[str]) -> list[str]:
    """kramdown HTML. 렌더러가 쓸 수 있는지 점검할 때도 쓴다."""
    return [d.get("html", "") for d in _process(texts, liquid=False)]


# ── 렌더링 결과 검사 ───────────────────────────────────────────────────

_ALLOWED = {
    "p": set(), "h1": {"id"}, "h2": {"id"}, "h3": {"id"}, "h4": {"id"}, "h5": {"id"}, "h6": {"id"},
    "ul": set(), "ol": {"start"}, "li": {"id", "role"}, "dl": set(), "dt": set(), "dd": set(), "abbr": {"title"}, "blockquote": set(), "pre": set(), "code": set(),
    "em": set(), "strong": set(), "del": set(), "br": set(), "hr": set(),
    "a": {"href", "title", "rel", "role"}, "sup": {"id", "role"},
    "div": {"role"},  # kramdown footnotes
    "table": set(), "thead": set(), "tbody": set(), "tfoot": set(), "tr": set(),
    "th": {"style"}, "td": {"style"}, "input": {"type", "disabled", "checked"},
}
_CLASS_RE = re.compile(r"language-[^\s\"'<>]*|notice--(?:warning|info|primary)|task-list(?:-item(?:-checkbox)?)?"
                       r"|footnotes?|reversefootnote")
_TAG_RE = re.compile(r"<(/?)([a-z][a-z0-9]*)((?:\s+[a-z][a-z-]*=\"[^\"<>]*\")*)\s*/?>")
_ATTR_RE = re.compile(r"([a-z][a-z-]*)=\"([^\"<>]*)\"")


def _link_problem(href: str, allowed: set[str] | None) -> str:
    if href.startswith("#"):
        return ""
    try:
        parsed = urlsplit(href)
    except ValueError:
        return f"해석할 수 없는 링크: {href[:80]!r}"
    if parsed.scheme not in ("http", "https") or not parsed.netloc or not href.startswith(parsed.scheme + "://"):
        return f"http/https 가 아닌 링크: {href[:80]!r}"
    if allowed is not None and href.rstrip("/.,") not in allowed:
        return f"수집한 출처에 없는 링크: {href[:80]!r}"
    return ""


def html_problem(rendered: str, allowed_urls: Iterable[str] | None) -> str:
    """kramdown 출력에서 허용하지 않는 것. 본문의 글자 `<`는 모두 &lt; 로 나오므로,
    남은 `<`는 전부 허용 목록의 태그 모양이어야 한다. allowed_urls=None 이면 스킴만 본다."""
    allowed = None if allowed_urls is None else {u.rstrip("/.,") for u in allowed_urls}
    pos = rendered.find("<")
    while pos >= 0:
        m = _TAG_RE.match(rendered, pos)
        if not m or m.group(2) not in _ALLOWED:
            return f"허용하지 않는 HTML: {rendered[pos:pos + 40]!r}"
        tag = m.group(2)
        for name, value in _ATTR_RE.findall(m.group(3)):
            value = html.unescape(value)
            if name == "class":
                if not all(_CLASS_RE.fullmatch(c) for c in value.split()):
                    return f"허용하지 않는 class: {value[:40]!r}"
                continue
            if name not in _ALLOWED[tag]:
                return f"허용하지 않는 속성: <{tag} {name}>"
            if name == "href":
                problem = _link_problem(value, allowed)
                if problem:
                    return problem
            elif name == "style" and not re.fullmatch(r"text-align:\s*(?:left|right|center)", value):
                return f"허용하지 않는 style: {value[:40]!r}"
            elif name == "type" and value != "checkbox":
                return f"허용하지 않는 input: {value[:20]!r}"
        pos = rendered.find("<", m.end())
    return ""


# ── 원문 검사 ──────────────────────────────────────────────────────────

# Jekyll은 마크다운보다 먼저 Liquid를 실행한다(코드 블록 안도 실행). 본문은 raw 로 감싸 글자 그대로
# 두고, 실제 Liquid 를 돌려 감싼 표시 말고는 아무것도 바뀌지 않는지 확인한다.
_LIQUID_RE = re.compile(r"\{\{|\{%")
_RAW_OPEN, _RAW_CLOSE = "{% raw %}", "{% endraw %}"
# kramdown 확장({::options} 등)은 생성 글에 필요 없다. 렌더러에 넘기기 전에 거른다.
_EXTENSION_MARK = "{::"
# 제목·요약·태그는 레이아웃이 렌더링 없이도 내보내므로 태그 모양 자체를 막는다.
_TAGLIKE_RE = re.compile(r"<[A-Za-z!/?]")


def has_liquid(text: str) -> bool:
    return bool(_LIQUID_RE.search(text))


def protect_liquid(body: str) -> str:
    """코드 예시의 {{ 와 {% 가 사이트 빌드에서 실행되거나 빌드를 깨지 않게 raw 로 감싼다."""
    return f"{_RAW_OPEN}\n{body}\n{_RAW_CLOSE}" if has_liquid(body) else body


def rule_name(problem: str) -> str:
    """상태 파일에 남길 규칙 이름. 본문에서 가져온 값(주소·태그 조각)은 뺀다."""
    prefix = "제목·요약·태그: "
    if problem.startswith(prefix):
        return prefix + rule_name(problem[len(prefix):])
    return problem.split(":", 1)[0] if ": " in problem else problem


def markdown_problem(content: str, *, allowed_urls: Iterable[str], plain: Iterable[str] = ()) -> str:
    """발행하면 안 되는 이유(없으면 빈 문자열). content 는 발행되는 모양의 마크다운,
    plain 은 제목·요약·태그처럼 링크가 없어야 하는 값."""
    plain = [p for p in plain if p]
    for text in [content, *plain]:
        if _EXTENSION_MARK in text:
            return "kramdown 확장 구문({::)이 있음"
    for text in plain:
        if has_liquid(text):
            return "제목·요약·태그에 Liquid 구문"
        if _TAGLIKE_RE.search(text):
            return f"제목·요약·태그에 HTML 태그 모양: {text[:60]!r}"
    [main] = _process([content], liquid=True)
    if "error" in main or main["text"] != content.replace(_RAW_OPEN, "").replace(_RAW_CLOSE, ""):
        return "Liquid 구문이 빌드에서 해석됨"
    problem = html_problem(main["html"], allowed_urls)
    if problem:
        return problem
    for out in _process(plain, liquid=False):
        problem = "렌더링 실패" if "error" in out else html_problem(out["html"], set())
        if problem:
            return f"제목·요약·태그: {problem}"
    return ""


def self_check() -> None:
    """raw 로 감싼 {{ }} 가 글자 그대로 나오는 환경인지 확인한다. 아니면 정상 글이 막혀 다시
    생성하게 되므로, 유료 호출 전에 렌더러를 쓸 수 없는 것으로 처리한다."""
    problem = markdown_problem(protect_liquid("`{{ x }}` {% y %}"), allowed_urls=set())
    if problem:
        raise RendererUnavailable(f"렌더러 자체 점검 실패: {rule_name(problem)}")


# ── 개인정보 형식 ──────────────────────────────────────────────────────

_EMAIL_RE = re.compile(r"(?<![A-Za-z0-9._%+-])[A-Za-z0-9._%+-]+@((?:[A-Za-z0-9-]+\.)+[A-Za-z]{2,})")
_RESERVED_DOMAIN_RE = re.compile(r"(?:^|\.)(?:example\.(?:com|net|org)|example|test|invalid|local|localhost)$", re.IGNORECASE)
# logo@2x.png, 패키지@9.0.0-alpha.next 는 메일 주소가 아니다.
_FILE_OR_VERSION_RE = re.compile(r"\d+x\.|\d+\.\d+")
_PHONE_RE = re.compile(r"(?<![\w.-])(?:\+82[- ]?1[016789]|01[016789]|0(?:2|[3-6][1-5])(?=[- ]))"
                       r"[- ]?\d{3,4}[- ]?\d{4}(?![\w-])")
_RRN_RE = re.compile(r"(?<![\w-])\d{6}-[1-8]\d{6}(?![\w-])")


def personal_data_problem(text: str) -> str:
    """이메일·전화·주민번호 형태. 값은 로그에 남지 않게 종류만 돌려준다."""
    bare = re.sub(r"https?://[^\s)\]>\"']+", " ", text)
    found = []
    if any(not _RESERVED_DOMAIN_RE.search(m.group(1)) and not m.group(0).startswith("git@")
           and not _FILE_OR_VERSION_RE.match(m.group(1))
           for m in _EMAIL_RE.finditer(bare)):
        found.append("이메일")
    if _PHONE_RE.search(bare):
        found.append("전화번호")
    if _RRN_RE.search(bare):
        found.append("주민번호")
    return f"개인정보 형식({', '.join(found)})이 있음" if found else ""


# ── 마크다운에 넣는 외부 문자열 ────────────────────────────────────────

def escape_link_text(text: str) -> str:
    """저장소 이름·기사 제목을 링크 글자로 넣을 때 마크다운·HTML·Liquid 로 해석되지 않게 한다."""
    return re.sub(r"([\\`\[\]<>{}|*])", r"\\\1", " ".join(str(text).split()))
