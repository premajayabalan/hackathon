"""
recommender.py  ─  Hybrid Recommendation Engine
Scores every candidate on 4 signals and blends into a top-10 ranked list.
  1. Brand Affinity        – % of user's past purchases from same brand
  2. Collaborative Filter  – % of similar users who bought it after buying something this user owns
  3. Category Interest     – % of user spend in this product's category/subcategory
  4. Price Match           – how close price is to the user's historical spend band
Weights: 35% collab · 35% brand · 15% category · 15% price
"""

# ─── Transaction History (mirrors Online Retail II structure) ────────────────
TRANSACTIONS = [
    {"user_id":1234,"product":"Sony WF-1000XM4 Earbuds",  "category":"Electronics","subcategory":"Audio",      "brand":"Sony",    "price":18990,"date":"2025-12-01"},
    {"user_id":1234,"product":"Sony Portable Speaker",     "category":"Electronics","subcategory":"Audio",      "brand":"Sony",    "price":4990, "date":"2025-11-15"},
    {"user_id":1234,"product":"Samsung Galaxy S24",        "category":"Electronics","subcategory":"Smartphone", "brand":"Samsung", "price":52990,"date":"2025-11-20"},
    {"user_id":1234,"product":"Apple iPhone Charger 20W",  "category":"Electronics","subcategory":"Accessories","brand":"Apple",   "price":1190, "date":"2025-11-10"},
    {"user_id":1234,"product":"Logitech MX Keys",          "category":"Electronics","subcategory":"Accessories","brand":"Logitech","price":7995, "date":"2025-10-28"},
    {"user_id":1234,"product":"Nike Running Shoes",        "category":"Fashion",    "subcategory":"Footwear",   "brand":"Nike",    "price":8990, "date":"2025-10-05"},
    {"user_id":1234,"product":"Levi's Jeans 501",          "category":"Fashion",    "subcategory":"Clothing",   "brand":"Levi's",  "price":4990, "date":"2025-09-18"},
    {"user_id":1234,"product":"Zara Jacket",               "category":"Fashion",    "subcategory":"Clothing",   "brand":"Zara",    "price":3490, "date":"2025-09-02"},
    {"user_id":1234,"product":"Sony MDR-7506 Headphones",  "category":"Electronics","subcategory":"Audio",      "brand":"Sony",    "price":6490, "date":"2025-08-10"},
    {"user_id":1234,"product":"Samsung Galaxy Buds Pro",   "category":"Electronics","subcategory":"Audio",      "brand":"Samsung", "price":6990, "date":"2025-07-22"},
    {"user_id":1234,"product":"Nike Air Max 90",           "category":"Fashion",    "subcategory":"Footwear",   "brand":"Nike",    "price":10990,"date":"2025-07-05"},
    {"user_id":1234,"product":"Boat Rockerz 450",          "category":"Electronics","subcategory":"Audio",      "brand":"Boat",    "price":2990, "date":"2025-06-15"},
]

