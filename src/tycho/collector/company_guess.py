"""Guess the hiring company from a description when the job board gives none.

Indeed (through JobSpy) reads the company only from the employer record of an ad,
and some ads come without one. Most ads name the company in their opening lines
("About Acme", "Who are Acme?", "Acme is a ..."), so read it from there.
Kept in step with Ariadne's `textutil.guess_company`.
"""

import re
import unicodedata


def _fold(s: str) -> str:
    s = unicodedata.normalize("NFKD", s or "")
    return "".join(c for c in s if not unicodedata.combining(c)).lower()


# Words that start a heading or sentence but are not a company name ("About the role", "This role is a ...").
_NOT_A_NAME = {
    "the", "a", "an", "they", "he", "she", "i", "us", "you", "your", "our", "we", "this", "that", "it", "its", "role", "job", "position",
    "company", "team", "client", "opportunity", "me", "them", "here", "who", "what", "why", "how", "join", "work",
    "el", "la", "los", "las", "nosotros", "nuestro", "nuestra", "puesto", "empresa", "rol", "ti",
}
_NAME = r"([A-Z0-9][\w&.'’+-]*(?:[ ][A-Z0-9&][\w&.'’+-]*){0,3})"
_COMPANY_PATTERNS = [
    re.compile(rf"^(?:About|Who (?:are|is)|Why|Working at|Life at|Sobre|Acerca de)\s+{_NAME}\s*[?:!]?$"),
    re.compile(rf"^Join\s+{_NAME}\s+(?:and|to|in|as|on|at)\b"),
    re.compile(rf"^At\s+{_NAME},\s"),
    re.compile(rf"^En\s+{_NAME},\s"),
]
# "Acme is a ...", "Acme helps ...": only in the opening sentences, so "Python is a must" further down is not taken for a name.
_COMPANY_SENTENCES = [
    re.compile(rf"^{_NAME}\s+(?:is|are|was|has been|es|son)\s+(?:a|an|the|one|trusted|building|on|un|una|la|el)\b"),
    re.compile(rf"^{_NAME}\s+(?:helps|builds|makes|creates|develops|provides|powers|enables|designs|delivers|ayuda|desarrolla)\s"),
]


def guess_company(description: str) -> str:
    """Best guess at the hiring company from the opening of a description ("About Acme", "Acme is a ...").

    Some Indeed postings come without the employer's name, but most ads name the company in their first lines.
    Returns "" when nothing looks like a name.
    """
    seen = 0
    for raw in (description or "")[:2000].split("\n")[:25]:
        line = re.sub(r"[*_#>`]+", "", raw).strip()   # Markdown emphasis and heading marks
        line = re.sub(r"^[-•]\s*", "", line)
        if not line or set(line) <= set("-=_ "):
            continue
        seen += 1
        pats = _COMPANY_PATTERNS + (_COMPANY_SENTENCES if seen <= 8 and len(line) >= 60 else [])
        for pat in pats:
            m = pat.match(line)
            if not m:
                continue
            name = m.group(1).strip(" .,'’")
            first = _fold(name.split()[0])
            if first in _NOT_A_NAME or len(name) > 40 or name.isdigit():
                continue
            return name
    return ""
