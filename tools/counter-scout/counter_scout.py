#!/usr/bin/env python3
"""counter-scout: describe a symptom in plain language, get the counters/KPIs to look at.

v0: stdlib-only bilingual keyword search over a counter dictionary CSV.
Dictionary = names + descriptions only (metadata), never measurement data.
"""
import argparse
import csv
import re
import sys
from difflib import SequenceMatcher
from pathlib import Path

# bilingual synonym expansion: query token -> counter name/description tokens
SYNONYMS = {
    "话务": ["traffic", "prb", "erlang"],
    "流量": ["traffic", "throughput", "prb"],
    "traffic": ["traffic", "prb"],
    "掉话": ["drop", "release", "abnorm"],
    "drop": ["drop", "release"],
    "接入": ["rrc", "setup", "establish", "access"],
    "access": ["rrc", "setup", "establish"],
    "cpu": ["cpu", "usage"],
    "内存": ["memory", "mem"],
    "memory": ["mem", "memory"],
    "拥塞": ["occupy", "util", "congest", "prb"],
    "congestion": ["occupy", "util", "congest"],
    "切换": ["ho", "handover"],
    "handover": ["ho", "handover"],
    "时延": ["delay", "latency"],
    "latency": ["delay"],
    "告警": ["alarm", "fault"],
    "alarm": ["alarm", "fault"],
    "用户数": ["user", "ue", "conn"],
    "在线": ["user", "ue", "conn"],
    "吞吐": ["thp", "throughput"],
    "throughput": ["thp", "throughput"],
    "设备": ["board", "device", "cpu"],
    "功率": ["txpower", "power"],
    "驻波": ["vswr"],
    "可用": ["avail"],
    "availability": ["avail"],
}

STOP = {
    "是否", "正常", "吗", "呢", "的", "了", "看", "检查", "查询", "哪些",
    "什么", "怎么", "如何", "问题", "描述", "需求", "高", "低", "大", "小",
}


def tokenize(text: str) -> set:
    toks = set(re.findall(r"[a-zA-Z0-9_.-]+", text.lower()))
    low = text.lower()
    for key in SYNONYMS:
        if key and key in low:
            toks.add(key)
    return toks


def expand(toks: set) -> dict:
    weights = {}
    for t in toks:
        if t in STOP:
            continue
        weights[t] = weights.get(t, 0) + 1.0
        for s in SYNONYMS.get(t, []):
            weights[s] = weights.get(s, 0) + 0.9
    return weights


def score(name: str, desc: str, weights: dict) -> float:
    name_l, desc_l = name.lower(), desc.lower()
    s = 0.0
    for tok, w in weights.items():
        if len(tok) < 2:
            continue
        if tok in name_l:
            s += 2.0 * w
        if tok in desc_l:
            s += 1.0 * w
    return s


def fuzzy_bonus(query: str, name: str) -> float:
    bonus = 0.0
    name_l = name.lower()
    for w in re.findall(r"[a-z]{3,}", query.lower()):
        m = SequenceMatcher(None, w, name_l).find_longest_match(0, len(w), 0, len(name_l))
        if m.size >= max(3, len(w) - 1):
            bonus += 0.5
    return bonus


def load(path: str):
    with open(path, newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def main():
    ap = argparse.ArgumentParser(
        description="Describe a symptom, get the counters that describe it."
    )
    ap.add_argument("query", nargs="+", help="plain-language symptom, CN or EN")
    ap.add_argument(
        "--csv",
        default=str(Path(__file__).parent / "data" / "sample_counters.csv"),
        help="counter dictionary CSV: name,category,description,description_en",
    )
    ap.add_argument("--top", type=int, default=8)
    a = ap.parse_args()

    query = " ".join(a.query)
    weights = expand(tokenize(query))
    if not weights:
        print("query too vague: add a domain word (话务/掉话/CPU/切换/告警...)")
        sys.exit(1)

    scored = []
    for row in load(a.csv):
        name = row.get("name", "")
        desc = " ".join(
            x for x in (row.get("description", ""), row.get("description_en", "")) if x
        )
        scored.append((score(name, desc, weights) + fuzzy_bonus(query, name), row))
    scored.sort(key=lambda x: -x[0])

    shown = 0
    for sc, row in scored[: a.top]:
        if sc <= 0:
            break
        shown += 1
        print(f"{sc:5.1f}  {row['name']}")
        print(f"       {row.get('description', '')}")
    if not shown:
        print("no match. try other words, or enrich the dictionary.")
        sys.exit(1)


if __name__ == "__main__":
    main()
