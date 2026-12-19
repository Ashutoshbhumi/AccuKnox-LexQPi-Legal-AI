import re

PATTERNS = [
 ("header", [r"^IN THE .* COURT", r"^CORAM\s*:", r"^BEFORE\s"]),
 ("facts", [r"^(?:BRIEF )?FACTS\s*:?$", r"^BACKGROUND\s*:?$"]),
 ("issues", [r"^(?:ISSUES?|QUESTIONS? OF LAW)(?:\s+(?:FRAMED|RAISED))?\s*:?$"]),
 ("arguments", [r"^(?:ARGUMENTS?|SUBMISSIONS?)\s*:?$"]),
 ("analysis", [r"^(?:ANALYSIS|DISCUSSION|CONSIDERATION)(?: AND DISCUSSION)?\s*:?$"]),
 ("ratio", [r"^(?:RATIO(?: DECIDENDI)?|FINDINGS|CONCLUSION)\s*:?$"]),
 ("order", [r"^(?:FINAL )?ORDER\s*:?$"]),
]

def split_sections(text):
    sections, current, detected = {"body": []}, "body", 0
    for line in text.splitlines():
        label = next((name for name, pats in PATTERNS
                      if any(re.search(p, line.strip(), re.I) for p in pats)), None)
        if label:
            current, detected = label, detected + 1
            sections.setdefault(current, [])
        sections.setdefault(current, []).append(line)
    output = {k: "\n".join(v).strip() for k, v in sections.items() if "\n".join(v).strip()}
    return output if detected else {"body": text.strip()}
