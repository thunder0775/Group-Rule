# Group-Rule 重构（五组，已合并 main）

目的：①AI与干净网络走住宅 ②过滤广告 ③国内不可达走优选 ④国内直连。不分大流量。
5-6人共用同一套节点/住宅；小火箭与 Xray 两套对齐（五组标签一一对应，见 rules/refactor/route-tags.json）。

五组：reject(REJECT) / china(DIRECT) / ai(住宅，含支付与账号登录干净例外) / tiktok(住宅) / proxy(优选，global+social/gaming/shopping/developer/service/streaming 合并)。
优先级 reject>china>ai>tiktok>proxy，跨组去重。
Qwen/DeepSeek/Kimi 不进 AI。auth0.com 全域不进住宅，只留厂商子域。
广告大源 Vincent-Loeng 加回（目的大于性能）。

引擎：scripts/group_engine.py 本体进仓库，workflow 每日顺序 rule_engine(compiled 基线) → group_engine(五组) → compile_xray_geodata(五标签 dat)。config/groups.json 结构化落盘干净例外 extra_rules、Vincent 大源 remote_sources（超时/失败报错/条数下限熔断）、exclude/not_in_ai/whitelist 与每组 min_count 防塌方护栏，不达标不落盘。旧 atomic/compiled 保留过渡。

v2rayN 路由示例（顺序）：geosite:gr-reject→block，geosite:gr-china→direct，geosite:gr-ai→住宅，geosite:gr-tiktok→住宅，geosite:gr-proxy→优选，geoip:cn→direct，final→优选。域名与IP规则分开建（Xray AND语义）。

运营商对应：小火箭按备注正则分电信/移动组 url-test（用户确认无联通用户，不设联通组） + SSID 示例；彻底自动靠入口域名分线路解析（规则层不动）。v2rayN 无备注自动分组，靠订阅分组/手动选。

切换步骤：1) 5-6人手动更新小火箭配置（换 refactor 模板五组 RULE-SET，main 路径）2) v2rayN 2-3人更新路由标签为 gr-reject/gr-china/gr-ai/gr-tiktok/gr-proxy（旧 gr-ai-* 等标签已消失；china/tiktok 无 geoip，只建 geosite）3) 实测 muse.ai/perplexity 出口住宅、广告、国内直连。

## 与 gist 实际配置对比的优化点
- 规则集 13 条 RULE-SET 收敛为五组 5 条，含 meta/perplexity（gist 缺，muse.ai 原走通用）。
- RULE-SET 补 update-interval=86400，规则每日自动拉取，不依赖手动更新配置。
- 保留 gist 骨架：DoH #proxy、block-quic、STUN REJECT-DROP、IPv6 REJECT、银行 skip-proxy、ccwu.cc/dpdns.org/dnshe.com 个人例外、URL Rewrite。
- AI 组正则保持 Grok专用|住宅；多网组排除住宅/Grok 不变。
- gist 需手动同步：五组 RULE-SET 行、update-interval（main 路径，合并后直接生效）。
