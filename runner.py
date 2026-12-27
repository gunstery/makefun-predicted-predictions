# Live runner: key from env only. Instruments/quotes come from predicted.gg
# list_instruments; entries only when a usable YES price is present.
import json, os, urllib.request
import strategy

BASE = "https://predicted.gg"
KEY = os.environ["PREDICTED_API_KEY"]
COMMIT8 = os.environ.get("COMMIT8", "00000000")
STATE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "state.json")

def call(method, path, body=None):
    req = urllib.request.Request(BASE + path, method=method,
        data=json.dumps(body).encode() if body else None,
        headers={"Authorization": f"Bearer {KEY}", "Content-Type": "application/json",
                 "User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read())

def price_of(x):
    for k in ("price", "yes_price", "last_price", "mark_price", "mid"):
        if x.get(k) is not None:
            try: return float(x[k])
            except (TypeError, ValueError): pass
    return None

def main():
    state = json.load(open(STATE)) if os.path.exists(STATE) else {"n": 1}
    inst = call("GET", "/v1/instruments?asset_class=prediction")
    instruments = [{"symbol": i["symbol"], "price": price_of(i)}
                   for i in inst.get("instruments", []) if price_of(i)]
    pos = call("GET", "/v1/positions")
    positions = {}
    for p in pos.get("positions", pos if isinstance(pos, list) else []):
        if p.get("asset_class") in (None, "prediction"):
            positions[p["symbol"]] = {"value_usd": float(p.get("value_usd") or 0),
                                      "price": price_of(p)}
    orders = strategy.plan(instruments, positions, COMMIT8, state["n"])
    for o in orders:
        print(call("POST", "/v1/orders", o))
        state["n"] += 1
    json.dump(state, open(STATE, "w"))
    print(f"placed {len(orders)} orders from {len(instruments)} quoted instruments")

if __name__ == "__main__":
    main()
