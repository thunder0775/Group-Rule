# 重构 diff 报告（基线 main compiled，2026-12-21）

| 组 | 重构条数 | 基线对应 | 差异原因 |
|---|---|---|---|
| reject | 218802 | 2093 | Vincent大源加回（目的大于性能）；含与china/ai/proxy去重后净值 |
| china | 111066 | 111383 | reject优先裁决摘除重叠 |
| ai | 73 | 63 | +干净例外14条（PayPal/Braintree/Stripe/Google/Apple/微软账号），去重后净增10 |
| tiktok | 42 | 50 | reject/china/ai优先裁决 |
| proxy | 53620 | global51671+social156+gaming600+shopping456+developer153+service193+streaming676=53905 | 七类合并，跨组去重净减285 |

验证：muse.ai/perplexity.ai 在 ai；qwen 不在 ai；china 直连组独立；reject 量级恢复17万+；五组与 Xray 标签 gr-reject/gr-china/gr-ai/gr-tiktok/gr-proxy 一一对应。
收尾（2026-12-21）：group_engine 已可复现五组（干净例外 14 条落盘 groups.json、Vincent 大源抓取带熔断、exclude/not_in_ai 生效、min_count 护栏），本地实跑与上表条数完全一致、零差异；workflow 已接入 group_engine，compile_xray 已切五标签。旧 atomic/compiled 保留过渡，未删除。
