#!/usr/bin/env python3
"""Group-Rule 五组引擎：直抓上游，内存完成全部裁决，只落盘五组产物。

流程（与旧流水线等价，2026-12-21 合并为单引擎）：
  config/sources.json 上游直抓 + custom 规则
  → 策略一致性（reject 与代理重叠清理、跨类去重、子域归父类、CDN 基础设施归父类）
  → 按 config/priority.json 精确冲突裁决得到各类别
  → post_filter（AI 共享域名、global 宽关键词、Netflix IP 段）
  → TikTok 拆分（social/tiktok 原子集独立成组）
  → china 清洗（域名限定、非 CN TLD、显式海外域名、与代理类重叠）+ 回归检查
  → 五组：config/groups.json 的 remote_sources/extra_rules/remove_rules、
    AI exclude/not_in_ai 过滤、优先级 reject>china>ai>tiktok>proxy 去重
  → rules/refactor/*.list（含拆分分片）+ route-tags.json + source-hashes.json

Fail-closed：任一上游抓取失败、为空、超限，或任一组低于 min_count，
在写任何文件之前报错退出，旧产物保持不变。
"""
from __future__ import annotations

import hashlib
import ipaddress
import json
import pathlib
import re
import sys
import time
import urllib.error
import urllib.request
from collections import defaultdict

ROOT = pathlib.Path(__file__).resolve().parent.parent
RULE_TYPES = {"DOMAIN", "DOMAIN-SUFFIX", "DOMAIN-KEYWORD", "IP-CIDR", "IP-CIDR6",
              "IP-ASN", "USER-AGENT", "URL-REGEX"}
DOMAIN_TYPES = {"DOMAIN", "DOMAIN-SUFFIX"}
PROXY_CATEGORIES = ("ai", "streaming", "social", "developer", "service", "global")
ROOT_TLDS = {
    "com", "net", "org", "cn", "uk", "de", "fr", "jp", "kr", "us", "io", "ai",
    "app", "dev", "me", "tv", "co", "xyz", "info", "biz", "site", "online",
    "tech", "top", "pro",
}
INFRA_PARENT_SUFFIXES = {
    "cloudflare.com", "cloudflare.net", "cdn.cloudflare.net",
    "cloudflareinsights.com", "cloudflarechallenge.com", "cloudflare-dns.com",
    "cloudflareclient.com", "workers.dev", "pages.dev", "r2.dev",
}
DEFAULT_MIN_COUNT = {"reject": 100000, "china": 100000, "ai": 70,
                     "tiktok": 30, "proxy": 50000}
TLD_URL = "https://raw.githubusercontent.com/Loyalsoldier/clash-rules/release/tld-not-cn.txt"
ALLOWED_CHINA_SOURCES = {
    "https://raw.githubusercontent.com/GrandpaNiuu/cn-direct-rules/main/dist/rule-set/cn.list",
    "https://raw.githubusercontent.com/ACL4SSR/ACL4SSR/master/Clash/ChinaDomain.list",
}
CHINA_EXPLICIT_DENY = {
    "nvidia.net", "developer.microsoft.com", "google.com", "github.com",
    "openai.com", "steamcommunity.com", "1e100.net",
    "np-edge.itunes.apple.com", "play-edge.itunes.apple.com",
}
CHINA_FORBIDDEN_REGRESSION = CHINA_EXPLICIT_DENY | {"microsoft.com"}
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

SOURCE_HASHES: dict[str, str] = {}


class EngineError(RuntimeError):
    pass


