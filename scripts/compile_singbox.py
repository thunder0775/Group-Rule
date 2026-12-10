#!/usr/bin/env python3
"""Compile Group-Rule .list files into sing-box remote SRS rule sets.

Original .list outputs are not modified. Only rules with exact sing-box
matches are converted; unsupported Shadowrocket rule types are reported.
"""
from __future__ import annotations

import argparse
import ipaddress
import json
import os
import shutil
import subprocess
import sys
import tempfile
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_OUTPUT_DIR = ROOT / "rules" / "singbox"
SING_BOX_VERSION = "1.14.4"
RULE_SET_SOURCE_VERSION = 2
UPDATE_INTERVAL = "1d"
RAW_BASE_URL = (
    "https://raw.githubusercontent.com/thunder0775/Group-Rule/main/rules/singbox"
)


@dataclass(frozen=True)
class RuleSetSource:
    name: str
    path: str


# v2rayN Domain entries use geosite:gr-<name>; v2rayN converts these to
# matching sing-box tags geosite-gr-<name>.
RULESET_SOURCES: tuple[RuleSetSource, ...] = (
    RuleSetSource("reject", "rules/compiled/reject.list"),
    RuleSetSource("china", "rules/compiled/china.list"),
    RuleSetSource("ai-openai", "rules/atomic/ai/openai.list"),
    RuleSetSource("ai-anthropic", "rules/atomic/ai/anthropic.list"),
    RuleSetSource("ai-gemini", "rules/atomic/ai/gemini.list"),
    RuleSetSource("ai-copilot", "rules/atomic/ai/copilot.list"),
    RuleSetSource("ai-xai", "rules/atomic/ai/xai.list"),
    RuleSetSource("tiktok", "rules/compiled/tiktok.list"),
    RuleSetSource("streaming", "rules/compiled/streaming.list"),
    RuleSetSource("gaming", "rules/compiled/gaming.list"),
    RuleSetSource("developer", "rules/compiled/developer.list"),
    RuleSetSource("social", "rules/compiled/social.list"),
    RuleSetSource("shopping", "rules/compiled/shopping.list"),
    RuleSetSource("service", "rules/compiled/service.list"),
    RuleSetSource("global", "rules/compiled/global.list"),
)

SUPPORTED_TYPES = {
    "DOMAIN": "domain",
    "DOMAIN-SUFFIX": "domain_suffix",
    "DOMAIN-KEYWORD": "domain_keyword",
    "IP-CIDR": "ip_cidr",
    "IP-CIDR6": "ip_cidr",
}
UNSUPPORTED_TYPES = {"URL-REGEX", "USER-AGENT"}


class RuleCompileError(RuntimeError):
    pass


def _normalise_domain(rule_type: str, value: str, source: Path, line_no: int) -> str:
    value = value.strip().lower().rstrip(".")
    if not value or any(ch.isspace() for ch in value) or "," in value:
        raise RuleCompileError(f"{source}:{line_no}: invalid {rule_type} value: {value!r}")
    if rule_type == "DOMAIN-SUFFIX" and not value.startswith("."):
        # The leading dot enforces label-boundary matching; the sing-box matcher
        # also matches the apex domain itself.
        value = "." + value
    return value


