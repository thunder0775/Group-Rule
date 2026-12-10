from __future__ import annotations

import ipaddress
import tempfile
import unittest
from pathlib import Path

from scripts import compile_xray_dat as compiler


def read_varint(data: bytes, offset: int) -> tuple[int, int]:
    value = shift = 0
    while True:
        byte = data[offset]
        offset += 1
        value |= (byte & 0x7F) << shift
        if byte < 0x80:
            return value, offset
        shift += 7
        if shift > 70:
            raise ValueError("invalid varint")


def fields(data: bytes):
    offset = 0
    while offset < len(data):
        tag, offset = read_varint(data, offset)
        number, wire = tag >> 3, tag & 7
        if wire == 0:
            value, offset = read_varint(data, offset)
        elif wire == 2:
            size, offset = read_varint(data, offset)
            value = data[offset:offset + size]
            offset += size
        else:
            raise ValueError(f"unexpected protobuf wire type {wire}")
        yield number, wire, value


class CompileXrayDatTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        (self.root / "rules/compiled").mkdir(parents=True)
        self.source = self.root / "rules/compiled/sample.list"
        self.source.write_text(
            "\n".join([
                "# sample",
                "DOMAIN,api.example.com",
                "DOMAIN-SUFFIX,example.org",
                "DOMAIN-KEYWORD,needle",
                "IP-CIDR,192.0.2.0/24",
                "IP-CIDR6,2001:db8::/32",
                'URL-REGEX,"^https?://.*example\\.net"',
                "USER-AGENT,ExampleApp*",
                "DOMAIN-SUFFIX,example.org",  # exact duplicate is de-duplicated
                "",
            ]),
            encoding="utf-8",
        )
        self.out = self.root / "rules/xray"

    def tearDown(self):
        self.temp.cleanup()

    def test_compile_produces_native_geosite_and_geoip_protobuf(self):
        report = compiler.compile_all(
            self.root,
            self.out,
            [compiler.RuleSetSource("sample", "rules/compiled/sample.list")],
        )
        geosite = (self.out / "gr-geosite.dat").read_bytes()
        geoip = (self.out / "gr-geoip.dat").read_bytes()

        # GeoSiteList.entry -> GeoSite(code, domain[])
        site_entries = [v for n, w, v in fields(geosite) if n == 1 and w == 2]
        self.assertEqual(len(site_entries), 1)
        site_fields = list(fields(site_entries[0]))
        code = next(v.decode() for n, w, v in site_fields if n == 1 and w == 2)
        self.assertEqual(code, "GR-SAMPLE")
        domains = [v for n, w, v in site_fields if n == 2 and w == 2]
        decoded = []
        for domain in domains:
            item = list(fields(domain))
            domain_type = next((v for n, w, v in item if n == 1 and w == 0), 0)
            value = next(v.decode() for n, w, v in item if n == 2 and w == 2)
            decoded.append((domain_type, value))
        self.assertEqual(decoded, [
            (3, "api.example.com"),
            (2, "example.org"),
            (0, "needle"),
        ])

        # GeoIPList.entry -> GeoIP(code, cidr[]), including raw IPv4/IPv6 bytes.
        ip_entries = [v for n, w, v in fields(geoip) if n == 1 and w == 2]
        self.assertEqual(len(ip_entries), 1)
        ip_fields = list(fields(ip_entries[0]))
        ip_code = next(v.decode() for n, w, v in ip_fields if n == 1 and w == 2)
        self.assertEqual(ip_code, "GR-SAMPLE")
        cidrs = [v for n, w, v in ip_fields if n == 2 and w == 2]
        decoded_cidrs = []
        for cidr in cidrs:
            item = list(fields(cidr))
            packed = next(v for n, w, v in item if n == 1 and w == 2)
            prefix = next(v for n, w, v in item if n == 2 and w == 0)
            decoded_cidrs.append(str(ipaddress.ip_network((ipaddress.ip_address(packed), prefix))))
        self.assertEqual(decoded_cidrs, ["192.0.2.0/24", "2001:db8::/32"])

        self.assertEqual(report["ignored_rule_count"], 2)
        self.assertEqual(report["ignored_by_type"], {"URL-REGEX": 1, "USER-AGENT": 1})
        self.assertTrue((self.out / "compile-report.json").is_file())
        self.assertTrue((self.out / "unsupported-rules.txt").is_file())

    def test_unknown_rule_type_fails_instead_of_silently_skipping(self):
        self.source.write_text("DOMAIN,example.com\nUNKNOWN,x\n", encoding="utf-8")
        with self.assertRaises(compiler.CompileError):
            compiler.compile_all(
                self.root,
                self.out,
                [compiler.RuleSetSource("sample", "rules/compiled/sample.list")],
            )

    def test_clash_modifier_fails_closed(self):
        self.source.write_text("DOMAIN,example.com\nIP-CIDR,192.0.2.0/24,no-resolve\n", encoding="utf-8")
        with self.assertRaises(compiler.CompileError):
            compiler.compile_all(
                self.root,
                self.out,
                [compiler.RuleSetSource("sample", "rules/compiled/sample.list")],
            )

    def test_cidr_is_canonicalized(self):
        self.source.write_text("DOMAIN,example.com\nIP-CIDR,192.0.2.9/24\n", encoding="utf-8")
        _, networks, _, _ = compiler.parse_list_file(self.source)
        self.assertEqual(str(networks[0]), "192.0.2.0/24")


if __name__ == "__main__":
    unittest.main()