def fetch(url: str, timeout: int, max_bytes: int) -> bytes:
    # 上游 raw 偶发 503/429（Backend.max_conn），有限重试后仍 fail-closed。
    for attempt, delay in enumerate((0, 3, 8, 20)):
        if delay:
            time.sleep(delay)
        req = urllib.request.Request(url, headers={"User-Agent": "Group-Rule group_engine"})
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                data = resp.read(max_bytes + 1)
            break
        except urllib.error.HTTPError as exc:
            if exc.code not in (429, 500, 502, 503, 504) or attempt == 3:
                raise EngineError(f"上游抓取失败 {url}: {exc}") from exc
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            if attempt == 3:
                raise EngineError(f"上游抓取失败 {url}: {exc}") from exc
    if len(data) > max_bytes:
        raise EngineError(f"上游超过 max_bytes={max_bytes}: {url}")
    SOURCE_HASHES[url] = hashlib.sha256(data).hexdigest()
    return data


def parse_rules(text: str, policy: str | None = None) -> list[str]:
    """解析上游规则行，剥离策略尾巴；policy 指定时只收该策略的行。

    URL-REGEX 值内含逗号的行（引号内 {1,9} 等）按旧引擎口径丢弃：
    逗号切分超过 3 段即视为无效，避免截断出错误正则。
    """
    out = []
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith(("#", "//", "[")):
            continue
        # 上游改 Clash YAML 列表：- "91.108.4.0/22" 为 IP 段，
        # - "+.example.com" 为后缀，- "example.com" 为精确域名。
        if line.startswith("- "):
            value = line[2:].strip().strip("\"'").lower().rstrip(".")
            try:
                net = ipaddress.ip_network(value, strict=False)
            except ValueError:
                net = None
            if net is not None:
                kind = "IP-CIDR6" if net.version == 6 else "IP-CIDR"
                out.append(f"{kind},{value}")
            elif value.startswith("+.") and "." in value[2:]:
                out.append(f"DOMAIN-SUFFIX,{value[2:]}")
            elif "." in value and " " not in value:
                out.append(f"DOMAIN,{value}")
            continue
        parts = line.split(",")
        kind = parts[0].strip().upper()
        if kind not in RULE_TYPES or len(parts) < 2:
            continue
        if kind == "URL-REGEX" and len(parts) > 3:
            continue
        value = parts[1].strip()
        rest = [p.strip() for p in parts[2:]]
        if policy and (not rest or rest[0].upper() != policy.upper()):
            continue
        if not value:
            continue
        if kind in DOMAIN_TYPES:
            value = value.lower().rstrip(".")
            if value.startswith("*."):
                value = value[2:]
            value = value.lstrip(".")
            if not value:
                continue
        out.append(f"{kind},{value}")
    return out


def domain_norm(value: str) -> str:
    return value.strip().lower().rstrip(".")


def rule_domain(rule: str):
    kind, _, value = rule.partition(",")
    if kind in ("DOMAIN", "DOMAIN-SUFFIX", "DOMAIN-KEYWORD"):
        return value.split(",")[0].strip().lower()
    return None


# ---------- 策略一致性（原 policy_consistency.py） ----------

def _parent_suffixes(domain: str, kind: str) -> list[str]:
    labels = domain_norm(domain).split(".")
    parents = [".".join(labels[i:]) for i in range(1, len(labels))]
    return [domain_norm(domain)] + parents if kind == "DOMAIN" else parents


def _covering_parent(domain, kind, suffix_owners):
    for parent in _parent_suffixes(domain, kind):
        if "." not in parent or parent in ROOT_TLDS:
            continue
        if parent in suffix_owners:
            return parent, suffix_owners[parent]
    return None, []


def _suffix_owners(categories, only_infra=False):
    owners = defaultdict(list)
    for category in PROXY_CATEGORIES:
        for name, rules in categories.get(category, {}).items():
            for rule in rules:
                kind, value = rule.split(",", 1)
                if kind != "DOMAIN-SUFFIX":
                    continue
                value = domain_norm(value)
                if only_infra and value not in INFRA_PARENT_SUFFIXES:
                    continue
                if not only_infra and ("." not in value or value in ROOT_TLDS):
                    continue
                owners[value].append((category, name, rule))
    return owners


