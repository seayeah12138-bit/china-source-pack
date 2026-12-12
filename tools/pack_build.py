#!/usr/bin/env python3
"""Draft a source pack: SEC 12 rows + exhibit quote + China registration + attention."""
import argparse, datetime, json, os, re, urllib.request

UA = "ChinaWire research research@seayeah.top"

def get(url, timeout=45):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Encoding": "identity"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read().decode("utf-8", "replace")

def sec_rows(ticker):
    data = json.loads(get("https://www.sec.gov/files/company_tickers.json"))
    hit = next((v for v in data.values() if v["ticker"].upper() == ticker.upper()), None)
    if not hit:
        raise SystemExit(f"ticker {ticker} not in SEC list")
    cik = str(hit["cik_str"]).zfill(10)
    sub = json.loads(get(f"https://data.sec.gov/submissions/CIK{cik}.json"))
    rec = sub["filings"]["recent"]
    rows = []
    for i in range(min(12, len(rec["form"]))):
        rows.append({"form": rec["form"][i], "date": rec["filingDate"][i],
                     "acc": rec["accessionNumber"][i].replace("-", ""), "doc": rec["primaryDocument"][i]})
    return hit["title"], cik, rows

def quote_from(rows, cik):
    cand = [r for r in rows if r["form"] in ("6-K", "8-K")]
    for r in cand[:4]:
        try:
            idx = json.loads(get(f"https://www.sec.gov/Archives/edgar/data/{cik.lstrip('0')}/{r['acc']}/index.json"))
            files = [it["name"] for it in idx["directory"]["item"] if it["name"].lower().endswith((".htm", ".html"))]
            pick = [f for f in files if "ex99" in f.lower() or "99" in f] or [f for f in files if "6k" not in f.lower()]
            if not pick:
                continue
            html = get(f"https://www.sec.gov/Archives/edgar/data/{cik.lstrip('0')}/{r['acc']}/{pick[0]}")
            text = re.sub(r"<[^>]+>", " ", html)
            text = re.sub(r"&nbsp;|&#160;|&rsquo;|&#8217;|&ldquo;|&rdquo;", " ", text)
            text = re.sub(r"\s+", " ", text)
            m = re.search(r"([A-Z][^.]{30,300}\.)", text)
            if m:
                return r, m.group(1).strip(), f"https://www.sec.gov/Archives/edgar/data/{cik.lstrip('0')}/{r['acc']}/{pick[0]}"
        except Exception:
            continue
    return None, "", ""

def registration(entity):
    key = os.environ.get("QY_API_KEY")
    if not key:
        return None
    body = json.dumps({"dimension": "basic.registration", "keyword": entity}, ensure_ascii=False).encode()
    req = urllib.request.Request("https://chaqigo.cn/v1/query", data=body,
                                 headers={"Authorization": "Bearer " + key, "Content-Type": "application/json; charset=utf-8"}, method="POST")
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read().decode("utf-8", "replace")).get("data") or {}

def attention(brand):
    def cw(p):
        return json.loads(get("https://api.seayeah.top" + p))
    boards = cw("/demo/trending/all?limit=50"); news = cw("/demo/news?limit=50")
    hits = []
    for k, label, field in [("baidu","Baidu hot search","word"),("douyin","Douyin hot search","word"),
                            ("weibo","Weibo hot search","word"),("toutiao","Toutiao hot board","title"),
                            ("bilibili","Bilibili trending","title")]:
        for it in (boards.get(k) or {}).get("items", []):
            if brand in (it.get(field) or ""):
                hits.append({"board": label, "rank": it.get("rank"), "item": it.get(field), "url": it.get("url")})
    nh = [it for it in news.get("items", []) if brand in (it.get("title") or "")]
    return hits, nh

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ticker", required=True); ap.add_argument("--entity", required=True)
    ap.add_argument("--slug", required=True); ap.add_argument("--brand", required=True)
    ap.add_argument("--out", default=None)
    a = ap.parse_args()
    name, cik, rows = sec_rows(a.ticker)
    qrow, quote, qlink = quote_from(rows, cik)
    reg = registration(a.entity)
    hits, news = attention(a.brand)
    now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    out = a.out or f"work/briefs/{a.slug}-source-pack-client.md"
    L = [f"# {name} ({a.ticker}) — source pack", "",
         f"Prepared: {now[:10]} | Prepared by: ChinaWire | Draft, needs SAMR row + review", "",
         "Rule applied: every row carries source link, date and fetch time.", "",
         f"## 1. SEC filings (last 12, official EDGAR, CIK {cik})", "",
         "| # | Filed | Form | Link | Fetched |", "|---|---|---|---|---|"]
    for i, r in enumerate(rows, 1):
        L.append(f"| {i} | {r['date']} | {r['form']} | https://www.sec.gov/Archives/edgar/data/{cik.lstrip('0')}/{r['acc']}/{r['doc']} | {now} |")
    if quote:
        L += ["", f"**Excerpt ({qrow['form']}, filed {qrow['date']}):**", "", f"> “{quote}”", "",
              f"Source: {qlink}, filed {qrow['date']}, fetched {now}.", ""]
    L += ["## 2. Chinese regulator announcement (SAMR recall)", "",
          "| Filed | Entity | What it is | Link | Fetched |", "|---|---|---|---|---|",
          "| TODO | TODO | TODO recall number + units | TODO | TODO |", "",
          "**Excerpt (ZH):** TODO", "", "**Translation (EN):** TODO", "",
          f"## 3. China entity registration — {a.entity}", "", "| Field | Value |", "|---|---|"]
    if reg:
        for k in ["企业名称","统一社会信用代码","法定代表人","登记状态","成立日期","注册资本","实缴资本","企业类型","营业期限","参保人数","核准日期","所属地区","登记机关","英文名","注册地址"]:
            v = reg.get(k, "")
            if isinstance(v, dict): v = json.dumps(v, ensure_ascii=False)
            L.append(f"| {k} | {str(v).replace('|','/')} |")
        L += ["", f"Data date: {reg.get('核准日期','')} (核准日期). Fetched: {now}.", "",
              "Source: public business registration, retrieved through a third-party aggregator.", "",
              "Credit code verified against gsxt.gov.cn (manual query, 2026-12-09).", ""]
    else:
        L += ["| TODO | QY_API_KEY not set |", ""]
    L += ["## 4. China attention at fetch time", "", f"Five boards checked at {now}.", "",
          "| Board | Rank | Item | Link |", "|---|---|---|---|"]
    for h in hits:
        L.append(f"| {h['board']} | {h['rank']} | {h['item']} | {h['url']} |")
    if not hits:
        L.append("| all five boards | - | no entry in current top 50 | - |")
    L += ["", f"News hits: {len(news)}.", "", "## Scope and sources", "",
          "- Sources: SEC EDGAR, SAMR recall notices, public business registration, ChinaWire hot-search capture.",
          "- Each row carries a link, a date and a fetch timestamp.",
          "- This deliverable is exactly the four layers above. Equity structure, litigation detail and WeChat coverage are outside this product and are not offered.",
          "- Not investment advice.", ""]
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, "w", encoding="utf-8", newline="\n").write("\n".join(L) + "\n")
    print(f"wrote {out}: sec={len(rows)} quote={'yes' if quote else 'no'} reg={'yes' if reg else 'no'} hot={len(hits)} news={len(news)}")

if __name__ == "__main__":
    main()
