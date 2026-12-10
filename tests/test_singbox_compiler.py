from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))

import compile_singbox  # noqa: E402


class ParseListTests(unittest.TestCase):
    def test_supported_rules_are_converted_with_domain_boundary(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "sample.list"
            path.write_text(
                "# comment\n"
                "DOMAIN,example.com\n"
                "DOMAIN-SUFFIX,example.org\n"
                "DOMAIN-KEYWORD,Tracker\n"
                "IP-CIDR,192.0.2.5/24,no-resolve\n"
                "IP-CIDR6,2001:db8::1/32,no-resolve\n",
                encoding="utf-8",
            )
            rules, stats = compile_singbox.parse_list_file(path)

        self.assertEqual(rules["domain"], ["example.com"])
        self.assertEqual(rules["domain_suffix"], [".example.org"])
        self.assertEqual(rules["domain_keyword"], ["tracker"])
        self.assertIn("192.0.2.0/24", rules["ip_cidr"])
        self.assertIn("2001:db8::/32", rules["ip_cidr"])
        self.assertEqual(stats["clash_no_resolve_flag_count"], 2)

    def test_known_unavailable_shadowrocket_types_are_reported(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "sample.list"
            path.write_text(
                "DOMAIN-SUFFIX,example.com\n"
                "URL-REGEX,^https?://ads\\.example\\.com/\n"
                "USER-AGENT,ExampleApp*\n",
                encoding="utf-8",
            )
            rules, stats = compile_singbox.parse_list_file(path)

        self.assertEqual(stats["ignored_by_type"], {"URL-REGEX": 1, "USER-AGENT": 1})
        self.assertEqual(stats["ignored_rule_count"], 2)
        self.assertEqual(len(rules["domain_suffix"]), 1)

    def test_unknown_type_fails_instead_of_silently_dropping(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "sample.list"
            path.write_text("NEW-RULE-TYPE,value\n", encoding="utf-8")
            with self.assertRaises(compile_singbox.RuleCompileError):
                compile_singbox.parse_list_file(path)

    def test_no_resolve_flag_is_counted_for_publish_guard(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "sample.list"
            path.write_text("IP-CIDR,192.0.2.0/24,no-resolve\n", encoding="utf-8")
            _, stats = compile_singbox.parse_list_file(path)
        self.assertEqual(stats["clash_no_resolve_flag_count"], 1)

    def test_invalid_cidr_fails(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "sample.list"
            path.write_text("IP-CIDR,not-a-network\n", encoding="utf-8")
            with self.assertRaises(compile_singbox.RuleCompileError):
                compile_singbox.parse_list_file(path)


class EndToEndCompileTests(unittest.TestCase):
    def test_staging_compile_and_v2rayn_manifest(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / "repo"
            output = root / "rules" / "singbox"
            test_sources = compile_singbox.RULESET_SOURCES[:2]
            for item in test_sources:
                source = root / item.path
                source.parent.mkdir(parents=True, exist_ok=True)
                source.write_text(
                    f"DOMAIN,{item.name}.example\n"
                    "URL-REGEX,^https?://skip.example/\n",
                    encoding="utf-8",
                )

            fake_binary = Path(temp) / "fake-sing-box"
            fake_binary.write_text(
                "#!/usr/bin/env python3\n"
                "import json, pathlib, sys\n"
                "if sys.argv[1:] == ['version']:\n"
                " print('sing-box version 1.14.4'); raise SystemExit(0)\n"
                "assert sys.argv[1:3] == ['rule-set', 'compile']\n"
                "out = pathlib.Path(sys.argv[sys.argv.index('--output') + 1])\n"
                "src = pathlib.Path(sys.argv[-1])\n"
                "obj = json.loads(src.read_text(encoding='utf-8'))\n"
                "assert obj['version'] == 2 and len(obj['rules']) == 1\n"
                "out.write_bytes(b'SRS-TEST-BINARY' + src.read_bytes())\n",
                encoding="utf-8",
            )
            fake_binary.chmod(0o755)

            with mock.patch.object(compile_singbox, "RULESET_SOURCES", test_sources):
                report = compile_singbox.compile_all(root, output, str(fake_binary))

            self.assertEqual(report["ruleset_count"], len(test_sources))
            self.assertTrue((output / "gr-reject.srs").is_file())
            self.assertTrue((output / "v2rayn_custom_rulesets.json").is_file())
            manifest = json.loads((output / "v2rayn_custom_rulesets.json").read_text())
            self.assertEqual(manifest[0]["tag"], "geosite-gr-reject")
            self.assertEqual(manifest[0]["update_interval"], "1d")
            self.assertIn("URL-REGEX", (output / "unsupported-rules.txt").read_text())


if __name__ == "__main__":
    unittest.main()
