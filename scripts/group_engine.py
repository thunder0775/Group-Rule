#!/usr/bin/env python3
"""Group-Rule refactor engine: five groups, reproducible in-repo.

Reads config/groups.json + rules/compiled/*.list baseline, fetches remote
sources declared in groups.json (Vincent-Loeng reject big source), applies
ai extra_rules (clean-network exceptions), exclude / not_in_ai / whitelist,
then priority dedupe reject>china>ai>tiktok>proxy and writes
rules/refactor/*.list + rules/refactor/route-tags.json
(Shadowrocket group <-> Xray tag 1:1). Groups with split_parts in
groups.json also get contiguous <group>-N.list shards for Shadowrocket;
the complete <group>.list remains for compatibility and Xray.

Fail-closed: a failed/timed-out fetch, a remote source below its min_rules,
a malformed rule, or any group below its min_count aborts before any file
is written, so a small source can never silently overwrite the big one.
"""
import json
import pathlib
import re
import sys
import urllib.error
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
RULE_RE = re.compile(
    r"^(DOMAIN|DOMAIN-SUFFIX|DOMAIN-KEYWORD|IP-CIDR|IP-CIDR6|USER-AGENT|URL-REGEX),.+"
)
DEFAULT_MIN_COUNT = {"reject": 100000, "china": 100000, "ai": 70, "tiktok": 30, "proxy": 50000}


class EngineError(RuntimeError):
    pass


def parse_rules(lines, origin):
    out = []
    for line in lines:
        line = line.strip()
        if line and not line.startswith("#"):
            if not RULE_RE.match(line):
                raise EngineError(f"{origin}: bad rule format: {line[:80]}")
            out.append(line)
    return out


def load(path):
    return parse_rules(path.read_text(encoding="utf-8-sig", errors="strict").splitlines(), str(path))