def _move_rules(categories, to_remove, to_add):
    for (cat, name), rules in to_remove.items():
        drop = set(rules)
        categories[cat][name] = [r for r in categories[cat][name] if r not in drop]
    for (cat, name), rules in to_add.items():
        categories[cat][name] = list(dict.fromkeys(categories[cat].get(name, []) + rules))


def _dedupe_cross_category(categories, rank) -> int:
    locations = defaultdict(list)
    for category in PROXY_CATEGORIES:
        for name, rules in categories.get(category, {}).items():
            for rule in rules:
                locations[rule].append((category, name))
    to_remove = defaultdict(set)
    removed = 0
    for rule, locs in locations.items():
        cats = {c for c, _ in locs}
        if len(cats) <= 1:
            continue
        winner = min(cats, key=lambda c: rank.get(c, 10**9))
        for cat, name in locs:
            if cat != winner:
                to_remove[(cat, name)].add(rule)
                removed += 1
    for (cat, name), rules in to_remove.items():
        categories[cat][name] = [r for r in categories[cat][name] if r not in rules]
    return removed


def _collapse_children(categories, rank) -> int:
    owners = _suffix_owners(categories)
    to_remove, to_add = defaultdict(list), defaultdict(list)
    moved = 0
    for category in PROXY_CATEGORIES:
        for name, rules in categories.get(category, {}).items():
            for rule in rules:
                kind, value = rule.split(",", 1)
                if kind not in DOMAIN_TYPES:
                    continue
                parent, powners = _covering_parent(value, kind, owners)
                if not parent:
                    continue
                pcat, pname, _ = min(powners, key=lambda x: (rank.get(x[0], 10**9), x[0], x[1], x[2]))
                if pcat == category or rank.get(pcat, 10**9) > rank.get(category, 10**9):
                    continue  # 不降级：高优先级子域不并入低优先级父类
                to_remove[(category, name)].append(rule)
                to_add[(pcat, pname)].append(rule)
                moved += 1
    _move_rules(categories, to_remove, to_add)
    return moved


def _unify_infrastructure(categories, rank) -> int:
    owners = _suffix_owners(categories, only_infra=True)
    if not owners:
        return 0
    to_remove, to_add = defaultdict(list), defaultdict(list)
    moved = 0
    for category in PROXY_CATEGORIES:
        for name, rules in categories.get(category, {}).items():
            for rule in rules:
                kind, value = rule.split(",", 1)
                if kind not in DOMAIN_TYPES:
                    continue
                labels = domain_norm(value).split(".")
                parent = next((".".join(labels[i:]) for i in range(len(labels))
                               if ".".join(labels[i:]) in owners), None)
                if not parent:
                    continue
                powners = owners[parent]
                pcat, pname, _ = min(powners, key=lambda x: (rank.get(x[0], 10**9), x[0], x[1], x[2]))
                if "global" in {c for c, _, _ in powners}:
                    pcat, pname, _ = next(o for o in powners if o[0] == "global")
                if pcat == category:
                    continue
                to_remove[(category, name)].append(rule)
                to_add[(pcat, pname)].append(rule)
                moved += 1
    _move_rules(categories, to_remove, to_add)
    return moved


