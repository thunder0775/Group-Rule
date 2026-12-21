# Group-Rule 重构（五组，已合并 main）

目的：①AI与干净网络走住宅 ②过滤广告 ③国内不可达走优选 ④国内直连。不分大流量。
5-6人共用同一套节点/住宅；小火箭与 Xray 两套对齐（五组标签一一对应，见 rules/refactor/route-tags.json）。

五组：reject(REJECT) / china(DIRECT) / ai(住宅，含支付与账号登录干净例外) / tiktok(住宅) / proxy(优选，global+social/gaming/shopping/developer/service/streaming 合并)。
优先级 reject>china>ai>tiktok>proxy，跨组去重。
Qwen/DeepSeek/Kimi 不进 AI。auth0.com 全域不进住宅，只留厂商子域。
广告大源 Vincent-Loeng 加回（目的大于性能）。

引擎：scripts/group_engine.py 本体进仓库，workflow 每日顺序 rule_engine(compiled 基线) → group_engine(五组) → compile_xray_geodata(五标签 dat)。config/groups.json 结构化落盘干净例外 extra_rules、Vincent 大源 remote_sources（超时/失败报错/条数下限熔断）、exclude/not_in_ai/whitelist 与每组 min_count 防塌方护栏，不达标不落盘。旧 atomic/compiled 保留过渡。

v2rayN 路由示例（顺序）：geosite:gr-reject→block，geosite:gr-china→direct，geosite:gr-ai→住宅，geosite:gr-tiktok→住宅，geosite:gr-proxy→优选，geoip:cn→direct，final→优选。域名与IP规则分开建（Xray AND语义）。

运营商自动分配（完整配置 config/shadowrocket.complete.conf.example）：
- 节点备注标注运营商名（含「电信」或「移动」）；📡 电信 / 📱 移动 组以 policy-regex-filter=电信 / 移动 自动筛选对应节点，url-test 每 600 秒测速自动选最快（tolerance=100）。
- ⚡ 多网组正则排除住宅/Grok，收全部优选兜底；🧠 AI 组只收备注含「住宅」或「Grok专用」的节点，住宅节点备注必须带「住宅」。
- 🚀 策略选择里手动选电信/移动/多网。客户端无法感知本地运营商：换网络需手动切组，或用小火箭 SSID 策略按 WiFi 名自动切换（家里 WiFi 电信、手机流量移动的场景）。
- 用户确认无联通用户，不设联通组。彻底自动靠入口域名分线路解析（规则层不动）。v2rayN 无备注自动分组，靠订阅分组/手动选。
- 完整配置以 gist 实际配置为基准：General 全保留、11 条 RULE-SET update-interval=86400（reject 拆 5 份、china 拆 3 份）、个人例外、STUN/IPv6/GEOIP/FINAL、Host、URL Rewrite；[Proxy] 为订阅占位说明，订阅名默认「优选」，不同名需改各组引用。

残留清理（2026-12-21）：删除已从 sources.json 移除、无任何 workflow/模板/docs 引用的 atomic 残留 9 个（gaming/epic、nintendo、sony、steam，service/baidu、bilibili、douyin、xiaohongshu、zhihu）与旧模板 config/shadowrocket.conf.example。rules/compiled 是 group_engine 基线、rules/atomic 其余文件是旧引擎输入、scripts/post_filter.py 被 split_tiktok 导入，均在用不删；待 group_engine 改为直抓上游后再清。

切换步骤：1) 5-6人手动更新小火箭配置（换 refactor 模板 11 条 RULE-SET，main 路径）2) v2rayN 2-3人更新路由标签为 gr-reject/gr-china/gr-ai/gr-tiktok/gr-proxy（旧 gr-ai-* 等标签已消失；china/tiktok 无 geoip，只建 geosite）3) 实测 muse.ai/perplexity 出口住宅、广告、国内直连。

## 与 gist 实际配置对比的优化点
- 规则集 13 条旧 RULE-SET 收敛为五组语义、11 条文件引用：reject 拆 reject-1..5、china 拆 china-1..3，ai/tiktok/proxy 各 1 条，含 meta/perplexity（gist 缺，muse.ai 原走通用）。完整 reject.list/china.list 继续生成，兼容旧配置与 Xray。
- RULE-SET 补 update-interval=86400，规则每日自动拉取，不依赖手动更新配置。
- 保留 gist 骨架：DoH #proxy、block-quic、STUN REJECT-DROP、IPv6 REJECT、银行 skip-proxy、ccwu.cc/dpdns.org/dnshe.com 个人例外、URL Rewrite。
- AI 组正则保持 Grok专用|住宅；多网组排除住宅/Grok 不变。
- gist 需手动同步：11 条 RULE-SET 行、update-interval（main 路径，合并后直接生效）。