def fetch_remote(source):
    """Fetch one remote rule source; any failure is fatal (no fallback)."""
    url = source["url"]
    timeout = source.get("timeout_seconds", 60)
    max_bytes = source.get("max_bytes", 33554432)
    req = urllib.request.Request(url, headers={"User-Agent": "Group-Rule group_engine"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            data = resp.read(max_bytes + 1)
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        raise EngineError(f"remote source {source.get('name', url)} fetch failed: {exc}") from exc
    if len(data) > max_bytes:
        raise EngineError(f"remote source {source.get('name', url)} exceeds max_bytes={max_bytes}")
    try:
        text = data.decode("utf-8-sig")
    except UnicodeDecodeError as exc:
        raise EngineError(f"remote source {source.get('name', url)} is not UTF-8: {exc}") from exc
    rules = parse_rules(text.splitlines(), url)
    min_rules = source.get("min_rules", 1)
    if len(set(rules)) < min_rules:
        raise EngineError(
            f"remote source {source.get('name', url)} has {len(set(rules))} unique rules, "
            f"below min_rules={min_rules}; refusing to continue"
        )
    return rules


def rule_domain(rule):
    kind, _, value = rule.partition(",")
    if kind in ("DOMAIN", "DOMAIN-SUFFIX", "DOMAIN-KEYWORD"):
        return value.split(",")[0].strip().lower()
    return None


def apply_ai_filters(rules, cfg):
    """Remove exclude/not_in_ai domains from ai; whitelist rules are exempt.

    A rule is removed when its value equals a blocked domain or is a
    subdomain of one, except domains in exclude_exact_only (auth0.com)
    where only the exact value is removed so vendor subdomains such as
    DOMAIN-SUFFIX,anthropic.auth0.com stay. Removed rules are not deleted
    globally: lower-priority groups (proxy) can still claim them.
    """
    blocked = {d.strip().lower() for d in cfg.get("exclude", []) + cfg.get("not_in_ai", [])}
    exact_only = {d.strip().lower() for d in cfg.get("exclude_exact_only", [])}
    whitelist = set(cfg.get("whitelist", []))
    kept, removed = [], []
    for rule in rules:
        domain = rule_domain(rule)
        hit = domain is not None and any(
            domain == d or (d not in exact_only and domain.endswith("." + d)) for d in blocked
        )
        if hit and rule not in whitelist:
            removed.append(rule)
        else:
            kept.append(rule)
    return kept, sorted(set(removed))


def main():
    cfg = json.loads((ROOT / "config/groups.json").read_text(encoding="utf-8"))
    base = ROOT / "rules/compiled"
    groups = {
        "ai": load(base / "ai.list"),
        "tiktok": load(base / "tiktok.list"),
        "china": load(base / "china.list"),
        "reject": load(base / "reject.list"),
        "proxy": [],
    }
    for name in ("global", "social", "gaming", "shopping", "developer", "service", "streaming"):
        groups["proxy"] += load(base / f"{name}.list")

    report = {"remote_sources": {}, "ai_removed_by_exclude": []}
    for group, gcfg in cfg["groups"].items():
        for source in gcfg.get("remote_sources", []):
            rules = fetch_remote(source)
            report["remote_sources"][source.get("name", source["url"])] = len(set(rules))
            groups[group] += rules
        extra = gcfg.get("extra_rules", [])
        if extra:
            groups[group] += parse_rules(extra, f"groups.json:{group}.extra_rules")
            report[f"{group}_extra_rules"] = len(extra)
        remove = set(parse_rules(gcfg.get("remove_rules", []), f"groups.json:{group}.remove_rules"))
        if remove:
            before = len(groups[group])
            groups[group] = [r for r in groups[group] if r not in remove]
            report[f"{group}_removed_rules"] = before - len(groups[group])

    groups["ai"], report["ai_removed_by_exclude"] = apply_ai_filters(groups["ai"], cfg)

    seen = set()
    final = {}
    for group in cfg["priority"]:
        lst = sorted({r for r in groups[group] if r not in seen})
        seen.update(lst)
        final[group] = lst

    # Anti-collapse guard: validate every group before writing anything.
    for group in cfg["priority"]:
        min_count = cfg["groups"][group].get("min_count", DEFAULT_MIN_COUNT.get(group, 1))
        if len(final[group]) < min_count:
            raise EngineError(
                f"group {group} has {len(final[group])} rules, below min_count={min_count}; "
                "refusing to write any output"
            )
        parts = cfg["groups"][group].get("split_parts", 1)
        if not isinstance(parts, int) or isinstance(parts, bool) or parts < 1:
            raise EngineError(f"group {group} has invalid split_parts={parts!r}")

    outdir = ROOT / "rules/refactor"
    outdir.mkdir(parents=True, exist_ok=True)
    tags = {}
    for group in cfg["priority"]:
        lst = final[group]
        (outdir / f"{group}.list").write_text(
            f"# Group-Rule refactor: {group}\n" + "\n".join(lst) + "\n", encoding="utf-8"
        )
        tags[group] = {
            "shadowrocket": f"rules/refactor/{group}.list",
            "xray": f"geosite:{cfg['groups'][group]['xray_tag']}",
            "policy": cfg["groups"][group]["policy"],
            "count": len(lst),
        }
        parts = cfg["groups"][group].get("split_parts", 1)
        if parts > 1:
            # Contiguous, near-equal shards of the sorted final list. Their
            # concatenation is exactly the complete list, so Shadowrocket
            # can fetch smaller files without changing rule semantics.
            base, extra = divmod(len(lst), parts)
            start = 0
            part_paths = []
            for index in range(parts):
                size = base + (1 if index < extra else 0)
                chunk = lst[start:start + size]
                start += size
                name = f"{group}-{index + 1}.list"
                (outdir / name).write_text(
                    f"# Group-Rule refactor: {group} part {index + 1}/{parts}\n"
                    + "\n".join(chunk) + "\n",
                    encoding="utf-8",
                )
                part_paths.append(f"rules/refactor/{name}")
            tags[group]["shadowrocket_parts"] = part_paths
    (outdir / "route-tags.json").write_text(
        json.dumps(tags, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    # Reconcile route-tags counts and shards against files actually written.
    for group, tag in tags.items():
        written = load(outdir / f"{group}.list")
        if len(written) != tag["count"] or len(set(written)) != tag["count"]:
            raise EngineError(f"count mismatch for {group}: file={len(written)} tag={tag['count']}")
        if "shadowrocket_parts" in tag:
            sharded = []
            for part_path in tag["shadowrocket_parts"]:
                sharded += load(ROOT / part_path)
            if sharded != written:
                raise EngineError(
                    f"shard mismatch for {group}: shards={len(sharded)} file={len(written)}"
                )

    report["groups"] = tags
    print(json.dumps(report, ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except EngineError as exc:
        print(f"group_engine: {exc}", file=sys.stderr)
        sys.exit(1)
