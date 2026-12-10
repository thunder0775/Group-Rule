#!/usr/bin/env python3
"""Compile Group-Rule .list categories into native Xray geosite/geoip DAT files.

The output files are protobuf-encoded GeoSiteList / GeoIPList messages using
Xray's common/geodata/geodat.proto schema. No third-party Python dependencies
are required. Original Shadowrocket .list files are never modified.
"""
from __future__ import annotations

import argparse
import ipaddress
import json
import os
import tempfile
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_OUTPUT_DIR = ROOT / "rules" / "xray"


@dataclass(frozen=True)
class RuleSetSource:
    name: str
    path: str


# Keep the exact category order used by config/priority.json.
RULESET_SOURCES: tuple[RuleSetSource, ...] = (
    RuleSetSource("reject", "rules/compiled/reject.list"),
    RuleSetSource("china", "rules/compiled/china.list"),
    RuleSetSource("ai", "rules/compiled/ai.list"),
    RuleSetSource("tiktok", "rules/compiled/tiktok.list"),
    RuleSetSource("streaming", "rules/compiled/streaming.list"),
    RuleSetSource("gaming", "rules/compiled/gaming.list"),
    RuleSetSource("developer", "rules/compiled/developer.list"),
    RuleSetSource("social", "rules/compiled/social.list"),
    RuleSetSource("shopping", "rules/compiled/shopping.list"),
    RuleSetSource("service", "rules/compiled/service.list"),
    RuleSetSource("global", "rules/compiled/global.list"),
)

# Xray common/geodata/geodat.proto: Domain.Type
DOMAIN_TYPES = {
    "DOMAIN-KEYWORD": 0,  # Substr
    "DOMAIN-SUFFIX": 2,   # Domain (apex + subdomains)
    "DOMAIN": 3,          # Full
}
IP_RULE_TYPES = {"IP-CIDR", "IP-CIDR6"}
UNSUPPORTED_TYPES = {"URL-REGEX", "USER-AGENT"}


class CompileError(RuntimeError):
    """Raised when an input cannot be translated without changing semantics."""


def _varint(value: int) -> bytes:
    if value < 0:
        raise ValueError("protobuf varint cannot be negative")
    out = bytearray()
    while value > 0x7F:
        out.append((value & 0x7F) | 0x80)
        value >>= 7
    out.append(value)
    return bytes(out)


def _field_varint(number: int, value: int) -> bytes:
    return _varint((number << 3) | 0) + _varint(value)


def _field_bytes(number: int, value: bytes) -> bytes:
    return _varint((number << 3) | 2) + _varint(len(value)) + value


def _protobuf_string(number: int, value: str) -> bytes:
    return _field_bytes(number, value.encode("utf-8"))


def _encode_domain(domain_type: int, value: str) -> bytes:
    # Enum value 0 (Substr) is the proto3 default and may be omitted.
    encoded = b"" if domain_type == 0 else _field_varint(1, domain_type)
    return encoded + _protobuf_string(2, value)


def _encode_geosite(code: str, domains: Iterable[tuple[int, str]]) -> bytes:
    body = _protobuf_string(1, code)
    for domain_type, value in domains:
        body += _field_bytes(2, _encode_domain(domain_type, value))
    return body


def _encode_geosite_list(entries: Iterable[tuple[str, list[tuple[int, str]]]]) -> bytes:
    return b"".join(_field_bytes(1, _encode_geosite(code, domains)) for code, domains in entries)


def _encode_cidr(network: ipaddress._BaseNetwork) -> bytes:
    # Xray CIDR: bytes ip = 1; uint32 prefix = 2.
    return _field_bytes(1, network.network_address.packed) + _field_varint(2, network.prefixlen)


def _encode_geoip(code: str, networks: Iterable[ipaddress._BaseNetwork]) -> bytes:
    body = _protobuf_string(1, code)
    for network in networks:
        body += _field_bytes(2, _encode_cidr(network))
    return body


def _encode_geoip_list(entries: Iterable[tuple[str, list[ipaddress._BaseNetwork]]]) -> bytes:
    return b"".join(_field_bytes(1, _encode_geoip(code, networks)) for code, networks in entries)