# ─── Product Catalogue (recommendation candidates) ──────────────────────────
PRODUCTS = [
    {"id":"P01","name":"Sony WH-1000XM5 Headphones",     "category":"Electronics","subcategory":"Audio",       "brand":"Sony",    "price":29990,"rating":4.7},
    {"id":"P02","name":"Samsung Galaxy Watch Ultra",      "category":"Electronics","subcategory":"Wearables",  "brand":"Samsung", "price":32999,"rating":4.5},
    {"id":"P03","name":"Apple AirPods Pro 2",             "category":"Electronics","subcategory":"Audio",      "brand":"Apple",   "price":24990,"rating":4.6},
    {"id":"P04","name":"Logitech MX Master 3S Mouse",     "category":"Electronics","subcategory":"Accessories","brand":"Logitech","price":8995, "rating":4.8},
    {"id":"P05","name":"Nike Air Jordan 1 Retro",         "category":"Fashion",    "subcategory":"Footwear",   "brand":"Nike",    "price":15990,"rating":4.4},
    {"id":"P06","name":"Sony LinkPlay Bluetooth Speaker", "category":"Electronics","subcategory":"Audio",      "brand":"Sony",    "price":7490, "rating":4.3},
    {"id":"P07","name":"Samsung Galaxy Tab S9 FE",        "category":"Electronics","subcategory":"Tablet",     "brand":"Samsung", "price":34990,"rating":4.5},
    {"id":"P08","name":"Levi's Dockers Chinos",           "category":"Fashion",    "subcategory":"Clothing",   "brand":"Levi's",  "price":3990, "rating":4.2},
    {"id":"P09","name":"Sony WF-C510 Earbuds",            "category":"Electronics","subcategory":"Audio",      "brand":"Sony",    "price":5990, "rating":4.1},
    {"id":"P10","name":"Nike Pegasus 41 Running Shoes",   "category":"Fashion",    "subcategory":"Footwear",   "brand":"Nike",    "price":11990,"rating":4.6},
    {"id":"P11","name":"Bose QuietComfort 45",            "category":"Electronics","subcategory":"Audio",      "brand":"Bose",    "price":27990,"rating":4.5},
    {"id":"P12","name":"Samsung 860 EVO SSD 1TB",         "category":"Electronics","subcategory":"Storage",    "brand":"Samsung", "price":7490, "rating":4.7},
    {"id":"P13","name":"Zara Premium Blazer",             "category":"Fashion",    "subcategory":"Clothing",   "brand":"Zara",    "price":5990, "rating":4.0},
    {"id":"P14","name":"Sony Xperia 1 VI",                "category":"Electronics","subcategory":"Smartphone", "brand":"Sony",    "price":72990,"rating":4.3},
    {"id":"P15","name":"Apple Watch Series 9",            "category":"Electronics","subcategory":"Wearables",  "brand":"Apple",   "price":41990,"rating":4.7},
]

# ─── Collaborative Filtering Signals ─────────────────────────────────────────
# Key = product user already owns  →  (recommended product, co-purchase %, avg rating)
COLLAB = {
    "Sony WF-1000XM4 Earbuds":   [("Sony WH-1000XM5 Headphones",87,4.7),("Sony LinkPlay Bluetooth Speaker",62,4.3),("Bose QuietComfort 45",41,4.5)],
    "Samsung Galaxy S24":         [("Samsung Galaxy Watch Ultra",73,4.5),("Samsung Galaxy Tab S9 FE",58,4.5),("Samsung 860 EVO SSD 1TB",45,4.7)],
    "Logitech MX Keys":           [("Logitech MX Master 3S Mouse",81,4.8)],
    "Nike Running Shoes":         [("Nike Pegasus 41 Running Shoes",69,4.6),("Nike Air Jordan 1 Retro",52,4.4)],
    "Levi's Jeans 501":           [("Levi's Dockers Chinos",55,4.2),("Zara Premium Blazer",38,4.0)],
    "Sony MDR-7506 Headphones":   [("Sony WH-1000XM5 Headphones",91,4.7),("Sony WF-C510 Earbuds",44,4.1)],
    "Samsung Galaxy Buds Pro":    [("Samsung Galaxy Watch Ultra",67,4.5),("Sony WH-1000XM5 Headphones",49,4.7)],
    "Boat Rockerz 450":           [("Sony WH-1000XM5 Headphones",58,4.7),("Sony WF-C510 Earbuds",71,4.1)],
}


# ─── Profile Builder ─────────────────────────────────────────────────────────
def build_user_profile(user_id: int):
    txns = [t for t in TRANSACTIONS if t["user_id"] == user_id]
    if not txns:
        return None
    total = sum(t["price"] for t in txns)
    cat_spend, brand_cnt, subcat_cnt = {}, {}, {}
    for t in txns:
        cat_spend[t["category"]]     = cat_spend.get(t["category"], 0) + t["price"]
        brand_cnt[t["brand"]]        = brand_cnt.get(t["brand"], 0) + 1
        subcat_cnt[t["subcategory"]] = subcat_cnt.get(t["subcategory"], 0) + 1

    prices = [t["price"] for t in txns]
    avg    = total / len(txns)
    pref   = "Premium" if avg > 20000 else ("Mid-to-premium" if avg > 8000 else "Value-oriented")

    return {
        "user_id":           user_id,
        "orders":            len(txns),
        "total_spent":       total,
        "top_categories":    {c: round(s/total*100) for c,s in sorted(cat_spend.items(), key=lambda x:-x[1])},
        "top_brands":        [{"brand":b,"count":c} for b,c in sorted(brand_cnt.items(), key=lambda x:-x[1])],
        "preference":        pref,
        "avg_order_value":   round(avg),
        "price_range":       {"min": min(prices), "max": max(prices)},
        "top_subcategories": sorted(subcat_cnt.items(), key=lambda x:-x[1]),
        "recent_purchases":  [t["product"] for t in txns[:5]],
    }


