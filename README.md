# Group-Rule

自己的 Shadowrocket 规则中心：自动抓取、独立容错、审计、去重、冲突检测、语义检查、编译发布。

## 核心原则

1. **规则与代理策略解耦**：`.list` 只包含匹配规则，不包含 `AI / DIRECT / PROXY / REJECT`。
2. **原子规则细分**：AI、流媒体、社交、开发、服务、国内、拦截分别维护。
3. **单源隔离**：某个远程源失败，只保留该原子规则的上一稳定版本，其余规则继续更新。
4. **多源冗余**：同一原子规则可以配置多个上游；健康源并集进入原子规则，单个上游故障不会拖垮整体。
5. **自动健康审计**：检查 HTTP、HTML 错误页、规则数量骤降/暴增、无效规则比例、重定向主机变化。
6. **规则质量审计**：检查 DOMAIN、DOMAIN-SUFFIX、CIDR 的格式与语义，识别危险的短 `DOMAIN-KEYWORD`。
7. **跨分类裁决**：完全相同规则按 `config/priority.json` 自动保留最高优先级分类；原子文件不被改写。
8. **语义冗余只审计不盲删**：父域覆盖子域、父 CIDR 覆盖子网等情况进入报告，避免因为自动清理造成分流范围变化。
9. **编译输出自检**：生成后再次检查规则格式、策略泄漏、DOMAIN/CIDR 合法性。
10. **发布闸门**：`BLOCK` 问题会使 Actions 失败并禁止提交生成结果；`WARNING` 保留 Last Known Good 并继续其他原子规则；`INFO` 仅记录。
11. **历史变化追踪**：记录上游 SHA、规则数、首次发现、最近变化与连续未变化次数。
12. **小火箭只负责分流**：代理策略完全写在自己的 Shadowrocket 配置里。

## 审计层级

`上游可用性 → 内容完整性 → 规则结构 → 规则语义 → 跨分类冲突 → 编译输出 → 发布闸门`

审计结果分为：

- `BLOCK`：禁止本次生成结果进入 Git 提交，例如配置错误、无 Last Known Good 的原子规则不可用、编译输出非法。
- `ERROR`：严重运行异常，作为后续扩展保留级别。
- `WARNING`：源异常、重定向主机变化、危险关键词等，记录并按故障隔离策略继续。
- `INFO`：语义冗余等信息，不改变规则。

## 小火箭订阅

使用 `config/shadowrocket.conf.example` 作为配置模板。规则文件中不包含代理策略；`AI / ⚡ 优选 / DIRECT / REJECT` 全部由 Shadowrocket 配置定义。

## 自动更新

GitHub Actions 每天自动更新，也支持手动 `workflow_dispatch`。配置、脚本或规则源变更时会自动运行；生成内容无变化则不提交，并通过并发控制避免多个构建同时推送。发布闸门失败时仍会输出完整审计报告，但不会提交生成规则。

## 输出

- `rules/atomic/**`：细粒度、可独立审计的规则
- `rules/compiled/**`：按类别合并并完成精确冲突裁决的规则
- `reports/latest.md`：人类可读审计报告
- `reports/latest.json`：机器可读审计结果
- `reports/source-history.json`：上游 SHA/规则数历史，用于异常变化检测

## 健康阈值

在 `config/sources.json` 的 `health` 中统一控制：

- `min_rules`：单源最低有效规则数
- `min_rule_ratio`：相对历史规则数的最低保留比例
- `max_rule_ratio`：相对历史规则数的最高增长比例
- `max_invalid_ratio`：允许的无效行比例
- `max_audit_samples`：报告中保留的详细样本数量

单个源也可以覆盖这些阈值，不需要修改引擎代码。

## 首次部署

仓库部署完成后，在 GitHub Actions 页面手动运行一次 **Update Shadowrocket Rules**，生成第一批远程规则文件。
## sing-box / v2rayN 远程规则自动更新

