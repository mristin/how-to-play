#!/usr/bin/env python3
"""Lightweight structural checks for lecture sources (no TeX needed).

Checks: balanced braces, matching \\begin/\\end, exactly 20 quiz questions
and 20 solutions, and a few common LaTeX pitfalls (unescaped special
characters in prose). Usage: check_lecture.py FILE [FILE ...]
"""
import re
import sys


def strip_comments(text: str) -> str:
    return "\n".join(re.sub(r"(?<!\\)%.*", "", line) for line in text.splitlines())


def count_items(src: str, env: str) -> list:
    counts = []
    for m in re.finditer(r"\\begin\{%s\}(.*?)\\end\{%s\}" % (env, env), src, re.S):
        body = m.group(1)
        # Remove nested choices so their \item's are not counted.
        body = re.sub(r"\\begin\{choices\}.*?\\end\{choices\}", "", body, flags=re.S)
        body = re.sub(r"\\begin\{(itemize|enumerate)\}.*?\\end\{\1\}", "", body, flags=re.S)
        counts.append(len(re.findall(r"\\item\b", body)))
    return counts


def check(path: str) -> list:
    errors = []
    src = strip_comments(open(path, encoding="utf-8").read())

    depth = 0
    for i, ch in enumerate(src):
        if ch in "{}" and i > 0 and src[i - 1] == "\\":
            continue
        if ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth < 0:
                line = src.count("\n", 0, i) + 1
                errors.append(f"line {line}: unmatched closing brace")
                depth = 0
    if depth:
        errors.append(f"{depth} unclosed brace(s)")

    stack = []
    for m in re.finditer(r"\\(begin|end)\{([^}]+)\}", src):
        line = src.count("\n", 0, m.start()) + 1
        kind, name = m.groups()
        if kind == "begin":
            stack.append((name, line))
        elif not stack:
            errors.append(f"line {line}: \\end{{{name}}} without \\begin")
        else:
            top, top_line = stack.pop()
            if top != name:
                errors.append(
                    f"line {line}: \\end{{{name}}} closes \\begin{{{top}}} from line {top_line}")
    for name, line in stack:
        errors.append(f"line {line}: \\begin{{{name}}} never closed")

    quiz = count_items(src, "quiz")
    sols = count_items(src, "solutions")
    if sum(quiz) != 20:
        errors.append(f"quiz has {sum(quiz)} questions, expected 20")
    if sum(sols) != 20:
        errors.append(f"solutions has {sum(sols)} answers, expected 20")

    tabular_envs = r"tabular\*?|tabularx|array|align\*?"
    outside = re.sub(r"\\begin\{(%s)\}.*?\\end\{\1\}" % tabular_envs, "", src, flags=re.S)
    for m in re.finditer(r"(?<!\\)[&#]", outside):
        if src[max(0, m.start() - 1)] == "#" or re.match(r"#\d", outside[m.start():m.start() + 2]):
            continue
        line = outside.count("\n", 0, m.start()) + 1
        errors.append(f"~line {line}: unescaped '{m.group()}' outside a table")
    dollars = re.findall(r"(?<!\\)\$", src.replace("\\\\", " "))
    if len(dollars) % 2:
        errors.append("odd number of unescaped '$'")
    for bad in ["\u2019", "\u201c", "\u201d", "\u2013", "\u2014", "\u2026", "\u00d7"]:
        if bad in src:
            errors.append(f"non-ASCII typographic character {bad!r}; use LaTeX ligatures")
    return errors


def main() -> int:
    failed = False
    for path in sys.argv[1:]:
        errs = check(path)
        status = "OK" if not errs else "FAIL"
        print(f"{status}: {path}")
        for e in errs:
            print(f"  - {e}")
        failed |= bool(errs)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
