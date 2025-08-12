from __future__ import annotations

from typing import Iterable, List, Set


DEFAULT_CN_SYNONYMS = {
    "价格": {"价钱", "费用", "收费", "售价"},
    "优惠": {"折扣", "促销", "减免"},
    "功能": {"特性", "能力", "用途"},
}


def expand_with_synonyms(terms: Iterable[str], domain_dict: dict[str, set[str]] | None = None) -> List[str]:
    seen: Set[str] = set()
    output: List[str] = []
    dictionary = dict(DEFAULT_CN_SYNONYMS)
    if domain_dict:
        for k, vals in domain_dict.items():
            dictionary.setdefault(k, set()).update(vals)
    for term in terms:
        if term not in seen:
            output.append(term)
            seen.add(term)
        for key, syns in dictionary.items():
            if key in term or term in key or term == key:
                for s in syns:
                    if s not in seen:
                        output.append(s)
                        seen.add(s)
    return output