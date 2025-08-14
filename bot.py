
import httpx

API_KEY = "PKXB8N50RX1YLX2N39AE"
API_SECRET = "3IGZrOtdWnuOCNGOVAYfGTCaccZh7h0tPDmNvFHq"

BROKER_BASE_URL = "https://paper-api.alpaca.markets"
DATA_BASE_URL = "https://data.alpaca.markets"

HEADERS = {"APCA-API-KEY-ID": API_KEY, "APCA-API-SECRET-KEY": API_SECRET}
symbols = ["AAPL","TSLA","NVDA","MSFT","AMZN"]

def fetch(feed):
    r = httpx.get(f"{DATA_BASE_URL}/v2/stocks/snapshots",
                  headers=HEADERS,
                  params={"symbols": ",".join(symbols), "feed": feed},
                  timeout=30.0)
    return r.status_code, (r.json() if r.status_code==200 else r.text)

def show(snaps, label):
    print(f"[{label}] received: {len(snaps)}")
    for s in symbols:
        snp = snaps.get(s)
        if not snp:
            print(f"  {s}: <no snapshot>")
            continue
        lt = (snp.get('latestTrade') or {}).get('p')
        pc = (snp.get('prevDailyBar') or {}).get('c')
        print(f"  {s}: last={lt} prev_close={pc}")

def main():
    print("=== Alpaca Diagnostic (feed=iex fallback sip) ===")
    acc = httpx.get(f"{BROKER_BASE_URL}/v2/account", headers=HEADERS, timeout=20.0)
    print(f"[ACCOUNT] {acc.status_code}")
    if acc.status_code != 200:
        print(acc.text[:400]); return
    a = acc.json()
    print(f"[ACCOUNT] {a.get('account_number')} status={a.get('status')} cash={a.get('cash')}")

    # Try IEX first (common for Free plan), then SIP
    code, data = fetch("iex")
    if code==200:
        snaps = data.get("snapshots", {})
        show(snaps, "IEX")
        if snaps: return
    else:
        print(f"[IEX] HTTP {code}: {data[:200]}")

    code2, data2 = fetch("sip")
    if code2==200:
        snaps2 = data2.get("snapshots", {})
        show(snaps2, "SIP")
    else:
        print(f"[SIP] HTTP {code2}: {data2[:200]}")
    print("\nIf IEX shows data and SIP shows none, your account only has IEX entitlement (normal on Free plan).")
    print("If both are empty during market hours, enable Market Data (Free) in Alpaca dashboard.")
if __name__ == "__main__":
    main()