def apply_policy_consistency(categories, scfg, order) -> dict:
    policy = scfg.get("policy", {})
    rank = {c: i for i, c in enumerate(order)}
    stats = {}
    if policy.get("reject_proxy_overlap_sanitize", True) and "reject" in categories:
        exact, suffixes = set(), set()
        for category in PROXY_CATEGORIES:
            for rules in categories.get(category, {}).values():
                for rule in rules:
                    kind, value = rule.split(",", 1)
                    if kind == "DOMAIN":
                        exact.add(domain_norm(value))
                    elif kind == "DOMAIN-SUFFIX":
                        suffixes.add(domain_norm(value))
        removed = 0
        for name, rules in list(categories["reject"].items()):
            kept = []
            for rule in rules:
                kind, value = rule.split(",", 1)
                if kind in DOMAIN_TYPES:
                    v = domain_norm(value)
                    labels = v.split(".")
                    if (kind == "DOMAIN" and v in exact) or any(
                            ".".join(labels[i:]) in suffixes for i in range(len(labels))):
                        removed += 1
                        continue
                kept.append(rule)
            categories["reject"][name] = kept
        stats["reject_proxy_overlap_removed"] = removed
    if policy.get("dedupe_proxy_cross_category", True):
        stats["cross_category_deduped"] = _dedupe_cross_category(categories, rank)
    if policy.get("collapse_child_to_parent_category", False):
        moved = _collapse_children(categories, rank)
        if policy.get("dedupe_proxy_cross_category", True):
            stats["cross_category_deduped"] = stats.get("cross_category_deduped", 0) + \
                _dedupe_cross_category(categories, rank)
        moved += _collapse_children(categories, rank)
        stats["child_collapsed"] = moved
    if policy.get("unify_infrastructure_to_parent", True):
        stats["infra_unified"] = _unify_infrastructure(categories, rank)
        if policy.get("dedupe_proxy_cross_category", True):
            stats["cross_category_deduped"] = stats.get("cross_category_deduped", 0) + \
                _dedupe_cross_category(categories, rank)
    return stats


# ---------- china 清洗与回归（原 direct_rule_sanitize / regression） ----------

def sanitize_china(raw_rules, compiled, timeout, max_bytes):
    data = fetch(TLD_URL, timeout, max_bytes)
    excluded_tlds = set()
    for line in data.decode("utf-8", "replace").splitlines():
        m = re.search(r"['\"]\+\.(.+?)['\"]", line.strip())
        if m:
            excluded_tlds.add(m.group(1).lower().rstrip("."))
    if not excluded_tlds:
        raise EngineError("tld-not-cn 解析为空，拒绝继续")
    exact, suffixes = set(), set()
    for category in PROXY_CATEGORIES:
        for rule in compiled[category]:
            kind, value = rule.split(",", 1)
            if kind == "DOMAIN":
                exact.add(domain_norm(value))
            elif kind == "DOMAIN-SUFFIX":
                suffixes.add(domain_norm(value))
    kept, reasons = [], defaultdict(int)
    for raw in raw_rules:
        kind, _, value = raw.partition(",")
        kind, value = kind.strip().upper(), domain_norm(value)
        if kind not in DOMAIN_TYPES:
            reasons["non_domain"] += 1
            continue
        if not value or "." not in value:
            reasons["invalid"] += 1
            continue
        if any(value == d or value.endswith("." + d) for d in CHINA_EXPLICIT_DENY):
            reasons["explicit_deny"] += 1
            continue
        if value.rsplit(".", 1)[-1] in excluded_tlds:
            reasons["foreign_tld"] += 1
            continue
        labels = value.split(".")
        if (kind == "DOMAIN" and value in exact) or any(
                ".".join(labels[i:]) in suffixes for i in range(len(labels))):
            reasons["proxy_category_overlap"] += 1
            continue
        kept.append(f"{kind},{value}")
    safe = list(dict.fromkeys(kept))
    # 回归：海外域名与宽根后缀不得进入 china 直连
    for rule in safe:
        kind, value = rule.split(",", 1)
        if kind == "DOMAIN-SUFFIX" and value in {"com", "net", "org", "edu", "gov", "mil"}:
            raise EngineError(f"china 回归检查失败：宽根后缀 {rule}")
        for domain in CHINA_FORBIDDEN_REGRESSION:
            if (kind == "DOMAIN" and value == domain) or (
                    kind == "DOMAIN-SUFFIX" and (domain == value or domain.endswith("." + value))):
                raise EngineError(f"china 回归检查失败：海外域名 {domain} 被 {rule} 覆盖")
    return safe, dict(reasons)


