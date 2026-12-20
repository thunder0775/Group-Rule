from __future__ import annotations
import sys, tempfile, unittest
from pathlib import Path
SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))
import compile_xray_geodata as compiler

def fake_base(*codes: str) -> bytes:
    out = bytearray()
    for code in codes:
        out += compiler.field_bytes(1, compiler.field_bytes(1, code.encode("ascii")))
    return bytes(out)

class ProtobufTests(unittest.TestCase):
    def test_varint_and_category_reader(self):
        self.assertEqual(compiler.varint(150), b"\x96\x01")
        self.assertEqual(compiler.extract_codes(fake_base("CN","PRIVATE")), {"CN","PRIVATE"})

class ParseTests(unittest.TestCase):
    def test_domain_and_ip_mapping(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/"sample.list"
            path.write_text("DOMAIN,login.example.com\nDOMAIN-SUFFIX,example.org\nDOMAIN-KEYWORD,google\nIP-CIDR,192.0.2.5/24\nIP-CIDR6,2001:db8::1/32\n",encoding="utf-8")
            parsed,stats=compiler.parse_list(path,"sample.list")
        self.assertEqual(parsed["domains"][compiler.DOMAIN_FULL],["login.example.com"])
        self.assertEqual(parsed["domains"][compiler.DOMAIN_DOMAIN],["example.org"])
        self.assertEqual(parsed["domains"][compiler.DOMAIN_SUBSTR],["google"])
        self.assertEqual(parsed["cidrs"],["192.0.2.0/24","2001:db8::/32"])
        self.assertEqual(stats["compiled_rule_count"],5)

    def test_ipv6_is_accepted_in_ip_cidr_and_ipv4_in_ip_cidr6(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/"mixed-family.list"
            path.write_text(
                "\n".join([
                    "IP-CIDR,2402:4e00::/32",
                    "IP-CIDR6,192.0.2.7/24",
                ]) + "\n",
                encoding="utf-8",
            )
            parsed, _ = compiler.parse_list(path,"mixed-family.list")
        self.assertEqual(parsed["cidrs"],["2402:4e00::/32","192.0.2.0/24"])
    def test_unsupported_types_are_reported(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/"sample.list"
            path.write_text("DOMAIN-SUFFIX,example.com\nURL-REGEX,^https?://ads\\.example\\.com/\nUSER-AGENT,ExampleApp*\n",encoding="utf-8")
            _,stats=compiler.parse_list(path,"sample.list")
        self.assertEqual(stats["ignored_by_type"],{"URL-REGEX":1,"USER-AGENT":1})
        self.assertEqual(stats["ignored_rule_count"],2)
    def test_unknown_types_fail_closed(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/"sample.list"
            path.write_text("NEW-RULE,value\n",encoding="utf-8")
            with self.assertRaises(compiler.CompileError): compiler.parse_list(path,"sample.list")

class SourcesTests(unittest.TestCase):
    def test_sources_are_the_five_refactor_groups(self):
        self.assertEqual(
            [(source.code, source.path) for source in compiler.SOURCES],
            [
                ("gr-reject", "rules/refactor/reject.list"),
                ("gr-china", "rules/refactor/china.list"),
                ("gr-ai", "rules/refactor/ai.list"),
                ("gr-tiktok", "rules/refactor/tiktok.list"),
                ("gr-proxy", "rules/refactor/proxy.list"),
            ],
        )

class MergeTests(unittest.TestCase):
    def test_merge_preserves_base_and_adds_categories(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)/"repo"; output=root/"rules"/"xray"
            for source in compiler.SOURCES:
                path=root/source.path; path.parent.mkdir(parents=True,exist_ok=True)
                path.write_text(f"DOMAIN,{source.code}.example\nIP-CIDR,192.0.2.0/24\n",encoding="utf-8")
            bg=Path(tmp)/"base-geosite.dat"; bi=Path(tmp)/"base-geoip.dat"
            bg.write_bytes(fake_base("CN","CATEGORY-ADS-ALL")); bi.write_bytes(fake_base("CN","PRIVATE"))
            report=compiler.compile_all(root,bg,bi,output)
            self.assertEqual(len(report["added_geosite_categories"]),len(compiler.SOURCES))
            self.assertEqual(len(report["added_geoip_categories"]),len(compiler.SOURCES))
            self.assertIn("CN",compiler.extract_codes((output/"geosite.dat").read_bytes()))
            self.assertIn("CATEGORY-ADS-ALL",compiler.extract_codes((output/"geosite.dat").read_bytes()))
            geosite_codes=compiler.extract_codes((output/"geosite.dat").read_bytes())
            geoip_codes=compiler.extract_codes((output/"geoip.dat").read_bytes())
            for code in ("GR-REJECT","GR-CHINA","GR-AI","GR-TIKTOK","GR-PROXY"):
                self.assertIn(code,geosite_codes)
                self.assertIn(code,geoip_codes)
            self.assertNotIn("GR-AI-OPENAI",geosite_codes)
            self.assertTrue((output/"route-tags.json").is_file())
            self.assertTrue((output/"SHA256SUMS").is_file())
    def test_duplicate_base_category_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)/"repo"
            for source in compiler.SOURCES:
                path=root/source.path; path.parent.mkdir(parents=True,exist_ok=True)
                path.write_text(f"DOMAIN,{source.code}.example\n",encoding="utf-8")
            bg=Path(tmp)/"base-geosite.dat"; bi=Path(tmp)/"base-geoip.dat"
            bg.write_bytes(fake_base("CN","GR-REJECT")); bi.write_bytes(fake_base("CN"))
            with self.assertRaises(compiler.CompileError):
                compiler.compile_all(root,bg,bi,Path(tmp)/"out")

if __name__ == "__main__":
    unittest.main()
