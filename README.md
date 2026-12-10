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

## Xray geosite.dat / geoip.dat 自动编译

除原有 Shadowrocket `.list` 外，Actions 还会从同一批 `rules/compiled/*.list` 生成 Xray 原生 GeoData 文件。这里**不使用 sing-box SRS**，也不会修改原始 `.list` 和原有 Shadowrocket 规则输出。

生成目录：`rules/xray/`

| 文件 | 用途 |
|---|---|
| `gr-geosite.dat` | 域名规则，Xray protobuf GeoSiteList 格式 |
| `gr-geoip.dat` | IPv4 / IPv6 CIDR，Xray protobuf GeoIPList 格式 |
| `compile-report.json` | 每个分类的输入、编译数量和跳过数量 |
| `unsupported-rules.txt` | 无法等价转换的原始规则及来源行号 |

### 分类标签

分类名保持 `config/priority.json` 的顺序。Xray 标签统一为大写：

| Group-Rule 分类 | geosite 域名规则 | geoip IP 规则 |
|---|---|---|
| reject | `GR-REJECT` | `GR-REJECT` |
| china | `GR-CHINA` | `GR-CHINA` |
| ai | `GR-AI` | `GR-AI` |
| tiktok | `GR-TIKTOK` | `GR-TIKTOK` |
| streaming | `GR-STREAMING` | `GR-STREAMING` |
| gaming | `GR-GAMING` | `GR-GAMING` |
| developer | `GR-DEVELOPER` | `GR-DEVELOPER` |
| social | `GR-SOCIAL` | `GR-SOCIAL` |
| shopping | `GR-SHOPPING` | `GR-SHOPPING` |
| service | `GR-SERVICE` | `GR-SERVICE` |
| global | `GR-GLOBAL` | `GR-GLOBAL` |

某分类没有 IP 规则时，不会在 `gr-geoip.dat` 中创建空标签；以编译报告为准。

### v2rayN / Xray 使用

1. 从仓库下载 `rules/xray/gr-geosite.dat` 和 `rules/xray/gr-geoip.dat`。
2. 将两个文件放到 **Xray 核心的 GeoData assets 目录**，与 Xray 默认的 `geosite.dat`、`geoip.dat` 放在同一目录。不要覆盖默认文件。
3. 在 v2rayN 使用 Xray 核心；路由规则的 Domain / IP 字段分别填写以下格式。出站标签仍由你的 v2rayN 配置决定。

域名规则示例：

```json
{
  "type": "field",
  "domain": ["ext:gr-geosite.dat:GR-REJECT"],
  "outboundTag": "block"
}
```

IP 规则示例：

```json
{
  "type": "field",
  "ip": ["ext:gr-geoip.dat:GR-CHINA"],
  "outboundTag": "direct"
}
```

例如 AI 分类使用 `ext:gr-geosite.dat:GR-AI`；流媒体分类使用 `ext:gr-geosite.dat:GR-STREAMING`。含有 IP 规则的分类，也可用对应的 `ext:gr-geoip.dat:GR-分类名`。路由顺序继续按原设计：reject → china → ai → tiktok → streaming → gaming → developer → social → shopping → service → global → final。

### 转换边界

- `DOMAIN` → Xray `Full`；`DOMAIN-SUFFIX` → Xray `Domain`（同时匹配主域和子域）；`DOMAIN-KEYWORD` → Xray `Substr`。
- `IP-CIDR` / `IP-CIDR6` → 对应分类的 GeoIP CIDR，原生保留 IPv4 / IPv6。
- `URL-REGEX` 和 `USER-AGENT` 不等价于 Xray GeoSite 域名规则，因此只记录在 `unsupported-rules.txt`，不伪转换。
- 未知规则类型、非法 CIDR、带有额外匹配修饰符的 IP 规则会使编译失败，避免静默改变规则含义。
- 编译器只读取 `rules/compiled/*.list`；原始规则抓取、审计、冲突裁决和 Shadowrocket 发布流程不变。

`Update Shadowrocket Rules` 与 `Monitor Upstream Rules` 都会在原有规则构建/审计通过后运行 Xray DAT 单元测试和编译步骤。只要上游规则有变化，生成的 DAT 与报告就会随规则一起更新、提交。
\n