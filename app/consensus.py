"""USP 2: consensus answers. Rule-based grouping of near-identical past advice (no model).

Among the meaning-search candidates that are close to the best match, past answers that give
the same advice are grouped, so a card can say "N similar calls · 2019–2021" and one odd old
answer does not stand alone. Grouping compares the *advice words* of answers (chemical and
practice names), ignoring numbers, units and generic verbs, so "2 ml" and "2.5 ml" of the same
chemical still group. It works within one answer language only (word overlap cannot compare a
Marathi answer with an English one).
"""
from __future__ import annotations

import re

from .textutil import content_tokens

# Words that every advice answer shares: removing them leaves the chemical/practice names.
GENERIC = set("""
ml mli mlt gm gms g gram grams gr kg kgs litre liter litres liters ltr lit lt l acre acres hectare ha per water
spray sprays spraying apply application use used using recommended recommend advised advise suggested suggest
ec sc sg wp wg sl ws ew cs dp od fs zc dust
mix mixed mixing solution dose doses time times days day interval control management farmer crop crops field
पानी पाणी पाण्यात पाण्यातून पाण्यामध्ये लिटर लीटर लि मिली मिलि मि ग्रॅम ग्राम ग्रा किलो कि एकर एकरी हेक्टेयर हेक्टर हे प्रति दर
फवारणी फवारावे फवारा छिड़काव छिडकाव स्प्रे करें करे करावी करावे करा घोलकर घोल मिलाकर मिसळून घेऊन घेवून वापरा उपयोग प्रयोग
ईसी एससी एसपी डब्ल्यू डब्लू डब्ल्यूजी डब्लूपी जी ओ डी पी धन्यवाद आप आपकी आपके आपको अपने अपनी सकते चाहिए दर पंप टंकी प्रती
नियंत्रणासाठी नियंत्रण रोकथाम नियंत्रित लिए साठी फसल पिकावर पिकात पीक किसान शेतकरी
""".split())

DOSE = re.compile(r"(?:\d|[०-९])+(?:[.,](?:\d|[०-९])+)?\s*(?:%|ml\b|mli|gm\b|gms|g\b|gram|kg\b|lit|ltr|litre|liter|l\b|"
                  r"मिली|मिलि|मि\.?\s*ली|ग्रॅम|ग्राम|किलो|किग्रा|लिटर|लीटर)", re.I)


# "<problem> for control -> <advice>": the words before the marker describe the problem, not the advice.
MARKER = re.compile(r"(?:नियंत्रणासाठी|साठी|नियंत्रण\s*:-|उपाय\s*:-|के\s+लिए|के\s+लिये|हेतु|करिता)\s*[:\-–—]*\s*|\b(?=(?:spray|apply|use|drench|treat|recommended)\b)", re.I)


def advice_part(answer: str) -> str:
    """Text after the first problem->advice marker, but only when no dose comes before it (a dose before the
    marker means the advice already started, e.g. '4 g per acre ke liye')."""
    m = MARKER.search(answer)
    if not m or DOSE.search(answer[: m.start()]):
        return answer
    rest = answer[m.end():]
    return rest if _raw_tokens(rest) else answer


def _raw_tokens(text: str) -> frozenset[str]:
    return frozenset(t for t in content_tokens(text)
                     if t not in GENERIC and not any(ch.isdigit() for ch in t) and len(t) > 1)


def advice_tokens(answer: str) -> frozenset[str]:
    return _raw_tokens(advice_part(answer))


def has_dose(answer: str) -> bool:
    return bool(DOSE.search(answer))


def _jaccard(a: frozenset, b: frozenset) -> float:
    return len(a & b) / len(a | b) if (a or b) else 0.0


def group_candidates(cands: list[tuple[int, float]], corpus: list[dict], min_jaccard: float) -> list[list[tuple[int, float]]]:
    """Greedy grouping. cands: (corpus index, cosine) sorted best first. A candidate joins the first
    existing group (same answer language AND same crop label) whose best member's advice words overlap >= min_jaccard."""
    groups: list[list[tuple[int, float]]] = []
    keys: list[tuple[str, frozenset]] = []
    for i, c in cands:
        lang, tok = (corpus[i].get("answer_lang"), corpus[i].get("crop")), advice_tokens(corpus[i]["answer"])
        for g, (gl, gt) in zip(groups, keys):
            if gl == lang and tok and gt and _jaccard(tok, gt) >= min_jaccard:
                g.append((i, c))
                break
        else:
            groups.append([(i, c)])
            keys.append((lang, tok))
    return groups


def rank_groups(groups, corpus, lang: str, cfg: dict) -> list[tuple[float, list[tuple[int, float]]]]:
    """score = best cosine + same-language bonus + capped bonus per extra member + small recency bonus."""
    c = cfg["consensus"]
    out = []
    for g in groups:
        best_i, best_c = g[0]
        latest = max(int((corpus[i].get("date") or "0")[:4] or 0) for i, _ in g)
        rec = min(max((latest - c["recency_from_year"]) / c["recency_span_years"], 0.0), 1.0)
        score = (best_c + (cfg["same_language_bonus"] if corpus[best_i].get("answer_lang") == lang else 0.0)
                 + min(len(g) - 1, c["member_bonus_cap"]) * c["bonus_per_member"] + rec * c["recency_bonus_max"])
        out.append((score, g))
    out.sort(key=lambda x: -x[0])
    return out
