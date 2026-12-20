# 重构 diff 报告（基线 main compiled，2026-12-21）

| 组 | 重构条数 | 基线对应 | 差异原因 |
|---|---|---|---|
| reject | 218802 | 2093 | Vincent大源加回（目的大于性能）；含与china/ai/proxy去重后净值 |
| china | 111066 | 111383 | reject优先裁决摘除重叠 |
| ai | 73 | 63 | +干净例外14条（PayPal/Braintree/Stripe/Google/Apple/微软账号），去重后净增10 |
| tiktok | 42 | 50 | reject/china/ai优先裁决 |
| proxy | 53620 | global51671+social156+gaming600+shopping456+developer153+service193+streaming676=53905 | 七类合并，跨组去重净减285 |

验证：muse.ai/perplexity.ai 在 ai；qwen 不在 ai；china 直连组独立；reject 量级恢复17万+；五组与 Xray 标签 gr-reject/gr-china/gr-ai/gr-tiktok/gr-proxy 一一对应。
遗留：Actions workflow 可能只触发 main，分支上不自动编译（未改 workflow，无权限）；Xray dat 需合并后由现有编译脚本按新标签生成或扩展 group_engine 输出 dat；旧 atomic 残留文件未清理。