def guard_china_sources(scfg):
    china = scfg.get("sources", {}).get("china", {})
    urls = [s.get("url", "") for srcs in china.values() for s in srcs]
    if set(china) != {"domains"} or set(urls) != ALLOWED_CHINA_SOURCES or len(urls) != 2:
        raise EngineError("china 上游必须是且仅是两个批准源（见 ALLOWED_CHINA_SOURCES）")


def load_categories(scfg, timeout, max_bytes):
    categories = {}
    for category, items in scfg["sources"].items():
        categories[category] = {}
        for name, sources in items.items():
            rules = []
            for source in sources:
                data = fetch(source["url"], timeout, max_bytes)
                parsed = parse_rules(data.decode("utf-8-sig", "replace"),
                                     source.get("policy"))
                if not parsed:
                    raise EngineError(f"上游解析为空：{source['url']}")
                rules += parsed
            categories[category][name] = list(dict.fromkeys(rules))
    for path, rules in scfg.get("custom", {}).items():
        category, name = path[:-len(".list")].split("/")
        categories.setdefault(category, {})[name] = list(
            dict.fromkeys(categories.get(category, {}).get(name, []) + rules))
    return categories


def apply_ai_filters(rules, cfg):
    blocked = {d.strip().lower() for d in cfg.get("exclude", []) + cfg.get("not_in_ai", [])}
    exact_only = {d.strip().lower() for d in cfg.get("exclude_exact_only", [])}
    whitelist = set(cfg.get("whitelist", []))
    kept, removed = [], []
    for rule in rules:
        domain = rule_domain(rule)
        hit = domain is not None and any(
            domain == d or (d not in exact_only and domain.endswith("." + d))
            for d in blocked)
        (removed if hit and rule not in whitelist else kept).append(rule)
    return kept, sorted(set(removed))