def parse_list_file(
    path: Path, display_path: str | None = None
) -> tuple[dict[str, list[str]], dict[str, Any]]:
    if not path.is_file():
        raise RuleCompileError(f"Required rule source does not exist: {path}")

    buckets: dict[str, list[str]] = {
        "domain": [],
        "domain_suffix": [],
        "domain_keyword": [],
        "ip_cidr": [],
    }
    seen: dict[str, set[str]] = {key: set() for key in buckets}
    ignored: list[str] = []
    ignored_types: Counter[str] = Counter()
    no_resolve_count = 0
    source_rule_count = 0

    for line_no, raw_line in enumerate(path.read_text(encoding="utf-8-sig").splitlines(), 1):
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        source_rule_count += 1
        rule_type, separator, remainder = line.partition(",")
        rule_type = rule_type.strip().upper()
        if not separator:
            raise RuleCompileError(f"{path}:{line_no}: missing comma: {line}")

        if rule_type in UNSUPPORTED_TYPES:
            ignored.append(f"{display_path or path.name}:{line_no}: {line}")
            ignored_types[rule_type] += 1
            continue

        target_field = SUPPORTED_TYPES.get(rule_type)
        if target_field is None:
            raise RuleCompileError(
                f"{path}:{line_no}: unsupported rule type {rule_type!r}; refusing to publish"
            )

        values = [item.strip() for item in remainder.split(",")]
        value = values[0] if values else ""
        if not value:
            raise RuleCompileError(f"{path}:{line_no}: empty {rule_type} value")

        if target_field == "ip_cidr":
            try:
                network = ipaddress.ip_network(value, strict=False)
            except ValueError as exc:
                raise RuleCompileError(
                    f"{path}:{line_no}: invalid {rule_type} network {value!r}: {exc}"
                ) from exc
            if rule_type == "IP-CIDR6" and network.version != 6:
                raise RuleCompileError(f"{path}:{line_no}: IP-CIDR6 must be IPv6: {value}")
            value = str(network)
            if any(item.lower() == "no-resolve" for item in values[1:]):
                no_resolve_count += 1
        else:
            value = _normalise_domain(rule_type, value, path, line_no)

        if value not in seen[target_field]:
            buckets[target_field].append(value)
            seen[target_field].add(value)

    rules = {key: value for key, value in buckets.items() if value}
    if not rules:
        raise RuleCompileError(f"No sing-box-compatible rules found in {path}")

    stats = {
        "source_rule_count": source_rule_count,
        "compiled_rule_count": sum(len(values) for values in rules.values()),
        "compiled_by_type": {key: len(value) for key, value in rules.items()},
        "ignored_by_type": dict(sorted(ignored_types.items())),
        "ignored_rule_count": len(ignored),
        "clash_no_resolve_flag_count": no_resolve_count,
        "ignored_rules": ignored,
    }
    return rules, stats


def _run_sing_box(binary: str, source_json: Path, output_srs: Path) -> None:
    command = [binary, "rule-set", "compile", "--output", str(output_srs), str(source_json)]
    result = subprocess.run(command, capture_output=True, text=True, check=False)
    if result.returncode != 0:
        details = (result.stderr or result.stdout).strip()
        raise RuleCompileError(
            f"sing-box rule-set compile failed for {source_json.name}: {details}"
        )
    if not output_srs.is_file() or output_srs.stat().st_size < 16:
        raise RuleCompileError(f"sing-box produced an empty/invalid SRS file: {output_srs}")


def sum_counters(counters: Any) -> Counter[str]:
    result: Counter[str] = Counter()
    for counter in counters:
        result.update(counter)
    return result


