# Group-Rule 重构（refactor 分支并行验证）

目的：①AI与干净网络走住宅 ②过滤广告 ③国内不可达走优选 ④国内直连。不分大流量。
5-6人共用同一套节点/住宅；小火箭与 Xray 两套对齐（五组标签一一对应，见 rules/refactor/route-tags.json）。

五组：reject(REJECT) / china(DIRECT) / ai(住宅，含支付与账号登录干净例外) / tiktok(住宅) / proxy(优选，global+social/gaming/shopping/developer/service/streaming 合并)。
优先级 reject>china>ai>tiktok>proxy，跨组去重。
Qwen/DeepSeek/Kimi 不进 AI。auth0.com 全域不进住宅，只留厂商子域。
广告大源 Vincent-Loeng 加回（目的大于性能）。

引擎：scripts/group_engine.py 本体进仓库，不再物化 payload；config/groups.json 为源层与排除/白名单一等公民配置；格式校验拒绝非法规则。

v2rayN 路由示例（顺序）：geosite:gr-reject→block，geosite:gr-china→direct，geosite:gr-ai→住宅，geosite:gr-tiktok→住宅，geosite:gr-proxy→优选，geoip:cn→direct，final→优选。域名与IP规则分开建（Xray AND语义）。

运营商对应：小火箭按备注正则分电信/移动/联通组 url-test + SSID 示例；彻底自动靠入口域名分线路解析（规则层不动）。v2rayN 无备注自动分组，靠订阅分组/手动选。

切换步骤：1) 分支验证五组与 diff 2) 用户确认后合并 main 3) 5-6人手动更新小火箭配置（换 refactor 模板五组 RULE-SET）4) v2rayN 2-3人更新路由标签 5) 实测 muse.ai/perplexity 出口住宅、广告、国内直连。