def build_groups():
    scfg = json.loads((ROOT / "config/sources.json").read_text(encoding="utf-8"))
    pcfg = json.loads((ROOT / "config/priority.json").read_text(encoding="utf-8"))
    gcfg = json.loads((ROOT / "config/groups.json").read_text(encoding="utf-8"))
    timeout = scfg.get("source_timeout", 30)
    max_bytes = scfg.get("max_bytes", 10485760)
    guard_china_sources(scfg)

    categories = load_categories(scfg, timeout, max_bytes)
    raw_china = list(categories["china"]["domains"])
    raw_netflix_ip = {r for r in categories["streaming"]["netflix"]
                      if r.startswith(("IP-CIDR,", "IP-CIDR6,"))}
    proxy_order = [c for c in pcfg["category_order"] if c in PROXY_CATEGORIES]
    report = {"policy_consistency": apply_policy_consistency(categories, scfg, proxy_order)}

    # 精确冲突裁决：priority.json 顺序在前者胜
    seen, compiled = set(), {}
    for category in pcfg["category_order"]:
        union = set()
        for rules in categories.get(category, {}).values():
            union.update(rules)
        compiled[category] = union - seen
        seen.update(compiled[category])

    # post_filter
    compiled["ai"] = {r for r in compiled["ai"] if r not in AI_REMOVE_EXACT
                      and not (r.startswith("DOMAIN,")
                               and r.split(",", 1)[1].endswith(AI_REMOVE_SUFFIX))}
    compiled["global"] -= GLOBAL_REMOVE_EXACT
    compiled["streaming"] -= raw_netflix_ip

    # TikTok 拆分：social/tiktok 原子集独立成组，其余 social 留 proxy 侧
    dedicated = set(categories["social"]["tiktok"])
    if not dedicated:
        raise EngineError("TikTok 规则集为空")
    compiled["tiktok"] = dedicated
    compiled["social"] -= dedicated

    # china 清洗（以原始 china 集为准，与旧流水线一致）
    safe_china, reasons = sanitize_china(raw_china, compiled, timeout, max_bytes)
    compiled["china"] = set(safe_china)
    report["china_sanitize"] = {"input": len(raw_china), "output": len(safe_china),
                                "removed": reasons}

    groups = {"ai": set(compiled["ai"]), "tiktok": set(compiled["tiktok"]),
              "china": set(compiled["china"]), "reject": set(compiled["reject"]),
              "proxy": set()}
    for name in ("global", "social", "gaming", "shopping", "developer",
                 "service", "streaming"):
        groups["proxy"] |= compiled[name]

    for group, cfg in gcfg["groups"].items():
        for source in cfg.get("remote_sources", []):
            data = fetch(source["url"], source.get("timeout_seconds", 60),
                         source.get("max_bytes", 33554432))
            if source.get("format") == "adguard":
                # AdGuard DNS filter 格式：||域名^ 拦截、@@||域名^ 例外放行。
                # 只收严格域名/IP 行，通配符/正则/$badfilter 跳过；例外域名
                # 从本组精确摘除同名规则（AdGuard 官方白名单，防误杀）。
                rules, exceptions = [], set()
                for line in data.decode("utf-8-sig", "replace").splitlines():
                    line = line.strip()
                    m = re.match(r"^(@@)?\|\|([a-z0-9.-]+)\^(\$important|\|)?$", line)
                    if not m:
                        continue
                    domain = m.group(2).strip(".")
                    if not domain or "." not in domain:
                        continue
                    if m.group(1):
                        exceptions.add(domain)
                    elif re.fullmatch(r"(\d{1,3}\.){3}\d{1,3}", domain):
                        rules.append(f"IP-CIDR,{domain}/32")
                    else:
                        rules.append(f"DOMAIN-SUFFIX,{domain}")
                for domain in exceptions:
                    groups[group].discard(f"DOMAIN-SUFFIX,{domain}")
                    groups[group].discard(f"DOMAIN,{domain}")
                rules = [r for r in rules
                         if r.split(",", 1)[1] not in exceptions]
                report.setdefault("adguard_exceptions", {})[group] = len(exceptions)
            else:
                # 远程大源统一走 parse_rules（兼容上游改 Clash YAML 列表格式）
                only = {x.upper() for x in source.get("only_types", [])}
                rules = [r for r in parse_rules(
                    data.decode("utf-8-sig", "replace"))
                    if not only or r.split(",", 1)[0] in only]
            if len(set(rules)) < source.get("min_rules", 1):
                raise EngineError(
                    f"远程源 {source.get('name', source['url'])} 条数低于 min_rules")
            report.setdefault("remote_sources", {})[source.get("name", source["url"])] = \
                len(set(rules))
            groups[group].update(rules)
        groups[group].update(cfg.get("extra_rules", []))
        groups[group] -= set(cfg.get("remove_rules", []))

    kept, removed = apply_ai_filters(sorted(groups["ai"]), gcfg)
    groups["ai"] = set(kept)
    report["ai_removed_by_exclude"] = removed

    seen, final = set(), {}
    for group in gcfg["priority"]:
        # 性能优化：IP 类规则加 no-resolve，域名请求不再为匹配 IP-CIDR
        # 触发本地 DNS 预解析（此前 reject 在最前，492 条 IP-CIDR 无
        # no-resolve，每个新域名都要先经代理 DoH 解析，整体变慢）；
        # IP 直连请求仍可命中。URL-REGEX/USER-AGENT 无 MITM 时基本
        # 不生效且逐连接正则匹配开销大，proxy 组内与 FINAL 同策略
        # 更是纯开销，直接丢弃。Xray 编译本就忽略这两类。
        cleaned = set()
        for rule in groups[group] - seen:
            kind = rule.split(",", 1)[0].strip().upper()
            if kind in ("URL-REGEX", "USER-AGENT"):
                continue
            # proxy 整段 TLD 与 FINAL 同策略，删之不改变走向，只减匹配量
            if group == "proxy" and kind == "DOMAIN-SUFFIX" and "." not in rule.split(",", 1)[1].strip():
                continue
            if kind in ("IP-CIDR", "IP-CIDR6", "IP-ASN") and not rule.rstrip().endswith("no-resolve"):
                rule = rule.rstrip() + ",no-resolve"
            cleaned.add(rule)
        # 组内去冗余：已被同组父后缀覆盖的子域名/子后缀删除，走向不变
        suffixes = {r.split(",", 1)[1].strip().lower() for r in cleaned
                    if r.split(",", 1)[0].strip().upper() == "DOMAIN-SUFFIX"}
        def _covered(rule):
            kind, _, value = rule.partition(",")
            if kind.strip().upper() not in ("DOMAIN", "DOMAIN-SUFFIX"):
                return False
            labels = value.strip().lower().split(".")
            return any(".".join(labels[i:]) in suffixes
                       for i in range(1, len(labels) - 1))
        cleaned = {r for r in cleaned if not _covered(r)}
        final[group] = sorted(cleaned)
        seen.update(groups[group])
    for group in gcfg["priority"]:
        min_count = gcfg["groups"][group].get("min_count", DEFAULT_MIN_COUNT.get(group, 1))
        if len(final[group]) < min_count:
            raise EngineError(f"{group} 组 {len(final[group])} 条低于 min_count={min_count}，拒绝落盘")
        parts = gcfg["groups"][group].get("split_parts", 1)
        if not isinstance(parts, int) or isinstance(parts, bool) or parts < 1:
            raise EngineError(f"{group} 组 split_parts 无效：{parts!r}")
    return gcfg, final, report


