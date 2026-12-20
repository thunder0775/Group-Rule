#!/usr/bin/env python3
"""Merge Group-Rule lists into Xray-compatible geosite.dat and geoip.dat."""
from __future__ import annotations
import argparse, hashlib, ipaddress, json, sys
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Iterator

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_OUTPUT = ROOT / "rules" / "xray"

@dataclass(frozen=True)
class Source:
    code: str
    path: str

SOURCES = (
    Source("gr-reject", "rules/compiled/reject.list"),
    Source("gr-china", "rules/compiled/china.list"),
    Source("gr-ai-openai", "rules/atomic/ai/openai.list"),
    Source("gr-ai-anthropic", "rules/atomic/ai/anthropic.list"),
    Source("gr-ai-gemini", "rules/atomic/ai/gemini.list"),
    Source("gr-ai-copilot", "rules/atomic/ai/copilot.list"),
    Source("gr-ai-xai", "rules/atomic/ai/xai.list"),
    Source("gr-ai-meta", "rules/atomic/ai/meta.list"),
    Source("gr-ai-perplexity", "rules/atomic/ai/perplexity.list"),
    Source("gr-tiktok", "rules/compiled/tiktok.list"),
    Source("gr-streaming", "rules/compiled/streaming.list"),
    Source("gr-gaming", "rules/compiled/gaming.list"),
    Source("gr-developer", "rules/compiled/developer.list"),
    Source("gr-social", "rules/compiled/social.list"),
    Source("gr-shopping", "rules/compiled/shopping.list"),
    Source("gr-service", "rules/compiled/service.list"),
    Source("gr-global", "rules/compiled/global.list"),
)

DOMAIN_SUBSTR, DOMAIN_REGEX, DOMAIN_DOMAIN, DOMAIN_FULL = 0, 1, 2, 3
DOMAIN_TYPES = {"DOMAIN": DOMAIN_FULL, "DOMAIN-SUFFIX": DOMAIN_DOMAIN, "DOMAIN-KEYWORD": DOMAIN_SUBSTR}
UNSUPPORTED_TYPES = {"URL-REGEX", "USER-AGENT"}

class CompileError(RuntimeError):
    pass

def varint(value: int) -> bytes:
    if value < 0:
        raise ValueError("protobuf varint must be non-negative")
    out = bytearray()
    while value > 0x7F:
        out.append((value & 0x7F) | 0x80)
        value >>= 7
    out.append(value)
    return bytes(out)

def field_varint(number: int, value: int) -> bytes:
    return varint((number << 3) | 0) + varint(value)

def field_bytes(number: int, value: bytes) -> bytes:
    return varint((number << 3) | 2) + varint(len(value)) + value

def iter_wire_fields(data: bytes) -> Iterator[tuple[int, int, int | bytes]]:
    index = 0
    def read_varint() -> int:
        nonlocal index
        value = shift = 0
        while True:
            if index >= len(data) or shift >= 70:
                raise CompileError("truncated or malformed protobuf varint")
            byte = data[index]
            index += 1
            value |= (byte & 0x7F) << shift
            if byte < 0x80:
                return value
            shift += 7
    while index < len(data):
        key = read_varint()
        number, wire = key >> 3, key & 7
        if number == 0:
            raise CompileError("invalid protobuf field number 0")
        if wire == 0:
            value: int | bytes = read_varint()
        elif wire == 1:
            if index + 8 > len(data): raise CompileError("truncated protobuf fixed64")
            value = data[index:index + 8]; index += 8
        elif wire == 2:
            size = read_varint()
            if index + size > len(data): raise CompileError("truncated protobuf bytes field")
            value = data[index:index + size]; index += size
        elif wire == 5:
            if index + 4 > len(data): raise CompileError("truncated protobuf fixed32")
            value = data[index:index + 4]; index += 4
        else:
            raise CompileError(f"unsupported protobuf wire type {wire}")
        yield number, wire, value

def extract_codes(blob: bytes) -> set[str]:
    codes: set[str] = set()
    for field, wire, payload in iter_wire_fields(blob):
        if field != 1 or wire != 2 or not isinstance(payload, bytes):
            continue
        for f2, w2, v2 in iter_wire_fields(payload):
            if f2 == 1 and w2 == 2 and isinstance(v2, bytes):
                try: codes.add(v2.decode("utf-8").upper())
                except UnicodeDecodeError as exc: raise CompileError("invalid category code encoding") from exc
                break
    return codes

