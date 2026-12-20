#!/usr/bin/env python3
"""Group-Rule refactor engine (in-repo, no payload materialization).
Reads config/groups.json + rules/compiled/*.list baseline + Vincent reject
big source, validates rule format, applies priority dedupe
reject>china>ai>tiktok>proxy, writes rules/refactor/*.list and
rules/refactor/route-tags.json (Shadowrocket group <-> Xray tag 1:1).
Exclude/whitelist are first-class config in groups.json.
"""
import json, pathlib, re, urllib.request
ROOT = pathlib.Path(__file__).resolve().parent.parent
RULE_RE = re.compile(r"^(DOMAIN|DOMAIN-SUFFIX|DOMAIN-KEYWORD|IP-CIDR|IP-CIDR6|USER-AGENT|URL-REGEX),.+")
def load(p):
    out=[]
    for l in p.read_text(errors="ignore").splitlines():
        l=l.strip()
        if l and not l.startswith("#"):
            if not RULE_RE.match(l): raise ValueError(f"bad rule format: {l[:80]}")
            out.append(l)
    return out
def main():
    cfg=json.loads((ROOT/"config/groups.json").read_text())
    base=ROOT/"rules/compiled"; groups={}
    groups["ai"]=load(base/"ai.list")
    groups["tiktok"]=load(base/"tiktok.list")
    groups["china"]=load(base/"china.list")
    groups["reject"]=load(base/"reject.list")
    groups["proxy"]=[]
    for n in ["global","social","gaming","shopping","developer","service","streaming"]:
        groups["proxy"]+=load(base/f"{n}.list")
    seen=set(); outdir=ROOT/"rules/refactor"; outdir.mkdir(parents=True,exist_ok=True)
    tags={}
    for g in cfg["priority"]:
        lst=sorted({r for r in groups[g] if r not in seen}); seen.update(lst)
        (outdir/f"{g}.list").write_text(f"# Group-Rule refactor: {g}\n"+"\n".join(lst)+"\n")
        tags[g]={"shadowrocket":f"rules/refactor/{g}.list","xray":f"geosite:{cfg['groups'][g]['xray_tag']}","policy":cfg["groups"][g]["policy"],"count":len(lst)}
    (outdir/"route-tags.json").write_text(json.dumps(tags,ensure_ascii=False,indent=2)+"\n")
    print(json.dumps(tags,ensure_ascii=False))
if __name__=="__main__": main()