def main():
    gcfg, final, report = build_groups()
    outdir = ROOT / "rules/refactor"
    outdir.mkdir(parents=True, exist_ok=True)
    tags = {}
    for group in gcfg["priority"]:
        lst = final[group]
        (outdir / f"{group}.list").write_text(
            f"# Group-Rule refactor: {group}\n" + "\n".join(lst) + "\n", encoding="utf-8")
        tags[group] = {"shadowrocket": f"rules/refactor/{group}.list",
                       "xray": f"geosite:{gcfg['groups'][group]['xray_tag']}",
                       "policy": gcfg["groups"][group]["policy"],
                       "count": len(lst)}
        parts = gcfg["groups"][group].get("split_parts", 1)
        if parts > 1:
            base, extra = divmod(len(lst), parts)
            start, part_paths = 0, []
            for index in range(parts):
                size = base + (1 if index < extra else 0)
                chunk = lst[start:start + size]
                start += size
                name = f"{group}-{index + 1}.list"
                (outdir / name).write_text(
                    f"# Group-Rule refactor: {group} part {index + 1}/{parts}\n"
                    + "\n".join(chunk) + "\n", encoding="utf-8")
                part_paths.append(f"rules/refactor/{name}")
            tags[group]["shadowrocket_parts"] = part_paths
    (outdir / "route-tags.json").write_text(
        json.dumps(tags, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (outdir / "source-hashes.json").write_text(
        json.dumps(SOURCE_HASHES, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8")
    # 落盘后核对分片拼接与完整文件一致
    def load(path):
        return [l.strip() for l in path.read_text(encoding="utf-8").splitlines()
                if l.strip() and not l.startswith("#")]
    for group, tag in tags.items():
        written = load(outdir / f"{group}.list")
        if len(written) != tag["count"] or len(set(written)) != tag["count"]:
            raise EngineError(f"{group} 条数核对不一致")
        if "shadowrocket_parts" in tag:
            sharded = []
            for part_path in tag["shadowrocket_parts"]:
                sharded += load(ROOT / part_path)
            if sharded != written:
                raise EngineError(f"{group} 分片拼接与完整文件不一致")
    report["groups"] = {g: t["count"] for g, t in tags.items()}
    print(json.dumps(report, ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except EngineError as exc:
        print(f"group_engine: {exc}", file=sys.stderr)
        sys.exit(1)