GitHub Actions 在原有规则审计与编译完成后，使用固定版本 **sing-box 1.14.4** 将下列 15 个 `.list` 输入编译为二进制 `.srs`，并与原有 `.list` 一起提交。原有 Shadowrocket 输出和编译流程不变。

| 规则集 | 输入文件 | v2rayN Domain 值 |
|---|---|---|
| reject | `rules/compiled/reject.list` | `geosite:gr-reject` |
| china | `rules/compiled/china.list` | `geosite:gr-china` |
| OpenAI | `rules/atomic/ai/openai.list` | `geosite:gr-ai-openai` |
| Anthropic | `rules/atomic/ai/anthropic.list` | `geosite:gr-ai-anthropic` |
| Gemini | `rules/atomic/ai/gemini.list` | `geosite:gr-ai-gemini` |
| Copilot | `rules/atomic/ai/copilot.list` | `geosite:gr-ai-copilot` |
| xAI | `rules/atomic/ai/xai.list` | `geosite:gr-ai-xai` |
| TikTok | `rules/compiled/tiktok.list` | `geosite:gr-tiktok` |
| streaming | `rules/compiled/streaming.list` | `geosite:gr-streaming` |
| gaming | `rules/compiled/gaming.list` | `geosite:gr-gaming` |
| developer | `rules/compiled/developer.list` | `geosite:gr-developer` |
| social | `rules/compiled/social.list` | `geosite:gr-social` |
| shopping | `rules/compiled/shopping.list` | `geosite:gr-shopping` |
| service | `rules/compiled/service.list` | `geosite:gr-service` |
| global | `rules/compiled/global.list` | `geosite:gr-global` |

### v2rayN 设置

1. 下载 [v2rayn_custom_rulesets.json](https://raw.githubusercontent.com/thunder0775/Group-Rule/main/rules/singbox/v2rayn_custom_rulesets.json) 保存到本机。它是 v2rayN 使用的本地规则集清单，不是 SRS 本体。
2. v2rayN 使用 sing-box 核心，在路由规则设置的「自定义 sing-box Rule Set 路径」中选择这个 JSON 文件。
3. 在每条路由规则的 Domain 字段填写上表对应的 `geosite:gr-*` 值，并按本机已有出站标签设置 outbound。规则优先级仍由 v2rayN 路由规则顺序决定；SRS 只提供匹配数据，不内置 `DIRECT / REJECT / AI / 策略选择`。
4. 按当前分流设计，路由规则顺序应保持：reject → 自定义直连例外 → china → AI 原子规则 → TikTok → streaming → gaming → developer → social → shopping → service → global → GEOIP CN → final。

清单中的远程规则集 `update_interval` 为 `1d`。以后 Actions 更新并提交同名 `.srs` 文件后，sing-box 会按间隔自动重新获取；本地 JSON 清单通常只需设置一次。

### 转换边界

- `DOMAIN`、`DOMAIN-SUFFIX`、`DOMAIN-KEYWORD`、`IP-CIDR` 和 `IP-CIDR6` 转为 sing-box 对应字段；`DOMAIN-SUFFIX` 保持不带前导点，使根域及子域都匹配；`.list` 原文件不作修改。
- `URL-REGEX` 与 `USER-AGENT` 无法在 sing-box 路由规则集中等价表达，因此不会伪转换。被跳过的原始行会写入 `rules/singbox/unsupported-rules.txt`，数量和分类写入 `compile-report.json`。
- Clash 的 `no-resolve` 没有可直接写入 SRS 的逐规则等价字段。若选定输入中出现该标记，编译会失败并阻止发布，避免静默改变语义。静态 IPv6 放行/丢弃和 STUN 端口规则应继续作为 v2rayN 普通路由规则单独配置，不属于这些远程分类 SRS。
- AI/TikTok 等出站策略、DNS 强制远程解析、IPv6 默认丢弃和最终兜底均不写进 SRS；仍由 v2rayN 的路由/DNS 配置负责。

产物位于 `rules/singbox/`：`gr-*.srs`、`v2rayn_custom_rulesets.json`、`compile-report.json` 和 `unsupported-rules.txt`。
