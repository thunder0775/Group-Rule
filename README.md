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

使用 `config/shadowrocket.complete.conf.example` 作为完整配置模板（五组规则 + 电信/移动按备注自动分组）。规则文件中不包含代理策略；`AI / ⚡ 优选 / DIRECT / REJECT` 全部由 Shadowrocket 配置定义。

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

## Xray / v2rayN 自动更新地理规则

本仓库保留原有 Shadowrocket .list 工作流；sing-box SRS 自动更新模块已移除。新增 Xray 专用 geosite.dat / geoip.dat 编译发布模块，适用于需要继续使用 VLESS-XHTTP 的 Xray 核心。

### 编译内容

GitHub Actions 下载并校验 XTLS/Xray-rules-dat 提供的标准基础数据，然后追加 Group-Rule 自定义分类。不会用精简自定义数据覆盖 Xray 原有分类，原有 geosite:cn、private、广告分类及基础 GeoIP 分类继续保留。

新增域名分类：
- geosite:gr-reject
- geosite:gr-china
- geosite:gr-ai-openai、geosite:gr-ai-anthropic、geosite:gr-ai-gemini、geosite:gr-ai-copilot、geosite:gr-ai-xai、geosite:gr-ai-meta、geosite:gr-ai-perplexity
- geosite:gr-tiktok
- geosite:gr-streaming、geosite:gr-gaming、geosite:gr-developer、geosite:gr-social、geosite:gr-shopping、geosite:gr-service、geosite:gr-global

包含 IP-CIDR 的分类另外提供同名 geoip:gr-* 标签；没有 IP 段的分类不生成空 GeoIP 分类。

### v2rayN 7.25.6 设置

将 guiNConfig.json 的 ConstItem.GeoSourceUrl 设置为下面的 URL 模板：

    {
      "ConstItem": {
        "GeoSourceUrl": "https://raw.githubusercontent.com/thunder0775/Group-Rule/main/rules/xray/{0}.dat"
      }
    }

{0} 是 v2rayN 下载器的格式占位符，运行时会分别请求 geosite.dat 和 geoip.dat，保存到 Xray 资源目录（v2rayN Windows 目录下的 bin）。保留 GuiItem.AutoUpdateInterval 大于 0，v2rayN 会按该小时数自动更新 Geo 文件；你的原始 GUI 配置当前为 10 小时。首次切换数据源后，可在 v2rayN 更新界面手动执行一次 Geo 文件更新。

Xray 节点核心保持 Xray，不要切换到 sing-box。v2rayN 7.25.6 的 UpdateService.GetGeoFilesRequest 会使用 ConstItem.GeoSourceUrl 下载这两个固定文件名；TaskManager.UpdateTaskRunGeo 按 GuiItem.AutoUpdateInterval 触发更新。

### Xray 路由写法

域名与 IP 分类需要分别建规则。Xray 一条路由规则中的多个不同匹配字段是 AND 关系，所以不要把 domain 与 ip 放在同一条规则里来模拟 Shadowrocket 的 RULE-SET（其语义是列表项目命中任一项即可）。

示例（同一出口，连续添加两条）：

    [
      {
        "type": "field",
        "domain": ["geosite:gr-reject"],
        "outboundTag": "block"
      },
      {
        "type": "field",
        "ip": ["geoip:gr-reject"],
        "outboundTag": "block"
      }
    ]

AI / TikTok / 其他策略分类同理，将出口设置为对应的节点组。Xray 路由顺序仍需遵循 reject → 自定义例外 → china → AI → TikTok → 其他分类 → GEOIP CN → final。

### 转换边界

- DOMAIN → Xray Full；DOMAIN-SUFFIX → Domain（根域与子域）；DOMAIN-KEYWORD → Substr；IP-CIDR / IP-CIDR6 → GeoIP CIDR。
- URL-REGEX 与 USER-AGENT 无法等价转换成 Xray 路由匹配条件，不会伪转换；原始 .list 保留，具体行及数量记录在 rules/xray/unsupported-rules.txt 与编译报告中。
- 当前 15 个输入没有 no-resolve 标记。需要保持不主动解析域名来进行 IP 匹配时，Xray 的 domainStrategy 保持 AsIs。
- IPv6 放行/丢弃、STUN 端口、DNS 远程/直连选择仍属于客户端路由/DNS 配置，不写进 dat 文件。

### 文件

- rules/xray/geosite.dat：标准 geosite 数据 + Group-Rule 域名分类
- rules/xray/geoip.dat：标准 geoip-lite 数据 + Group-Rule IP 分类
- rules/xray/route-tags.json：每个分类对应的 domain/ip 标签清单
- rules/xray/compile-report.json：分类数量、被忽略规则和哈希
- rules/xray/unsupported-rules.txt：无法等价转换的原始规则
- rules/xray/SHA256SUMS：最终 dat 文件 SHA256

