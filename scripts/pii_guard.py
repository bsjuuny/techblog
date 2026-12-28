"""개인정보·비밀값 마스킹 공용 조각 (표준 라이브러리만). guard.mjs 와 같은 규칙.

프로젝트마다 이 파일을 그대로 복사해 쓴다(pii_guard.py).
"""
import hashlib
import hmac
import json
import re

_RULES = [
    ("telegram_token", re.compile(r"\b\d{8,10}:[A-Za-z0-9_-]{30,}\b"), "[텔레그램토큰]"),
    ("bearer", re.compile(r"\b(Bearer|Basic)\s+[A-Za-z0-9._~+/=-]{12,}", re.I), r"\1 [토큰]"),
    ("api_key", re.compile(r"\b(sk-[A-Za-z0-9_-]{16,}|AIza[0-9A-Za-z_-]{20,}|gh[pousr]_[A-Za-z0-9]{20,}|xox[abprs]-[A-Za-z0-9-]{10,}|AKIA[0-9A-Z]{16})\b"), "[키]"),
    ("jwt", re.compile(r"\beyJ[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}\b"), "[JWT]"),
    ("rrn", re.compile(r"\b\d{6}[- ]?[1-8]\d{6}\b"), "[주민번호]"),
    ("phone", re.compile(r"(?<![\d-])(?:\+82[- ]?)?0?1[016789][- .]?\d{3,4}[- .]?\d{4}(?![\d-])"), "[전화]"),
    ("landline", re.compile(r"(?<![\d-])0(?:2|[3-6][1-5])[- .]\d{3,4}[- .]\d{4}(?![\d-])"), "[전화]"),
    ("email", re.compile(r"(?<![A-Za-z0-9._%+-])[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+"), "[이메일]"),
    ("card", re.compile(r"(?<![\d-])\d{4}[- ]\d{4}[- ]\d{4}[- ]\d{4}(?![\d-])"), "[카드]"),
    ("account", re.compile(r"(?<![\d-])\d{8}-\d{2}(?![\d-])"), "[계좌]"),
]
_SECRET_PARAMS = re.compile(
    r"([?&](?:service_?key|api_?key|key|token|access_token|appkey|app_?secret|secret|password|pwd|crtfc_key|authkey|auth)=)[^&\s\"'<>]+",
    re.I,
)


def _to_text(value):
    if isinstance(value, str):
        return value
    try:
        return json.dumps(value, ensure_ascii=False, default=str)
    except Exception:
        return str(value)


def mask_text(value):
    """문자열에서 개인정보·비밀값 형식을 가린다."""
    s = _SECRET_PARAMS.sub(r"\1[가림]", _to_text(value))
    for _, rx, to in _RULES:
        s = rx.sub(to, s)
    return s


def detect(value):
    """가려야 할 형식의 이름 목록(값은 돌려주지 않는다)."""
    s = _to_text(value)
    found = ["secret_param"] if _SECRET_PARAMS.search(s) else []
    found += [name for name, rx, _ in _RULES if rx.search(s)]
    return found


def mask_id(value):
    s = "" if value is None else str(value)
    if len(s) <= 2:
        return "**"
    return "*" * min(len(s) - 2, 6) + s[-2:]


def hmac_id(value, key, length=16):
    if not key or len(str(key)) < 16:
        raise ValueError("hmac_id: 16자 이상의 키가 필요합니다")
    return hmac.new(str(key).encode(), str(value).encode(), hashlib.sha256).hexdigest()[:length]


def mask_error(err):
    if err is None:
        return ""
    msg = f"{type(err).__name__}: {err}" if isinstance(err, BaseException) else str(err)
    return mask_text(msg)[:500]
