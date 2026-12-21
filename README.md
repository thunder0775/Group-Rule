# Group-Rule

自己的 Shadowrocket 规则中心：自动抓取、独立容错、审计、去重、冲突检测、语义检查、编译发布。

## 核心原则

五组分流：reject（广告拦截）/ china（国内直连）/ ai（AI 与干净网络走住宅）/
tiktok（住宅）/ proxy（国内不可达走优选），优先级 reject>china>ai>tiktok>proxy。

1. **规则与代理策略解耦**：`.list` 只包含匹配规则，策略写在小火箭配置里。
2. **单引擎直抓上游**：`scripts/group_engine.py` 按 `config/sources.json` 与
   `config/groups.json` 直抓上游，内存完成策略一致性、冲突裁决、post_filter、
   TikTok 拆分、china 清洗与五组去重，只落盘五组产物。
3. **Fail-closed**：任一上游抓取失败/为空/超限，或任一组低于 `min_count`，
   在写文件前报错退出，旧产物保持不变。
4. **china 直连双源**：只允许两个批准上游，且经域名限定、非 CN TLD、
   海外域名与代理重叠清洗和回归检查。
5. **小火箭与 Xray 对齐**：五组标签一一对应（gr-reject/gr-china/gr-ai/
   gr-tiktok/gr-proxy），reject/china 另有拆分分片兼容小文件拉取。

## 小火箭订阅

使用 `config/shadowrocket.complete.conf.example` 作为完整配置模板（五组规则 + 电信/移动按备注自动分组）。规则文件中不包含代理策略；`AI / ⚡ 优选 / DIRECT / REJECT` 全部由 Shadowrocket 配置定义。

## 自动更新

GitHub Actions 每天自动更新，也支持手动 `workflow_dispatch`。配置、脚本或规则源变更时会自动运行；生成内容无变化则不提交，并通过并发控制避免多个构建同时推送。发布闸门失败时仍会输出完整审计报告，但不会提交生成规则。

## 输出

- `rules/refactor/{reject,china,ai,tiktok,proxy}.list`：五组完整规则
- `rules/refactor/reject-1..5.list`、`china-1..3.list`：拆分分片（拼接与完整文件一致）
- `rules/refactor/route-tags.json`：五组策略、Xray 标签与条数
- `rules/refactor/source-hashes.json`：上游内容哈希，供监控判断变化
- `rules/xray/`：geosite.dat / geoip.dat 等 Xray 产物

## 首次部署

仓库部署完成后，在 GitHub Actions 页面手动运行一次 **Update Shadowrocket Rules**，生成第一批远程规则文件。

## Xray / v2rayN 自动更新地理规则

Xray 专用 geosite.dat / geoip.dat 由同一流水线编译发布，适用于 Xray 核心。

### 编译内容

GitHub Actions 下载并校验 XTLS/Xray-rules-dat 提供的标准基础数据，然后追加 Group-Rule 自定义分类。不会用精简自定义数据覆盖 Xray 原有分类，原有 geosite:cn、private、广告分类及基础 GeoIP 分类继续保留。

新增域名分类（五组）：
- geosite:gr-reject（另有 geoip:gr-reject）
- geosite:gr-china
- geosite:gr-ai（另有 geoip:gr-ai）
- geosite:gr-tiktok
- geosite:gr-proxy（另有 geoip:gr-proxy）

包含 IP-CIDR 的分类另外提供同名 geoip:gr-* 标签；没有 IP 段的分类不生成空 GeoIP 分类。

### v2rayN 7.25.6 设置

将 guiNConfig.json 的 ConstItem.GeoSourceUrl 设置为下面的 URL 模板：

    {
      "ConstItem": {
        "GeoSourceUrl": "https://raw.laoyoutiao.link/thunder0775/Group-Rule/main/rules/xray/{0}.dat"
      }
    }

上面用镜像地址，国内直连 raw.githubusercontent.com 经常失败导致 Geo 更新不生效、核心因缺 gr- 标签启动失败；镜像不可用时可换回 https://raw.githubusercontent.com/thunder0775/Group-Rule/main/rules/xray/{0}.dat。{0} 是 v2rayN 下载器的格式占位符，运行时会分别请求 geosite.dat 和 geoip.dat，保存到 Xray 资源目录（v2rayN Windows 目录下的 bin）。保留 GuiItem.AutoUpdateInterval 大于 0，v2rayN 会按该小时数自动更新 Geo 文件；你的原始 GUI 配置当前为 10 小时。首次切换数据源后，可在 v2rayN 更新界面手动执行一次 Geo 文件更新。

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
- 需要保持不主动解析域名来进行 IP 匹配时，Xray 的 domainStrategy 保持 AsIs。
- IPv6 放行/丢弃、STUN 端口、DNS 远程/直连选择仍属于客户端路由/DNS 配置，不写进 dat 文件。

### 文件

- rules/xray/geosite.dat：标准 geosite 数据 + Group-Rule 域名分类
- rules/xray/geoip.dat：标准 geoip-lite 数据 + Group-Rule IP 分类
- rules/xray/route-tags.json：每个分类对应的 domain/ip 标签清单
- rules/xray/compile-report.json：分类数量、被忽略规则和哈希
- rules/xray/unsupported-rules.txt：无法等价转换的原始规则
- rules/xray/SHA256SUMS：最终 dat 文件 SHA256

