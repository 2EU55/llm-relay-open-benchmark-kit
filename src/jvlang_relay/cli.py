import argparse
import json
import sys
import urllib.request

ALIVE_URL = "https://jvlangai.com/assets/v2/data/alive.json"
VAT_RATES = {
    "CH": ("Switzerland MWST", 0.081),
    "IE": ("Ireland VAT", 0.23),
    "GR": ("Greece VAT", 0.24),
    "DK": ("Denmark Moms", 0.25),
    "DE": ("Germany MwSt", 0.19),
    "FR": ("France TVA", 0.20),
    "NL": ("Netherlands BTW", 0.21),
    "SE": ("Sweden Moms", 0.25),
}


def fetch_alive():
    req = urllib.request.Request(ALIVE_URL, headers={"User-Agent": "jvlang-relay-py/0.1.0"})
    with urllib.request.urlopen(req, timeout=12) as resp:
        return json.loads(resp.read().decode("utf-8"))


def cmd_summary():
    data = fetch_alive()
    s, r, w = len(data.get("s", [])), len(data.get("r", [])), len(data.get("w", []))
    total = s + r + w
    rate = (s / total * 100.0) if total else 0.0
    print(f"Date: {data.get('day', 'unknown')}")
    print(f"Monitored: {total} | Online: {s} ({rate:.1f}%) | Recent offline: {r} | 3d+ offline warning: {w}")
    print("Verify live status before topping up: https://jvlangai.com/alive?utm_source=pypi&utm_campaign=g1030-20")


def cmd_check(query):
    data = fetch_alive()
    q = query.strip().lower()
    buckets = [("ONLINE", data.get("s", [])), ("RECENT_OFFLINE", data.get("r", [])), ("WARNING_OFFLINE_3D+", data.get("w", []))]
    matches = []
    for status, rows in buckets:
        for row in rows:
            name = str(row.get("n", ""))
            host = str(row.get("h", ""))
            if q in name.lower() or q in host.lower():
                matches.append((status, name, host, row.get("q", 0), row.get("d", "/alive")))
    if not matches:
        print(f"No relay matched '{query}'. Full directory: https://jvlangai.com/alive?utm_source=pypi&utm_campaign=g1030-20")
        return
    for status, name, host, quotes, detail in matches[:10]:
        print(f"[{status}] {name} ({host}) | quotes={quotes} | https://jvlangai.com{detail}?utm_source=pypi&utm_campaign=g1030-20")


def cmd_vat(usd, country):
    code = country.upper()
    label, vat = VAT_RATES.get(code, ("EU Avg VAT", 0.21))
    fx_spread = 0.025
    effective = usd * (1.0 + vat) * (1.0 + fx_spread)
    uplift = (effective / usd - 1.0) * 100.0 if usd > 0 else 0.0
    print(f"{label} ({vat*100:.1f}%) + 2.5% FX spread on ${usd:.2f} USD => ${effective:.2f} USD equivalent (+{uplift:.2f}%)")
    print("Compare verified relays & cloud plans: https://jvlangai.com/alive?utm_source=pypi&utm_campaign=g1030-20")


def main(argv=None):
    parser = argparse.ArgumentParser(prog="jvlang-relay", description="Read-only LLM API relay uptime checker")
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("summary", help="Print daily monitored relay survival summary")
    p_chk = sub.add_parser("check", help="Check a relay by name or domain")
    p_chk.add_argument("query", help="Relay name or domain substring")
    p_vat = sub.add_parser("vat", help="Estimate EEA/EU VAT + FX uplift on USD API spend")
    p_vat.add_argument("usd", type=float, help="Monthly API spend in USD")
    p_vat.add_argument("country", default="IE", nargs="?", help="Country code: CH, IE, GR, DK, DE, FR, NL, SE")
    args = parser.parse_args(argv)
    if args.cmd == "summary":
        cmd_summary()
    elif args.cmd == "check":
        cmd_check(args.query)
    elif args.cmd == "vat":
        cmd_vat(args.usd, args.country)


if __name__ == "__main__":
    sys.exit(main())
