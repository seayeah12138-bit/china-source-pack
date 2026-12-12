# China source pack

Four-layer source packs for research agents and analysts who need citable China material.

Every row carries a **link, a date and a fetch time**, so a reader can check it.

## The four layers

1. **SEC filings** — last 12, with accession links, filing dates and fetch time; one key exhibit quote with translation.
2. **Regulator notices** — SAMR / samrdprc recall notices with Chinese excerpt, English translation and link.
3. **China entity registration** — name, unified social credit code, legal representative, capital, status, address; credit code checked against gsxt.gov.cn.
4. **Attention snapshot** — Baidu / Weibo / Douyin / Toutiao / Bilibili, with ZH/EN for hits and explicit no-hit rows.

## Samples

- Tesla: https://api.seayeah.top/samples/tesla-source-pack
- NIO: https://api.seayeah.top/samples/nio-source-pack
- XPeng: https://api.seayeah.top/samples/xpeng-source-pack
- Li Auto: https://api.seayeah.top/samples/li-source-pack

## Price and ordering

- 5 USDC per ticker (48h), 8 USDC rush (24h), 12 USDC for three.
- Order page: https://api.seayeah.top/hire
- Terms: https://api.seayeah.top/paid

## Tools

`tools/pack_build.py` drafts a pack from a ticker: SEC filings, an exhibit quote, the China entity (via an API key) and the attention snapshot. Regulator rows are left as TODOs for manual review.

```bash
QY_API_KEY=... python tools/pack_build.py --ticker NIO --entity "上海蔚来汽车有限公司" --slug nio --brand 蔚来
```

`templates/china-market-report.md` is the 8-section report template used for market-research orders.

## Scope and limits

- Public sources only; no personal contact data; no full-text reproduction.
- No investment or legal advice.
- Samples show format; figures are point-in-time.

MIT licensed.