def normalize_domain(kind: str, value: str, path: Path, line_no: int) -> str:
    value = value.strip().lower().rstrip(".")
    if not value or any(ch.isspace() for ch in value) or "," in value:
        raise CompileError(f"{path}:{line_no}: invalid {kind} value {value!r}")
    if value.startswith(("http://", "https://")) or "/" in value:
        raise CompileError(f"{path}:{line_no}: {kind} expects host/keyword, got {value!r}")
    try: value.encode("ascii")
    except UnicodeEncodeError as exc: raise CompileError(f"{path}:{line_no}: domain must be IDNA ASCII: {value!r}") from exc
    return value

def parse_list(path: Path, display_path: str) -> tuple[dict[str, Any], dict[str, Any]]:
    if not path.is_file(): raise CompileError(f"required source is missing: {path}")
    domains = {DOMAIN_SUBSTR: [], DOMAIN_DOMAIN: [], DOMAIN_FULL: []}
    seen_domains = {kind: set() for kind in domains}
    cidrs: list[str] = []
    seen_cidrs: set[str] = set()
    ignored: list[str] = []
    ignored_types: Counter[str] = Counter()
    source_count = 0
    for line_no, raw in enumerate(path.read_text(encoding="utf-8-sig").splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith("#"): continue
        source_count += 1
        kind, comma, tail = line.partition(",")
        kind = kind.strip().upper()
        if not comma: raise CompileError(f"{path}:{line_no}: missing comma: {line}")
        parts = [part.strip() for part in tail.split(",")]
        value = parts[0] if parts else ""
        if not value: raise CompileError(f"{path}:{line_no}: empty {kind} value")
        if kind in DOMAIN_TYPES:
            domain_type = DOMAIN_TYPES[kind]
            domain = normalize_domain(kind, value, path, line_no)
            if domain not in seen_domains[domain_type]:
                domains[domain_type].append(domain); seen_domains[domain_type].add(domain)
        elif kind in {"IP-CIDR", "IP-CIDR6"}:
            try: network = ipaddress.ip_network(value, strict=False)
            except ValueError as exc: raise CompileError(f"{path}:{line_no}: invalid CIDR {value!r}: {exc}") from exc
            # Accept either family in either CIDR rule type. Upstream lists
            # occasionally carry IPv6 in IP-CIDR; Xray GeoIP identifies family
            # from the packed address length, not from the source rule label.
            canonical = str(network)
            if canonical not in seen_cidrs:
                cidrs.append(canonical); seen_cidrs.add(canonical)
        elif kind in UNSUPPORTED_TYPES:
            ignored.append(f"{display_path}:{line_no}: {line}"); ignored_types[kind] += 1
        else:
            raise CompileError(f"{path}:{line_no}: unknown rule type {kind!r}; refusing to publish")
    domain_count = sum(len(items) for items in domains.values())
    if domain_count == 0 and not cidrs: raise CompileError(f"no Xray-compatible rules found in {path}")
    stats = {
        "source": display_path, "source_rule_count": source_count, "domain_rule_count": domain_count,
        "domain_by_type": {str(k): len(v) for k, v in domains.items() if v},
        "ip_cidr_count": len(cidrs), "compiled_rule_count": domain_count + len(cidrs),
        "ignored_rule_count": len(ignored), "ignored_by_type": dict(sorted(ignored_types.items())),
        "ignored_rules": ignored,
    }
    return {"domains": domains, "cidrs": cidrs}, stats

def build_domain(domain_type: int, value: str) -> bytes:
    return field_varint(1, domain_type) + field_bytes(2, value.encode("utf-8"))

def build_geosite(code: str, domains: dict[int, list[str]]) -> bytes:
    msg = field_bytes(1, code.upper().encode("ascii"))
    for domain_type, values in domains.items():
        for value in values: msg += field_bytes(2, build_domain(domain_type, value))
    return msg

def build_cidr(value: str) -> bytes:
    network = ipaddress.ip_network(value, strict=False)
    return field_bytes(1, network.network_address.packed) + field_varint(2, network.prefixlen)

def build_geoip(code: str, cidrs: list[str]) -> bytes:
    msg = field_bytes(1, code.upper().encode("ascii"))
    for cidr in cidrs: msg += field_bytes(2, build_cidr(cidr))
    return msg

def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""): digest.update(chunk)
    return digest.hexdigest()

def sum_counters(items: Any) -> Counter[str]:
    result: Counter[str] = Counter()
    for item in items: result.update(item)
    return result

