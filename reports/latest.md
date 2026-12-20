# Group-Rule 审计报告

生成时间：`2026-12-20T19:08:13+00:00`
发布闸门：**PASS**

## 审计等级

- `BLOCK`：禁止本次生成结果进入 Git 提交。
- `ERROR`：严重运行异常。
- `WARNING`：记录并继续，异常原子规则使用 Last Known Good。
- `INFO`：信息类质量提示。

## 总体质量

- 精确重复出现次数：`1664`
- 同分类重复规则：`87`
- 跨分类重复规则：`1563`
- DOMAIN 语义冗余：`6191`
- CIDR 语义冗余：`429`
- 无效 DOMAIN：`0`
- 无效 CIDR：`0`
- 高风险 DOMAIN-KEYWORD：`4`
- reject 与代理域重叠已剔除：`47285`
- 父子策略分裂（跨代理分类）：`0`
- 子域并入父分类：`396`

## 分类统计

- `ai`：85 条
- `streaming`：1791 条
- `social`：195 条
- `developer`：149 条
- `gaming`：596 条
- `shopping`：452 条
- `service`：237 条
- `global`：51634 条
- `china`：120359 条
- `reject`：171664 条

## 闸门结果

- `INFO`：`4`
- `WARNING`：`1`

### Findings

- **WARNING** `risky_domain_keyword`
- **INFO** `semantic_domain_redundancy`
- **INFO** `semantic_cidr_redundancy`
- **INFO** `reject_proxy_overlap_sanitized`
- **INFO** `child_collapsed_to_parent_category`

## 语义冗余

DOMAIN 父子覆盖：`6191`（排除裸 TLD）
CIDR 父网覆盖子网：`429`

### DOMAIN 示例