def _normalise_domain(rule_type: str, value: str, source: Path, line_no: int) -> str:
    value = value.strip().lower().rstrip(".")
    if not value:
        raise CompileError(f"{source}:{line_no}: empty {rule_type} value")
    if any(ch.isspace() for ch in value) or "," in value:
        raise CompileError(f"{source}:{line_no}: malformed {rule_type} value: {value!r}")
    if rule_type in {"DOMAIN", "DOMAIN-SUFFIX"} and value.startswith("."):
        value = value.lstrip(".")
    if rule_type in {"DOMAIN", "DOMAIN-SUFFIX"} and not value:
        raise CompileError(f"{source}:{line_no}: empty domain after normalisation")
    return value


def parse_list_file(path: Path, display_path: str | None = None) -> tuple[list[tuple[int, str]], list[ipaddress._BaseNetwork], dict, list[str]]:
    if not path.is_file():
        raise CompileError(f"required source file does not exist: {path}")

    domains: list[tuple[int, str]] = []
    networks: list[ipaddress._BaseNetwork] = []
    seen_domains: set[tuple[int, str]] = set()
    seen_networks: set[str] = set()
    ignored: list[str] = []
    ignored_types: Counter[str] = Counter()
    input_types: Counter[str] = Counter()
    source_rule_count = 0

    for line_no, raw in enumerate(path.read_text(encoding="utf-8-sig").splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        source_rule_count += 1
        rule_type, comma, remainder = line.partition(",")
        rule_type = rule_type.strip().upper()
        if not comma:
            raise CompileError(f"{path}:{line_no}: missing comma in rule: {line[:200]}")
        input_types[rule_type] += 1

        # These rule types do not have equivalent Xray geodata semantics.
        if rule_type in UNSUPPORTED_TYPES:
            ignored.append(f"{display_path or path.name}:{line_no}: {line}")
            ignored_types[rule_type] += 1
            continue

        if rule_type in DOMAIN_TYPES:
            value = _normalise_domain(rule_type, remainder, path, line_no)
            item = (DOMAIN_TYPES[rule_type], value)
            if item not in seen_domains:
                domains.append(item)
                seen_domains.add(item)
            continue

        if rule_type in IP_RULE_TYPES:
            parts = [part.strip() for part in remainder.split(",")]
            value = parts[0] if parts else ""
            if len(parts) > 1:
                # Clash modifiers have no metadata field in Xray's GeoIP DAT.
                raise CompileError(
                    f"{path}:{line_no}: IP rule modifiers cannot be represented in Xray DAT: {line}"
                )
            try:
                network = ipaddress.ip_network(value, strict=False)
            except ValueError as exc:
                raise CompileError(f"{path}:{line_no}: invalid IP network {value!r}: {exc}") from exc
            if rule_type == "IP-CIDR6" and network.version != 6:
                raise CompileError(f"{path}:{line_no}: IP-CIDR6 requires IPv6: {value}")
            canonical = str(network)
            if canonical not in seen_networks:
                networks.append(network)
                seen_networks.add(canonical)
            continue

        raise CompileError(
            f"{path}:{line_no}: unsupported rule type {rule_type!r}; refusing to publish"
        )

    if not domains and not networks:
        raise CompileError(f"no Xray-compatible rules found in {path}")

    stats = {
        "source_rule_count": source_rule_count,
        "domain_rule_count": len(domains),
        "ip_rule_count": len(networks),
        "compiled_rule_count": len(domains) + len(networks),
        "compiled_domain_types": {
            "DOMAIN-KEYWORD": sum(1 for kind, _ in domains if kind == 0),
            "DOMAIN-SUFFIX": sum(1 for kind, _ in domains if kind == 2),
            "DOMAIN": sum(1 for kind, _ in domains if kind == 3),
        },
        "compiled_ip_families": {
            "ipv4": sum(1 for network in networks if network.version == 4),
            "ipv6": sum(1 for network in networks if network.version == 6),
        },
        "ignored_rule_count": len(ignored),
        "ignored_by_type": dict(sorted(ignored_types.items())),
        "input_by_type": dict(sorted(input_types.items())),
    }
    return domains, networks, stats, ignored


def compile_all(root: Path, output_dir: Path, sources: Iterable[RuleSetSource] = RULESET_SOURCES) -> dict:
    geosite_entries: list[tuple[str, list[tuple[int, str]]]] = []
    geoip_entries: list[tuple[str, list[ipaddress._BaseNetwork]]] = []
    category_report: dict[str, dict] = {}
    all_ignored: list[str] = []
    seen_codes: set[str] = set()

    for item in sources:
        code = f"GR-{item.name}".upper()
        if code in seen_codes:
            raise CompileError(f"duplicate Xray category code: {code}")
        seen_codes.add(code)
        source_path = root / item.path
        domains, networks, stats, ignored = parse_list_file(source_path, item.path)
        if domains:
            geosite_entries.append((code, domains))
        if networks:
            geoip_entries.append((code, networks))
        stats.update({
            "source": item.path,
            "geosite_code": code if domains else None,
            "geoip_code": code if networks else None,
        })
        category_report[item.name] = stats
        all_ignored.extend(ignored)

    geosite_bytes = _encode_geosite_list(geosite_entries)
    geoip_bytes = _encode_geoip_list(geoip_entries)
    if not geosite_bytes:
        raise CompileError("geosite output would be empty")
    if not geoip_bytes:
        raise CompileError("geoip output would be empty")

    ignored_counts: Counter[str] = Counter()
    for category in category_report.values():
        ignored_counts.update(category["ignored_by_type"])

    report = {
        "format": "Xray geodata protobuf (common/geodata/geodat.proto)",
        "geosite_file": "gr-geosite.dat",
        "geoip_file": "gr-geoip.dat",
        "category_count": len(category_report),
        "geosite_category_count": len(geosite_entries),
        "geoip_category_count": len(geoip_entries),
        "source_rule_count": sum(v["source_rule_count"] for v in category_report.values()),
        "compiled_domain_rule_count": sum(v["domain_rule_count"] for v in category_report.values()),
        "compiled_ip_rule_count": sum(v["ip_rule_count"] for v in category_report.values()),
        "ignored_rule_count": sum(v["ignored_rule_count"] for v in category_report.values()),
        "ignored_by_type": dict(sorted(ignored_counts.items())),
        "geosite_size_bytes": len(geosite_bytes),
        "geoip_size_bytes": len(geoip_bytes),
        "categories": category_report,
        "routing_syntax": {
            "domain": "ext:gr-geosite.dat:GR-<CATEGORY>",
            "ip": "ext:gr-geoip.dat:GR-<CATEGORY>",
        },
        "notes": [
            "DOMAIN-SUFFIX maps to Xray Domain; DOMAIN maps to Full; DOMAIN-KEYWORD maps to Substr.",
            "IP-CIDR/IP-CIDR6 are stored in the corresponding GeoIP category.",
            "URL-REGEX and USER-AGENT are reported and skipped because their semantics are not representable as Xray geodata domains.",
        ],
    }

    output_dir.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".xray-dat-", dir=output_dir.parent) as temp:
        stage = Path(temp)
        (stage / "gr-geosite.dat").write_bytes(geosite_bytes)
        (stage / "gr-geoip.dat").write_bytes(geoip_bytes)
        (stage / "compile-report.json").write_text(
            json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        (stage / "unsupported-rules.txt").write_text(
            "\n".join(all_ignored) + ("\n" if all_ignored else ""), encoding="utf-8"
        )
        # Replace outputs only after every source parsed and both DAT files encoded.
        for name in ("gr-geosite.dat", "gr-geoip.dat", "compile-report.json", "unsupported-rules.txt"):
            os.replace(stage / name, output_dir / name)
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description="Compile Group-Rule lists into Xray geosite/geoip DAT files")
    parser.add_argument("--root", type=Path, default=ROOT, help="Group-Rule repository root")
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT_DIR, help="Output directory")
    args = parser.parse_args()
    try:
        report = compile_all(args.root.resolve(), args.output_dir.resolve())
    except (CompileError, OSError, ValueError) as exc:
        print(f"Xray DAT compile failed: {exc}")
        return 1
    print("Xray DAT compile: PASS")
    print(f"- geosite categories: {report['geosite_category_count']}")
    print(f"- geoip categories: {report['geoip_category_count']}")
    print(f"- domains: {report['compiled_domain_rule_count']}")
    print(f"- IP networks: {report['compiled_ip_rule_count']}")
    print(f"- unsupported rules: {report['ignored_rule_count']}")
    print(f"- outputs: {args.output_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