def compile_all(root: Path, base_geosite: Path, base_geoip: Path, output: Path) -> dict[str, Any]:
    geosite_base, geoip_base = base_geosite.read_bytes(), base_geoip.read_bytes()
    if len(geosite_base) < 8 or len(geoip_base) < 8: raise CompileError("base Xray geodata file is too small")
    geosite_codes, geoip_codes = extract_codes(geosite_base), extract_codes(geoip_base)
    if "CN" not in geosite_codes or "CN" not in geoip_codes:
        raise CompileError("base geodata must retain standard CN geosite and geoip entries")
    new_geosite, new_geoip = bytearray(geosite_base), bytearray(geoip_base)
    categories, ignored_all = {}, []
    total_source = total_compiled = total_ignored = 0
    geosite_tags, geoip_tags = [], []
    for source in SOURCES:
        parsed, stats = parse_list(root / source.path, source.path)
        code = source.code.upper()
        if code in geosite_codes: raise CompileError(f"base geosite.dat already contains {code}")
        if code in geoip_codes and parsed["cidrs"]: raise CompileError(f"base geoip.dat already contains {code}")
        new_geosite += field_bytes(1, build_geosite(code, parsed["domains"]))
        geosite_tags.append(source.code)
        if parsed["cidrs"]:
            new_geoip += field_bytes(1, build_geoip(code, parsed["cidrs"]))
            geoip_tags.append(source.code)
        categories[source.code] = stats
        ignored_all.extend(stats["ignored_rules"])
        total_source += stats["source_rule_count"]
        total_compiled += stats["compiled_rule_count"]
        total_ignored += stats["ignored_rule_count"]
    output.mkdir(parents=True, exist_ok=True)
    geosite_path, geoip_path = output / "geosite.dat", output / "geoip.dat"
    geosite_path.write_bytes(new_geosite); geoip_path.write_bytes(new_geoip)
    final_geosite, final_geoip = extract_codes(geosite_path.read_bytes()), extract_codes(geoip_path.read_bytes())
    for tag in geosite_tags:
        if tag.upper() not in final_geosite: raise CompileError(f"geosite tag verification failed: {tag}")
    for tag in geoip_tags:
        if tag.upper() not in final_geoip: raise CompileError(f"geoip tag verification failed: {tag}")
    report = {
        "format": "Xray GeoSiteList / GeoIPList protobuf",
        "base_geosite": base_geosite.name, "base_geoip": base_geoip.name,
        "base_geosite_categories": len(geosite_codes), "base_geoip_categories": len(geoip_codes),
        "added_geosite_categories": geosite_tags, "added_geoip_categories": geoip_tags,
        "source_rule_count": total_source, "compiled_rule_count": total_compiled,
        "ignored_rule_count": total_ignored,
        "ignored_by_type": dict(sorted(sum_counters(Counter(v["ignored_by_type"]) for v in categories.values()).items())),
        "geosite_size_bytes": geosite_path.stat().st_size, "geoip_size_bytes": geoip_path.stat().st_size,
        "geosite_sha256": sha256_file(geosite_path), "geoip_sha256": sha256_file(geoip_path),
        "categories": categories,
    }
    (output / "compile-report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (output / "unsupported-rules.txt").write_text("\n".join([
        "# Xray cannot route these Shadowrocket rule types equivalently.",
        "# URL-REGEX matches URLs, not only hosts; USER-AGENT is not a routing matcher.",
        "# Original .list files remain unchanged. These lines are reported, not converted.",
        *ignored_all,
    ]) + "\n", encoding="utf-8")
    route_tags = {
        "note": "Domain and IP matchers must be separate Xray routing rules. Different attributes in one Xray rule are ANDed.",
        "categories": [
            {"name": s.code, "domain": f"geosite:{s.code}",
             "ip": f"geoip:{s.code}" if s.code in geoip_tags else None, "source": s.path}
            for s in SOURCES
        ],
    }
    (output / "route-tags.json").write_text(json.dumps(route_tags, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (output / "SHA256SUMS").write_text(
        f"{report['geosite_sha256']}  geosite.dat\n{report['geoip_sha256']}  geoip.dat\n", encoding="ascii")
    return report

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--base-geosite", type=Path, required=True)
    parser.add_argument("--base-geoip", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()
    try:
        report = compile_all(args.root.resolve(), args.base_geosite.resolve(), args.base_geoip.resolve(), args.output_dir.resolve())
    except (OSError, UnicodeError, CompileError, ValueError) as exc:
        print(f"[Xray geodata] ERROR: {exc}", file=sys.stderr); return 1
    print(f"[Xray geodata] source={report['source_rule_count']} compiled={report['compiled_rule_count']} ignored={report['ignored_rule_count']} geosite={report['geosite_size_bytes']}B geoip={report['geoip_size_bytes']}B")
    for name, stats in report["categories"].items():
        skipped = ", ".join(f"{k}={v}" for k,v in stats["ignored_by_type"].items()) or "none"
        print(f"  {name}: compiled={stats['compiled_rule_count']} ignored={stats['ignored_rule_count']} ({skipped})")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