- `DOMAIN,1l-hit.mail.ru` ← `DOMAIN-SUFFIX,mail.ru`
- `DOMAIN,1l-hit.vkplay.ru` ← `DOMAIN-SUFFIX,vkplay.ru`
- `DOMAIN,8le8le.com` ← `DOMAIN-SUFFIX,8le8le.com`
- `DOMAIN,a0.app.xiaomi.com` ← `DOMAIN-SUFFIX,xiaomi.com`
- `DOMAIN,aaid.umeng.com` ← `DOMAIN-SUFFIX,umeng.com`
- `DOMAIN,ad-api.4pyun.com` ← `DOMAIN-SUFFIX,4pyun.com`
- `DOMAIN,ad-channel.diwodiwo.xyz` ← `DOMAIN-SUFFIX,diwodiwo.xyz`
- `DOMAIN,ad-display.diwodiwo.xyz` ← `DOMAIN-SUFFIX,diwodiwo.xyz`
- `DOMAIN,ad-files.4pyun.com` ← `DOMAIN-SUFFIX,4pyun.com`
- `DOMAIN,ad-sdk-config.youdao.com` ← `DOMAIN-SUFFIX,youdao.com`
- `DOMAIN,ad-splash-tracking.hktvmall.com` ← `DOMAIN-SUFFIX,ad-splash-tracking.hktvmall.com`
- `DOMAIN,ad-splash.hktvmall.com` ← `DOMAIN-SUFFIX,ad-splash.hktvmall.com`
- `DOMAIN,ad.51wnl.com` ← `DOMAIN-SUFFIX,51wnl.com`
- `DOMAIN,ad.api.3g.youku.com` ← `DOMAIN-SUFFIX,youku.com`
- `DOMAIN,ad.bn.netease.com` ← `DOMAIN-SUFFIX,netease.com`
- `DOMAIN,ad.bwton.com` ← `DOMAIN-SUFFIX,bwton.com`
- `DOMAIN,ad.cctv.com` ← `DOMAIN-SUFFIX,ad.cctv.com`
- `DOMAIN,ad.duoduo.link` ← `DOMAIN-SUFFIX,duoduo.link`
- `DOMAIN,ad.gameley.com` ← `DOMAIN-SUFFIX,ad.gameley.com`
- `DOMAIN,ad.maoyan.com` ← `DOMAIN-SUFFIX,maoyan.com`
- `DOMAIN,ad.ozone.ru` ← `DOMAIN-SUFFIX,ozone.ru`
- `DOMAIN,ad.partner.gifshow.com` ← `DOMAIN-SUFFIX,gifshow.com`
- `DOMAIN,ad.player.baidu.com` ← `DOMAIN-SUFFIX,baidu.com`
- `DOMAIN,ad.qq.com` ← `DOMAIN-SUFFIX,ad.qq.com`
- `DOMAIN,ad.shenshiads.com` ← `DOMAIN-SUFFIX,shenshiads.com`
- `DOMAIN,ad.shunchangzhixing.com` ← `DOMAIN-SUFFIX,ad.shunchangzhixing.com`
- `DOMAIN,ad.tencentmusic.com` ← `DOMAIN-SUFFIX,ad.tencentmusic.com`
- `DOMAIN,ad.toutiao.com` ← `DOMAIN-SUFFIX,toutiao.com`
- `DOMAIN,ad.v3mh.com` ← `DOMAIN-SUFFIX,v3mh.com`
- `DOMAIN,ad.ximalaya.com` ← `DOMAIN-SUFFIX,ximalaya.com`
- `DOMAIN,ad.xunkids.com` ← `DOMAIN-SUFFIX,xunkids.com`
- `DOMAIN,ad.zijieapi.com` ← `DOMAIN-SUFFIX,ad.zijieapi.com`
- `DOMAIN,ad4.mail.ru` ← `DOMAIN-SUFFIX,mail.ru`
- `DOMAIN,ad4.sina.com.cn` ← `DOMAIN-SUFFIX,sina.com.cn`
- `DOMAIN,adapi.izuiyou.com` ← `DOMAIN-SUFFIX,izuiyou.com`
- `DOMAIN,adapi.yynetwk.com` ← `DOMAIN-SUFFIX,yynetwk.com`
- `DOMAIN,adash-emas.cn-hangzhou.aliyuncs.com` ← `DOMAIN-SUFFIX,adash-emas.cn-hangzhou.aliyuncs.com`
- `DOMAIN,adashbc.ut.taobao.com` ← `DOMAIN-SUFFIX,taobao.com`
- `DOMAIN,adashx.m.taobao.com` ← `DOMAIN-SUFFIX,adashx.m.taobao.com`
- `DOMAIN,adashxgc.ut.taobao.com` ← `DOMAIN-SUFFIX,taobao.com`
- `DOMAIN,adblogger.vk.com` ← `DOMAIN-SUFFIX,vk.com`
- `DOMAIN,adblogger.vk.ru` ← `DOMAIN-SUFFIX,vk.ru`
- `DOMAIN,adbox.sina.com.cn` ← `DOMAIN-SUFFIX,sina.com.cn`
- `DOMAIN,adcanvas.com` ← `DOMAIN-SUFFIX,adcanvas.com`
- `DOMAIN,adcdn.tencentmusic.com` ← `DOMAIN-SUFFIX,tencentmusic.com`
- `DOMAIN,adclick.tencentmusic.com` ← `DOMAIN-SUFFIX,tencentmusic.com`
- `DOMAIN,adcolony.com` ← `DOMAIN-SUFFIX,adcolony.com`
- `DOMAIN,addata.jd.com` ← `DOMAIN-SUFFIX,jd.com`
- `DOMAIN,adeventtracker.spotify.com` ← `DOMAIN-SUFFIX,spotify.com`
- `DOMAIN,adexpo.tencentmusic.com` ← `DOMAIN-SUFFIX,tencentmusic.com`

### CIDR 示例

