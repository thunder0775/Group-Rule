#!/usr/bin/env python3
"""Post-compile filter (B档): remove shared-infra domains from AI,
dangerous broad keywords from global, and IP-CIDR ranges from Netflix.
Runs after rule_engine.py, before split/sanitize/xray compile.
Only exact rule lines are removed; upstream sources stay untouched."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

AI_REMOVE_EXACT = {
    "DOMAIN-SUFFIX,algolia.net", "DOMAIN-SUFFIX,auth0.com",
    "DOMAIN-SUFFIX,segment.io", "DOMAIN-SUFFIX,sentry.io",
    "DOMAIN-SUFFIX,stripe.com", "DOMAIN-SUFFIX,intercom.io",
    "DOMAIN-SUFFIX,intercomcdn.com", "DOMAIN-SUFFIX,launchdarkly.com",
    "DOMAIN-SUFFIX,featuregates.org", "DOMAIN-SUFFIX,identrust.com",
    "DOMAIN-SUFFIX,observeit.net", "DOMAIN-SUFFIX,api.statsig.com",
    "DOMAIN-SUFFIX,events.statsigapi.net",
    "DOMAIN,browser-intake-datadoghq.com",
    "DOMAIN-SUFFIX,client-api.arkoselabs.com",
    "DOMAIN,cdn.usefathom.com", "DOMAIN-SUFFIX,disney.my.sentry.io",
    "DOMAIN,disney.my.sentry.io",
    "DOMAIN-SUFFIX,apis.google.com",
    "DOMAIN-KEYWORD,colab", "DOMAIN-KEYWORD,developerprofiles",
}
AI_REMOVE_SUFFIX = (".ingest.sentry.io", ".ingest.us.sentry.io")

GLOBAL_REMOVE_EXACT = {
    "DOMAIN-KEYWORD,gle", "DOMAIN-KEYWORD,goog", "DOMAIN-KEYWORD,aws",
    "DOMAIN-KEYWORD,siri", "DOMAIN-KEYWORD,amazon", "DOMAIN-KEYWORD,porn",
    "DOMAIN-KEYWORD,hotmail",
}

def filter_file(rel, should_remove):
    p = ROOT / rel
    if not p.exists():
        return 0
    lines = p.read_text(encoding="utf-8").splitlines()
    kept = [l for l in lines if not should_remove(l.strip())]
    removed = len(lines) - len(kept)
    if removed:
        p.write_text("\n".join(kept) + "\n", encoding="utf-8")
    print(f"{rel}: removed {removed}")
    return removed

def ai_remove(line):
    if line in AI_REMOVE_EXACT:
        return True
    if line.startswith("DOMAIN,") and line.split(",", 1)[1].endswith(AI_REMOVE_SUFFIX):
        return True
    return False

def main():
    for rel in ["rules/compiled/ai.list"] + [
            f"rules/atomic/ai/{n}.list" for n in
            ("openai", "anthropic", "gemini", "copilot", "xai", "meta")]:
        filter_file(rel, ai_remove)
    for rel in ["rules/compiled/global.list", "rules/atomic/global/proxy.list"]:
        filter_file(rel, lambda l: l in GLOBAL_REMOVE_EXACT)
    # Netflix: drop IP ranges from atomic; drop same exact lines from compiled
    netflix = ROOT / "rules/atomic/streaming/netflix.list"
    ip_lines = set()
    if netflix.exists():
        ip_lines = {l.strip() for l in netflix.read_text(encoding="utf-8").splitlines()
                    if l.strip().startswith(("IP-CIDR,", "IP-CIDR6,"))}
    filter_file("rules/atomic/streaming/netflix.list",
                lambda l: l.startswith(("IP-CIDR,", "IP-CIDR6,")))
    filter_file("rules/compiled/streaming.list", lambda l: l in ip_lines)

if __name__ == "__main__":
    main()
