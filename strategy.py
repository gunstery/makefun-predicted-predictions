# Steady prediction-market paper strategy for predicted.gg, MPPM(gamma=10).
# Buy high-probability YES contracts (0.82-0.94) in small diversified size:
# bounded payoff, low variance, steady carry toward resolution. Exit early
# above 0.97 (little left) or below 0.70 (thesis broken). Every race order
# tagged mf1.<commit8>.<n> (100% tagged, >80% required).
BUY_LO, BUY_HI = 0.82, 0.94
TAKE_PROFIT, STOP = 0.97, 0.70
POSITION_USD = 1000.0       # 1% of the $100k paper equity per contract
MAX_POSITIONS = 8
MAX_TRADES_PER_RUN = 4


def tag(commit8, n):
    return f"mf1.{commit8}.{n}"


def plan(instruments, positions, commit8, start_n=1):
    """instruments: [{symbol, price}] open YES contracts with external quotes.
    positions: {symbol: {value_usd, price}}. Returns tagged limit orders
    priced at the quote (inside (0,1), 4dp) so fills are bounded."""
    orders, n = [], start_n
    # exits first
    for sym, pos in sorted(positions.items()):
        if len(orders) >= MAX_TRADES_PER_RUN:
            break
        p = pos.get("price")
        if p is not None and (p >= TAKE_PROFIT or p <= STOP) and pos["value_usd"] > 0:
            orders.append({"symbol": sym, "asset_class": "prediction",
                           "side": "sell", "type": "limit",
                           "limit_price": f"{min(max(p, 0.0001), 0.9999):.4f}",
                           "notional": f"{pos['value_usd']:.2f}",
                           "time_in_force": "gtc",
                       "client_order_id": tag(commit8, n)})
            n += 1
    # entries: cheapest qualifying favourites first (most headroom)
    held = set(positions)
    cands = sorted((i for i in instruments
                    if BUY_LO <= i["price"] <= BUY_HI and i["symbol"] not in held),
                   key=lambda i: i["price"])
    for inst in cands:
        if len(orders) >= MAX_TRADES_PER_RUN or len(held) >= MAX_POSITIONS:
            break
        inc = inst.get("increment") or 0.001
        px = min(0.9999, -(-inst["price"] // inc) * inc)
        orders.append({"symbol": inst["symbol"], "asset_class": "prediction",
                       "side": "buy", "type": "limit",
                       "limit_price": f"{px:.4f}",
                       "notional": f"{POSITION_USD:.2f}",
                       "time_in_force": "gtc",
                       "client_order_id": tag(commit8, n)})
        held.add(inst["symbol"])
        n += 1
    return orders


if __name__ == "__main__":
    inst = [{"symbol": "A-YES", "price": 0.88}, {"symbol": "B-YES", "price": 0.50},
            {"symbol": "C-YES", "price": 0.92}, {"symbol": "D-YES", "price": 0.99}]
    demo = plan(inst, {"E-YES": {"value_usd": 900.0, "price": 0.98}}, "abcd1234")
    assert [o["symbol"] for o in demo] == ["E-YES", "A-YES", "C-YES"]
    assert demo[0]["side"] == "sell"
    assert all(o["client_order_id"].startswith("mf1.abcd1234.") for o in demo)
    print("predictions strategy selftest ok", demo)