- `IP-CIDR,0.0.0.1/32` ← `reject/advertising`
- `IP-CIDR,1.12.12.12/32` ← `china/domains`
- `IP-CIDR,1.3.0.10/32` ← `china/domains`
- `IP-CIDR,101.124.19.122/32` ← `china/domains`
- `IP-CIDR,101.201.29.182/32` ← `china/domains`
- `IP-CIDR,101.226.10.8/32` ← `china/domains`
- `IP-CIDR,101.227.200.0/24` ← `china/domains`
- `IP-CIDR,101.227.97.240/32` ← `china/domains`
- `IP-CIDR,101.251.211.235/32` ← `china/domains`
- `IP-CIDR,101.35.204.35/32` ← `china/domains`
- `IP-CIDR,101.36.166.16/32` ← `china/domains`
- `IP-CIDR,103.224.222.208/32` ← `china/domains`
- `IP-CIDR,103.249.254.113/32` ← `china/domains`
- `IP-CIDR,103.37.152.97/32` ← `china/domains`
- `IP-CIDR,103.49.209.27/32` ← `reject/advertising`
- `IP-CIDR,103.75.152.210/32` ← `china/domains`
- `IP-CIDR,103.75.153.3/32` ← `china/domains`
- `IP-CIDR,106.11.25.31/32` ← `china/domains`
- `IP-CIDR,106.75.231.48/32` ← `china/domains`
- `IP-CIDR,106.75.231.48/32` ← `china/domains`
- `IP-CIDR,106.75.231.48/32` ← `reject/advertising`
- `IP-CIDR,106.75.65.90/32` ← `china/domains`
- `IP-CIDR,106.75.65.92/32` ← `china/domains`
- `IP-CIDR,109.123.233.251/32` ← `reject/advertising`
- `IP-CIDR,111.11.208.2/32` ← `china/domains`
- `IP-CIDR,111.175.220.160/29` ← `china/domains`
- `IP-CIDR,111.175.220.163/32` ← `china/domains`
- `IP-CIDR,111.175.220.163/32` ← `reject/advertising`
- `IP-CIDR,111.175.220.164/32` ← `china/domains`
- `IP-CIDR,111.175.220.164/32` ← `reject/advertising`
- `IP-CIDR,111.175.221.58/32` ← `china/domains`
- `IP-CIDR,111.206.22.0/24` ← `china/domains`
- `IP-CIDR,111.30.135.167/32` ← `china/domains`
- `IP-CIDR,111.30.159.168/32` ← `china/domains`
- `IP-CIDR,111.30.176.111/32` ← `china/domains`
- `IP-CIDR,111.63.135.0/24` ← `china/domains`
- `IP-CIDR,111.73.45.147/32` ← `china/domains`
- `IP-CIDR,112.124.115.215/32` ← `china/domains`
- `IP-CIDR,112.132.230.179/32` ← `china/domains`
- `IP-CIDR,112.29.211.120/32` ← `china/domains`
- `IP-CIDR,112.74.95.46/32` ← `china/domains`
- `IP-CIDR,113.12.83.4/31` ← `china/domains`
- `IP-CIDR,113.207.57.24/32` ← `china/domains`
- `IP-CIDR,113.57.230.88/32` ← `china/domains`
- `IP-CIDR,114.110.97.97/32` ← `china/domains`
- `IP-CIDR,114.112.163.232/32` ← `china/domains`
- `IP-CIDR,114.112.163.254/32` ← `china/domains`
- `IP-CIDR,114.119.160.0/21` ← `reject/advertising`
- `IP-CIDR,114.247.28.96/32` ← `china/domains`
- `IP-CIDR,114.247.28.96/32` ← `china/domains`

## reject 代理域重叠清理

剔除条数：`47285`（父域已在代理分类中的子域不再 REJECT）

