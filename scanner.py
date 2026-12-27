"""Pattern-based analysis of PHP files. Not a full parser: treat results as hints."""
import re
from dataclasses import dataclass

SQL = re.compile(
    r"""(["'])\s*((?:SELECT|INSERT\s+INTO|UPDATE|DELETE\s+FROM)\b(?:\\.|(?!\1)[^\\])*)\1(\s*\.)?""",
    re.IGNORECASE | re.DOTALL,
)
RISKS = [
    (r"(?i)\b(md5|sha1)\s*\(", "Uses md5/sha1. Use bcrypt if these are passwords."),
    (r"\bmysql_\w+\s*\(", "Uses the removed mysql_* extension."),
    (r"\$_FILES", "Handles uploads. Needs middleware such as multer."),
    (r"\$_REQUEST", "Uses $_REQUEST. Confirm the HTTP method."),
]


@dataclass
class PhpFile:
    path: str
    queries: list
    risks: list
    query_params: list
    body_params: list
    form_inputs: list
    has_markup: bool


def _unique(pattern, source):
    return list(dict.fromkeys(re.findall(pattern, source)))


def scan_file(path, source):
    queries, unsafe = [], False
    for quote, sql, concat in SQL.findall(source):
        queries.append(" ".join(sql.split()))
        unsafe = unsafe or bool(concat) or (quote == '"' and bool(re.search(r"\$\w", sql)))

    risks = [message for pattern, message in RISKS if re.search(pattern, source)]
    if unsafe:
        risks.insert(0, "SQL built from variables. Check for injection.")

    return PhpFile(
        path=path,
        queries=queries,
        risks=risks,
        query_params=_unique(r"""\$_GET\[\s*['"]([\w-]+)""", source),
        body_params=_unique(r"""\$_POST\[\s*['"]([\w-]+)""", source),
        form_inputs=_unique(r"""(?i)<(?:input|select|textarea)[^>]*\bname=["']([\w-]+)""", source),
        has_markup=bool(re.search(r"(?i)<(html|body|div|form|table|h\d)\b", source)),
    )
