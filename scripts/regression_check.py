#!/usr/bin/env python3
"""回归表检查：生成规则走向与 config/regression.json 预期逐条核对，不符退出 1。"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
GROUPS = ["reject", "china", "ai", "tiktok", "proxy"]
def load():
    idx = {}
    for g in GROUPS:
        exact, suffix, keyword = set(), set(), []
        for l in (ROOT / f"rules/refactor/{g}.list").read_text(encoding="utf-8").splitlines():
            r = l.strip()
            if not r or r.startswith("#"): continue
            kind, _, value = r.partition(",")
            value = value.split(",")[0].strip().lower()
            if kind == "DOMAIN": exact.add(value)
            elif kind == "DOMAIN-SUFFIX": suffix.add(value)
            elif kind == "DOMAIN-KEYWORD": keyword.append(value)
        idx[g] = (exact, suffix, keyword)
    return idx
def match(idx, domain):
    labels = domain.split(".")
    parents = [".".join(labels[i:]) for i in range(len(labels) - 1)]
    for g in GROUPS:
        exact, suffix, keyword = idx[g]
        if domain in exact: return g, f"DOMAIN,{domain}"
        hit = next((p for p in parents if p in suffix), None)
        if hit: return g, f"DOMAIN-SUFFIX,{hit}"
        hit = next((k for k in keyword if k in domain), None)
        if hit: return g, f"DOMAIN-KEYWORD,{hit}"
    return "FINAL", ""
def main():
    cases = json.loads((ROOT / "config/regression.json").read_text(encoding="utf-8"))["cases"]
    idx, bad = load(), []
    for c in cases:
        got, rule = match(idx, c["domain"])
        if got != c["expect"]: bad.append(f"{c['domain']} 预期 {c['expect']} 实际 {got}（{rule or '未命中'}）")
    if bad:
        print(f"回归表失败 {len(bad)}/{len(cases)}："); print("\n".join(bad)); return 1
    print(f"回归表全过 {len(cases)}/{len(cases)}"); return 0
if __name__ == "__main__": sys.exit(main())