- `DOMAIN-SUFFIX,0.avmarket.rs` ← covered by `None`
- `DOMAIN-SUFFIX,0186141170.apps.iocnt.de` ← covered by `None`
- `DOMAIN-SUFFIX,02ip.ru` ← covered by `None`
- `DOMAIN-SUFFIX,0427d7.se` ← covered by `None`
- `DOMAIN-SUFFIX,0816bvh.ru` ← covered by `None`
- `DOMAIN-SUFFIX,08ro35delw.ru` ← covered by `None`
- `DOMAIN-SUFFIX,0916video.ru` ← covered by `None`
- `DOMAIN-SUFFIX,0emm.com` ← covered by `None`
- `DOMAIN-SUFFIX,0pn.ru` ← covered by `None`
- `DOMAIN-SUFFIX,0srhzn032t.kempfkuechen.de` ← covered by `None`
- `DOMAIN-SUFFIX,10.im.cz` ← covered by `None`
- `DOMAIN-SUFFIX,1001paixnidia.fr` ← covered by `None`
- `DOMAIN-SUFFIX,104231.dtiblog.com` ← covered by `None`
- `DOMAIN-SUFFIX,1080872514.rsc.cdn77.org` ← covered by `None`
- `DOMAIN-SUFFIX,1090pjopm.de` ← covered by `None`
- `DOMAIN-SUFFIX,1097834592.rsc.cdn77.org` ← covered by `None`
- `DOMAIN-SUFFIX,10fbb07a4b0.se` ← covered by `None`
- `DOMAIN-SUFFIX,10q6e9ne5.de` ← covered by `None`
- `DOMAIN-SUFFIX,10sn95to9.de` ← covered by `None`
- `DOMAIN-SUFFIX,10x.yecstore.be` ← covered by `None`
- `DOMAIN-SUFFIX,1136838699.b-cdn.net` ← covered by `None`
- `DOMAIN-SUFFIX,1187531871.rsc.cdn77.org` ← covered by `None`
- `DOMAIN-SUFFIX,11g1ip22h.de` ← covered by `None`
- `DOMAIN-SUFFIX,1208344341.rsc.cdn77.org` ← covered by `None`
- `DOMAIN-SUFFIX,123-counter.de` ← covered by `None`
- `DOMAIN-SUFFIX,123hmdhjg2.dyndns.org` ← covered by `None`
- `DOMAIN-SUFFIX,130gelh8q.de` ← covered by `None`
- `DOMAIN-SUFFIX,137kfj65k.de` ← covered by `None`
- `DOMAIN-SUFFIX,13p76nnir.de` ← covered by `None`
- `DOMAIN-SUFFIX,1414.hexa.su` ← covered by `None`
- `DOMAIN-SUFFIX,1437953666.rsc.cdn77.org` ← covered by `None`
- `DOMAIN-SUFFIX,14cpoff22.de` ← covered by `None`
- `DOMAIN-SUFFIX,14fefmsjd.de` ← covered by `None`
- `DOMAIN-SUFFIX,1529462937.rsc.cdn77.org` ← covered by `None`
- `DOMAIN-SUFFIX,1548164934.rsc.cdn77.org` ← covered by `None`
- `DOMAIN-SUFFIX,1675450967.rsc.cdn77.org` ← covered by `None`
- `DOMAIN-SUFFIX,16ao.mathon.fr` ← covered by `None`
- `DOMAIN-SUFFIX,16iis7i2p.de` ← covered by `None`
- `DOMAIN-SUFFIX,16pr72tb5.de` ← covered by `None`
- `DOMAIN-SUFFIX,17co2k5a.de` ← covered by `None`
- `DOMAIN-SUFFIX,17do048qm.de` ← covered by `None`
- `DOMAIN-SUFFIX,180hits.de` ← covered by `None`
- `DOMAIN-SUFFIX,181m2fscr.de` ← covered by `None`
- `DOMAIN-SUFFIX,184c4i95p.de` ← covered by `None`
- `DOMAIN-SUFFIX,18tlm4jee.de` ← covered by `None`
- `DOMAIN-SUFFIX,191920.bambonature.de` ← covered by `None`
- `DOMAIN-SUFFIX,19515bia.de` ← covered by `None`
- `DOMAIN-SUFFIX,1991482557.rsc.cdn77.org` ← covered by `None`
- `DOMAIN-SUFFIX,1a8f9rq9c.de` ← covered by `None`
- `DOMAIN-SUFFIX,1aqi93ml4.de` ← covered by `None`

## 子域并入父分类

移动条数：`396`

