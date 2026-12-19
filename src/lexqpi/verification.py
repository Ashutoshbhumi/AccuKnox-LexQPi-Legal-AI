import re
from dataclasses import dataclass, asdict

@dataclass
class VerificationReport:
    grounded_markers: bool
    invalid_markers: list
    overruled_warning: bool
    warnings: list
    def to_dict(self):
        return asdict(self)

def verify_answer(answer, passages):
    markers = re.findall(r"\[P(\d+)\]", answer)
    invalid = [f"[P{x}]" for x in markers if int(x) < 1 or int(x) > len(passages)]
    warnings = []
    overruled = any(str(p.get("treatment", "")).lower() == "overruled" for p in passages)
    if overruled and not re.search(r"\b(overruled|per incuriam|no longer good law)\b", answer, re.I):
        warnings.append("A retrieved passage is marked overruled; answer does not visibly acknowledge it.")
    if not markers:
        warnings.append("No [Pn] source markers were found; factual grounding cannot be checked.")
    if invalid:
        warnings.append("One or more source markers refer to passages that were not supplied.")
    return VerificationReport(bool(markers) and not invalid, invalid,
        overruled and any("does not visibly acknowledge" in w for w in warnings), warnings)