def compile_all(root: Path, output_dir: Path, sing_box: str) -> dict[str, Any]:
    binary = shutil.which(sing_box) if os.path.sep not in sing_box else sing_box
    if not binary or not Path(binary).is_file():
        raise RuleCompileError(f"sing-box compiler not found: {sing_box}")

    version_result = subprocess.run([binary, "version"], capture_output=True, text=True, check=False)
    version_text = (version_result.stdout + version_result.stderr).strip()
    if version_result.returncode != 0 or SING_BOX_VERSION not in version_text:
        raise RuleCompileError(
            f"Expected sing-box {SING_BOX_VERSION}; got {version_text or 'no version output'}"
        )

    output_dir.parent.mkdir(parents=True, exist_ok=True)
    output_dir.mkdir(parents=True, exist_ok=True)
    categories: dict[str, Any] = {}
    custom_rulesets: list[dict[str, str]] = []
    all_ignored: list[str] = []
    total_source = total_compiled = total_ignored = 0

    # Build in a staging directory. Existing SRS files stay intact if any
    # source validation or sing-box compile fails.
    with tempfile.TemporaryDirectory(prefix=".singbox-build-", dir=output_dir.parent) as temp_name:
        staging = Path(temp_name)
        compiled_files: list[tuple[Path, Path]] = []

        for item in RULESET_SOURCES:
            source_path = root / item.path
            parsed_rules, stats = parse_list_file(source_path, item.path)
            if stats["clash_no_resolve_flag_count"]:
                raise RuleCompileError(
                    f"{source_path}: found Clash no-resolve flags; sing-box SRS has no "
                    "per-rule equivalent, refusing to publish a behavior-changing set"
                )

            tag = f"geosite-gr-{item.name}"
            source_json = staging / f"{item.name}.json"
            output_srs = staging / f"gr-{item.name}.srs"
            source_payload = {"version": RULE_SET_SOURCE_VERSION, "rules": [parsed_rules]}
            source_json.write_text(
                json.dumps(source_payload, ensure_ascii=False, indent=2) + "\n",
                encoding="utf-8",
            )
            _run_sing_box(binary, source_json, output_srs)

            published_url = f"{RAW_BASE_URL}/gr-{item.name}.srs"
            custom_rulesets.append(
                {
                    "tag": tag,
                    "type": "remote",
                    "format": "binary",
                    "url": published_url,
                    "update_interval": UPDATE_INTERVAL,
                }
            )
            stats.update(
                {
                    "source": item.path,
                    "tag": tag,
                    "filename": f"gr-{item.name}.srs",
                    "srs_size_bytes": output_srs.stat().st_size,
                    "url": published_url,
                }
            )
            categories[item.name] = stats
            total_source += stats["source_rule_count"]
            total_compiled += stats["compiled_rule_count"]
            total_ignored += stats["ignored_rule_count"]
            all_ignored.extend(stats["ignored_rules"])
            compiled_files.append((output_srs, output_dir / output_srs.name))

        for staged_file, destination in compiled_files:
            os.replace(staged_file, destination)

    # v2rayN reads this local manifest; sing-box fetches each remote SRS on its
    # own update interval.
    (output_dir / "v2rayn_custom_rulesets.json").write_text(
        json.dumps(custom_rulesets, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )

    report = {
        "sing_box_version": version_text,
        "rule_set_source_version": RULE_SET_SOURCE_VERSION,
        "update_interval": UPDATE_INTERVAL,
        "ruleset_count": len(RULESET_SOURCES),
        "source_rule_count": total_source,
        "compiled_rule_count": total_compiled,
        "ignored_rule_count": total_ignored,
        "ignored_by_type": dict(
            sorted(
                sum_counters(
                    Counter(category["ignored_by_type"])
                    for category in categories.values()
                ).items()
            )
        ),
        "categories": categories,
    }
    (output_dir / "compile-report.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )

    unsupported_header = [
        "# sing-box 无法等价表达的 Shadowrocket 规则；这些规则仍保留在原始 .list 文件中。",
        "# URL-REGEX 不能安全等价转换成 domain_regex；USER-AGENT 没有 sing-box 路由规则对应字段。",
    ]
    (output_dir / "unsupported-rules.txt").write_text(
        "\n".join(unsupported_header + all_ignored) + "\n",
        encoding="utf-8",
    )
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT, help="repository root")
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT_DIR)
    parser.add_argument(
        "--sing-box",
        default=os.environ.get("SING_BOX_BIN") or shutil.which("sing-box") or "sing-box",
        help="path to the pinned sing-box 1.14.4 binary",
    )
    args = parser.parse_args()

    try:
        report = compile_all(args.root.resolve(), args.output_dir.resolve(), args.sing_box)
    except (OSError, UnicodeError, json.JSONDecodeError, RuleCompileError) as exc:
        print(f"[sing-box SRS] ERROR: {exc}", file=sys.stderr)
        return 1

    print(
        "[sing-box SRS] "
        f"sets={report['ruleset_count']} "
        f"source={report['source_rule_count']} "
        f"compiled={report['compiled_rule_count']} "
        f"unsupported={report['ignored_rule_count']}"
    )
    for name, stats in report["categories"].items():
        skipped = ", ".join(
            f"{key}={count}" for key, count in stats["ignored_by_type"].items()
        ) or "none"
        print(
            f"  {name}: compiled={stats['compiled_rule_count']}, "
            f"skipped={stats['ignored_rule_count']} ({skipped})"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