- `DOMAIN-SUFFIX,disney.my.sentry.io`：`streaming/disney` → `ai/copilot`
- `DOMAIN-SUFFIX,reddituploads.com.cdn-cf.dropbox.com`：`social/reddit` → `developer/dropbox`
- `DOMAIN-SUFFIX,notary-submissions-prod.s3.us-west-2.amazonaws.com`：`developer/developer` → `streaming/netflix`
- `DOMAIN-SUFFIX,adcdownload.apple.com.akadns.net`：`service/apple` → `developer/developer`
- `DOMAIN-SUFFIX,cdn-cn1.apple-mapkit.com`：`service/apple` → `developer/developer`
- `DOMAIN-SUFFIX,cdn-cn2.apple-mapkit.com`：`service/apple` → `developer/developer`
- `DOMAIN-SUFFIX,cdn-cn3.apple-mapkit.com`：`service/apple` → `developer/developer`
- `DOMAIN-SUFFIX,cdn-cn4.apple-mapkit.com`：`service/apple` → `developer/developer`
- `DOMAIN-SUFFIX,cdn.apple-mapkit.com`：`service/apple` → `developer/developer`
- `DOMAIN-SUFFIX,cdn1.apple-mapkit.com`：`service/apple` → `developer/developer`
- `DOMAIN-SUFFIX,cdn2.apple-mapkit.com`：`service/apple` → `developer/developer`
- `DOMAIN-SUFFIX,cdn3.apple-mapkit.com`：`service/apple` → `developer/developer`
- `DOMAIN-SUFFIX,cdn4.apple-mapkit.com`：`service/apple` → `developer/developer`
- `DOMAIN-SUFFIX,cds.apple.com.akadns.net`：`service/apple` → `developer/developer`
- `DOMAIN-SUFFIX,clientflow.apple.com.akadns.net`：`service/apple` → `developer/developer`
- `DOMAIN-SUFFIX,configuration.apple.com.akadns.net`：`service/apple` → `developer/developer`
- `DOMAIN-SUFFIX,download.developer.apple.com`：`service/apple` → `developer/developer`
- `DOMAIN-SUFFIX,init-p01md-lb.push-apple.com.akadns.net`：`service/apple` → `developer/developer`
- `DOMAIN-SUFFIX,init-p01st-lb.push-apple.com.akadns.net`：`service/apple` → `developer/developer`
- `DOMAIN-SUFFIX,init-s01st-lb.push-apple.com.akadns.net`：`service/apple` → `developer/developer`
- `DOMAIN-SUFFIX,mesu-cdn.apple.com.akadns.net`：`service/apple` → `developer/developer`
- `DOMAIN-SUFFIX,mesu-china.apple.com.akadns.net`：`service/apple` → `developer/developer`
- `DOMAIN-SUFFIX,stocks-sparkline-lb.apple.com.akadns.net`：`service/apple` → `developer/developer`
- `DOMAIN-SUFFIX,store.storeimages.apple.com.akadns.net`：`service/apple` → `developer/developer`
- `DOMAIN-SUFFIX,swcatalog-cdn.apple.com.akadns.net`：`service/apple` → `developer/developer`
- `DOMAIN-SUFFIX,swdist.apple.com.akadns.net`：`service/apple` → `developer/developer`
- `DOMAIN-SUFFIX,swscan-cdn.apple.com.akadns.net`：`service/apple` → `developer/developer`
- `DOMAIN-SUFFIX,weather-data.apple.com.akadns.net`：`service/apple` → `developer/developer`
- `DOMAIN,adeventtracker.spotify.com`：`global/proxy` → `streaming/spotify`
- `DOMAIN,adstudio-assets.scdn.co`：`global/proxy` → `streaming/spotify`
- `DOMAIN,alt1-mtalk.google.com`：`global/proxy` → `service/google`
- `DOMAIN,alt2-mtalk.google.com`：`global/proxy` → `service/google`
- `DOMAIN,alt3-mtalk.google.com`：`global/proxy` → `service/google`
- `DOMAIN,alt4-mtalk.google.com`：`global/proxy` → `service/google`
- `DOMAIN,alt5-mtalk.google.com`：`global/proxy` → `service/google`
- `DOMAIN,alt6-mtalk.google.com`：`global/proxy` → `service/google`
- `DOMAIN,analytics.google.com`：`global/proxy` → `service/google`
- `DOMAIN,bloodhound.spotify.com`：`global/proxy` → `streaming/spotify`
- `DOMAIN,copilot-telemetry-service.githubusercontent.com`：`global/proxy` → `developer/github`
- `DOMAIN,copilot-telemetry.githubusercontent.com`：`global/proxy` → `developer/github`
- `DOMAIN,dc.applicationinsights.azure.com`：`global/proxy` → `service/microsoft`
- `DOMAIN,disney.my.sentry.io`：`global/proxy` → `streaming/disney`
- `DOMAIN,firebaselogging.googleapis.com`：`global/proxy` → `service/google`
- `DOMAIN,gitlab-assets.oss-cn-hongkong.aliyuncs.com`：`global/proxy` → `developer/gitlab`
- `DOMAIN,live.applicationinsights.azure.com`：`global/proxy` → `service/microsoft`
- `DOMAIN,mtalk.google.com`：`global/proxy` → `service/google`
- `DOMAIN,o1158394.ingest.us.sentry.io`：`global/proxy` → `ai/copilot`
- `DOMAIN,o207216.ingest.sentry.io`：`global/proxy` → `ai/copilot`
- `DOMAIN,o207216.ingest.us.sentry.io`：`global/proxy` → `ai/copilot`
- `DOMAIN,o33249.ingest.sentry.io`：`global/proxy` → `ai/copilot`