# ─── Signal Scorers ──────────────────────────────────────────────────────────
def _brand(profile, product):
    bmap = {b["brand"]: b["count"] for b in profile["top_brands"]}
    br = product["brand"]
    if br in bmap:
        pct = round(bmap[br] / profile["orders"] * 100)
        return pct/100, f"{br} — {pct}% of your purchases"
    return 0.0, ""

def _collab(profile, product):
    target, best = product["name"], None
    for past in profile["recent_purchases"]:
        for (name, pct, rat) in COLLAB.get(past, []):
            if name == target and (best is None or pct > best[1]):
                best = (past, pct, rat)
    if best:
        t, pct, rat = best
        return pct/100, f"Similar users ({pct}%) who bought {t} later bought this · {rat}/5 rating"
    return 0.0, ""

def _category(profile, product):
    cat = product["category"]
    pct = profile["top_categories"].get(cat, 0)
    if pct:
        sub_hit = any(s[0] == product["subcategory"] for s in profile["top_subcategories"])
        d = f"Category interest ({cat} — {pct}% of your spend)"
        if sub_hit:
            d += f" · {product['subcategory']} interest"
        return min(pct/100 + (0.15 if sub_hit else 0), 1.0), d
    return 0.1, "New category for you"

def _price(profile, product):
    lo, hi, p = profile["price_range"]["min"], profile["price_range"]["max"], product["price"]
    if lo <= p <= hi:
        return 1.0, f"Price match ₹{lo//1000}K–₹{hi//1000}K"
    if p < lo:
        return max(p/lo, 0.3), "Slightly below your usual range"
    return max(hi/p, 0.1), f"Upper end — your range up to ₹{hi//1000}K"


# ─── Main: get top-10 recommendations ───────────────────────────────────────
def get_recommendations(user_id: int):
    profile = build_user_profile(user_id)
    if not profile:
        return {"profile": None, "recommendations": []}

    owned = {t["product"] for t in TRANSACTIONS if t["user_id"] == user_id}
    scored = []
    for prod in PRODUCTS:
        if prod["name"] in owned:
            continue
        cs, cd = _collab(profile, prod)
        bs, bd = _brand(profile, prod)
        ts, td = _category(profile, prod)
        ps, pd = _price(profile, prod)

        hybrid = 0.35*cs + 0.35*bs + 0.15*ts + 0.15*ps

        reasons = []
        if bd: reasons.append({"type":"brand_affinity",   "icon":"🏷️","detail":bd, "score":round(bs,2)})
        if pd: reasons.append({"type":"price_match",      "icon":"💰","detail":pd, "score":round(ps,2)})
        if td: reasons.append({"type":"category_interest","icon":"📦","detail":td, "score":round(ts,2)})
        if cd: reasons.append({"type":"similar_users",    "icon":"👥","detail":cd, "score":round(cs,2)})

        scored.append({"product":prod, "hybrid":round(hybrid,3), "reasons":reasons, "collab_pct":int(cs*100)})

    scored.sort(key=lambda x: -x["hybrid"])

    out = []
    for rank, item in enumerate(scored[:10], 1):
        p = item["product"]
        out.append({
            "rank":           rank,
            "product_name":   p["name"],
            "brand":          p["brand"],
            "category":       p["category"],
            "subcategory":    p["subcategory"],
            "price":          p["price"],
            "rating":         p["rating"],
            "match_score":    item["hybrid"],
            "match_reasons":  item["reasons"],
            "collab_pct":     item["collab_pct"],
        })
    return {"profile": profile, "recommendations": out}