## 跨分类冲突（最多 100 条）

- `DOMAIN,log1.cmpassport.com` → 胜出 `reject`；涉及 china, reject
- `DOMAIN,xz.pphimalayanrt.com` → 胜出 `china`；涉及 china, gaming
- `DOMAIN-SUFFIX,003store.com` → 胜出 `reject`；涉及 china, reject
- `DOMAIN-SUFFIX,100classicbooks.com` → 胜出 `gaming`；涉及 gaming, global
- `DOMAIN-SUFFIX,11222.com` → 胜出 `china`；涉及 china, global
- `DOMAIN-SUFFIX,165tchuang.com` → 胜出 `reject`；涉及 china, reject
- `DOMAIN-SUFFIX,17gouwuba.com` → 胜出 `reject`；涉及 china, reject
- `DOMAIN-SUFFIX,198game.com` → 胜出 `china`；涉及 china, global
- `DOMAIN-SUFFIX,1l1.cc` → 胜出 `reject`；涉及 china, reject
- `DOMAIN-SUFFIX,1rtb.com` → 胜出 `reject`；涉及 china, reject
- `DOMAIN-SUFFIX,1sapp.com` → 胜出 `reject`；涉及 china, reject
- `DOMAIN-SUFFIX,25662zubo23739.com` → 胜出 `reject`；涉及 china, reject
- `DOMAIN-SUFFIX,2girls1finger.org` → 胜出 `reject`；涉及 china, reject
- `DOMAIN-SUFFIX,2hua.com` → 胜出 `china`；涉及 china, global
- `DOMAIN-SUFFIX,3337723.com` → 胜出 `reject`；涉及 china, reject
- `DOMAIN-SUFFIX,360.com` → 胜出 `china`；涉及 china, global
- `DOMAIN-SUFFIX,360ads.com` → 胜出 `reject`；涉及 china, reject
- `DOMAIN-SUFFIX,365dmp.com` → 胜出 `reject`；涉及 china, reject
- `DOMAIN-SUFFIX,3721zh.com` → 胜出 `reject`；涉及 china, reject
- `DOMAIN-SUFFIX,39jz.com` → 胜出 `reject`；涉及 china, reject
- `DOMAIN-SUFFIX,3p8801.co` → 胜出 `reject`；涉及 china, reject
- `DOMAIN-SUFFIX,4009997658.com` → 胜出 `reject`；涉及 china, reject
- `DOMAIN-SUFFIX,50bang.org` → 胜出 `reject`；涉及 china, reject
- `DOMAIN-SUFFIX,51.la` → 胜出 `reject`；涉及 china, reject
- `DOMAIN-SUFFIX,518ad.com` → 胜出 `reject`；涉及 china, reject
- `DOMAIN-SUFFIX,54kefu.net` → 胜出 `reject`；涉及 china, reject
- `DOMAIN-SUFFIX,55726zubo56686.com` → 胜出 `reject`；涉及 china, reject
- `DOMAIN-SUFFIX,5684t.net` → 胜出 `china`；涉及 china, global
- `DOMAIN-SUFFIX,57573zubo36833.com` → 胜出 `reject`；涉及 china, reject
- `DOMAIN-SUFFIX,58pic.com` → 胜出 `china`；涉及 china, global
- `DOMAIN-SUFFIX,595image.com` → 胜出 `reject`；涉及 china, reject
- `DOMAIN-SUFFIX,5hffr1p22j.com` → 胜出 `reject`；涉及 china, reject
- `DOMAIN-SUFFIX,609999.xyz` → 胜出 `reject`；涉及 china, reject
- `DOMAIN-SUFFIX,61draw.com` → 胜出 `china`；涉及 china, global
- `DOMAIN-SUFFIX,6333.tv` → 胜出 `china`；涉及 china, global
- `DOMAIN-SUFFIX,644446.com` → 胜出 `reject`；涉及 china, reject
- `DOMAIN-SUFFIX,68287zubo85737.com` → 胜出 `reject`；涉及 china, reject
- `DOMAIN-SUFFIX,6d63d3.com` → 胜出 `reject`；涉及 china, reject
- `DOMAIN-SUFFIX,6fm4dcpj31.com` → 胜出 `reject`；涉及 china, reject
- `DOMAIN-SUFFIX,72qq.com` → 胜出 `china`；涉及 china, global
- `DOMAIN-SUFFIX,73336zubo25326.com` → 胜出 `reject`；涉及 china, reject
- `DOMAIN-SUFFIX,876920.com` → 胜出 `reject`；涉及 china, reject
- `DOMAIN-SUFFIX,880.net` → 胜出 `china`；涉及 china, global
- `DOMAIN-SUFFIX,88362zubo95838.com` → 胜出 `reject`；涉及 china, reject
- `DOMAIN-SUFFIX,8k69vb6421.com` → 胜出 `reject`；涉及 china, reject
- `DOMAIN-SUFFIX,91cy.app` → 胜出 `china`；涉及 china, global
- `DOMAIN-SUFFIX,91short.com` → 胜出 `china`；涉及 china, global
- `DOMAIN-SUFFIX,93692zubo66936.com` → 胜出 `reject`；涉及 china, reject
- `DOMAIN-SUFFIX,961.com` → 胜出 `reject`；涉及 china, reject
- `DOMAIN-SUFFIX,96382zubo66756.com` → 胜出 `reject`；涉及 china, reject
- `DOMAIN-SUFFIX,99thz.com` → 胜出 `china`；涉及 china, global
- `DOMAIN-SUFFIX,9cao9.com` → 胜出 `china`；涉及 china, global
- `DOMAIN-SUFFIX,9ht.com` → 胜出 `china`；涉及 china, global
- `DOMAIN-SUFFIX,a1.mzstatic.com` → 胜出 `china`；涉及 china, service
- `DOMAIN-SUFFIX,a2.mzstatic.com` → 胜出 `china`；涉及 china, service
- `DOMAIN-SUFFIX,a2z.com` → 胜出 `shopping`；涉及 global, shopping
- `DOMAIN-SUFFIX,a3.mzstatic.com` → 胜出 `china`；涉及 china, service
- `DOMAIN-SUFFIX,a4.mzstatic.com` → 胜出 `china`；涉及 china, service
- `DOMAIN-SUFFIX,a4xvv2g18l.com` → 胜出 `reject`；涉及 china, reject
- `DOMAIN-SUFFIX,a5.mzstatic.com` → 胜出 `china`；涉及 china, service
- `DOMAIN-SUFFIX,aa77kk.com` → 胜出 `china`；涉及 china, global
- `DOMAIN-SUFFIX,abbyychina.com` → 胜出 `reject`；涉及 china, reject
- `DOMAIN-SUFFIX,aboutamazon.co.uk` → 胜出 `shopping`；涉及 global, shopping
- `DOMAIN-SUFFIX,aboutamazon.com` → 胜出 `shopping`；涉及 global, shopping
- `DOMAIN-SUFFIX,aboutamazon.com.au` → 胜出 `shopping`；涉及 global, shopping
- `DOMAIN-SUFFIX,aboutamazon.de` → 胜出 `shopping`；涉及 global, shopping
- `DOMAIN-SUFFIX,aboutamazon.es` → 胜出 `shopping`；涉及 global, shopping
- `DOMAIN-SUFFIX,aboutamazon.eu` → 胜出 `shopping`；涉及 global, shopping
- `DOMAIN-SUFFIX,aboutamazon.fr` → 胜出 `shopping`；涉及 global, shopping
- `DOMAIN-SUFFIX,aboutamazon.in` → 胜出 `shopping`；涉及 global, shopping
- `DOMAIN-SUFFIX,aboutamazon.it` → 胜出 `shopping`；涉及 global, shopping
- `DOMAIN-SUFFIX,aboutamazon.jp` → 胜出 `shopping`；涉及 global, shopping
- `DOMAIN-SUFFIX,aboutamazon.pl` → 胜出 `shopping`；涉及 global, shopping
- `DOMAIN-SUFFIX,ac-pocketcamp.com` → 胜出 `gaming`；涉及 gaming, global
- `DOMAIN-SUFFIX,account-paypal.info` → 胜出 `shopping`；涉及 global, shopping
- `DOMAIN-SUFFIX,account-paypal.net` → 胜出 `shopping`；涉及 global, shopping
- `DOMAIN-SUFFIX,account-paypal.org` → 胜出 `shopping`；涉及 global, shopping
- `DOMAIN-SUFFIX,accountpaypal.com` → 胜出 `shopping`；涉及 global, shopping
- `DOMAIN-SUFFIX,accountpaypal.net` → 胜出 `shopping`；涉及 global, shopping
- `DOMAIN-SUFFIX,accountpaypal.org` → 胜出 `shopping`；涉及 global, shopping
- `DOMAIN-SUFFIX,acmvalidations.com` → 胜出 `shopping`；涉及 global, shopping
- `DOMAIN-SUFFIX,acmvalidationsaws.com` → 胜出 `shopping`；涉及 global, shopping
- `DOMAIN-SUFFIX,acobt.tech` → 胜出 `reject`；涉及 china, reject
- `DOMAIN-SUFFIX,acs.org` → 胜出 `china`；涉及 china, global
- `DOMAIN-SUFFIX,ad7.com` → 胜出 `reject`；涉及 china, reject
- `DOMAIN-SUFFIX,adcdownload.apple.com` → 胜出 `china`；涉及 china, service
- `DOMAIN-SUFFIX,adcdownload.apple.com.akadns.net` → 胜出 `china`；涉及 china, developer
- `DOMAIN-SUFFIX,adkwai.com` → 胜出 `reject`；涉及 china, reject
- `DOMAIN-SUFFIX,ads8.com` → 胜出 `reject`；涉及 china, reject
- `DOMAIN-SUFFIX,adsame.com` → 胜出 `reject`；涉及 china, reject
- `DOMAIN-SUFFIX,adsmogo.com` → 胜出 `reject`；涉及 china, reject
- `DOMAIN-SUFFIX,adsmogo.mobi` → 胜出 `reject`；涉及 china, reject
- `DOMAIN-SUFFIX,adsmogo.net` → 胜出 `reject`；涉及 china, reject
- `DOMAIN-SUFFIX,adukwai.com` → 胜出 `reject`；涉及 china, reject
- `DOMAIN-SUFFIX,adview.com` → 胜出 `reject`；涉及 china, reject
- `DOMAIN-SUFFIX,adwangmai.com` → 胜出 `reject`；涉及 china, reject
- `DOMAIN-SUFFIX,adxvip.com` → 胜出 `reject`；涉及 china, reject
- `DOMAIN-SUFFIX,aeqfuyc.com` → 胜出 `reject`；涉及 china, reject
- `DOMAIN-SUFFIX,aesworkshops.com` → 胜出 `shopping`；涉及 global, shopping
- `DOMAIN-SUFFIX,age.tv` → 胜出 `china`；涉及 china, global

## 编译输出校验

- 状态：**PASS**
- 问题数：`0`

## 中国直连安全过滤

- 原始中国规则：`120673`
- 发布中国域名规则：`111372`
- 移除非域名/关键词/IP规则：`8086`
- 移除非 CN TLD：`848`
- 移除显式海外回归域名：`2`
- 移除与海外高优先级分类重叠：`321`
