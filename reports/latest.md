# Group-Rule 审计报告

生成时间：`2026-12-21T04:11:19+00:00`
发布闸门：**PASS**

## 审计等级

- `BLOCK`：禁止本次生成结果进入 Git 提交。
- `ERROR`：严重运行异常。
- `WARNING`：记录并继续，异常原子规则使用 Last Known Good。
- `INFO`：信息类质量提示。

## 总体质量

- 精确重复出现次数：`1427`
- 同分类重复规则：`87`
- 跨分类重复规则：`1327`
- DOMAIN 语义冗余：`4607`
- CIDR 语义冗余：`429`
- 无效 DOMAIN：`0`
- 无效 CIDR：`0`
- 高风险 DOMAIN-KEYWORD：`4`
- reject 与代理域重叠已剔除：`167`
- 父子策略分裂（跨代理分类）：`0`
- 子域并入父分类：`393`

## 分类统计

- `ai`：86 条
- `streaming`：1791 条
- `social`：195 条
- `developer`：149 条
- `gaming`：596 条
- `shopping`：452 条
- `service`：189 条
- `global`：51704 条
- `china`：120602 条
- `reject`：2089 条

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

DOMAIN 父子覆盖：`4607`（排除裸 TLD）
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
- `DOMAIN,ad.51wnl.com` ← `DOMAIN-SUFFIX,51wnl.com`
- `DOMAIN,ad.api.3g.youku.com` ← `DOMAIN-SUFFIX,youku.com`
- `DOMAIN,ad.bn.netease.com` ← `DOMAIN-SUFFIX,netease.com`
- `DOMAIN,ad.bwton.com` ← `DOMAIN-SUFFIX,bwton.com`
- `DOMAIN,ad.cctv.com` ← `DOMAIN-SUFFIX,cctv.com`
- `DOMAIN,ad.duoduo.link` ← `DOMAIN-SUFFIX,duoduo.link`
- `DOMAIN,ad.gameley.com` ← `DOMAIN-SUFFIX,ad.gameley.com`
- `DOMAIN,ad.maoyan.com` ← `DOMAIN-SUFFIX,maoyan.com`
- `DOMAIN,ad.ozone.ru` ← `DOMAIN-SUFFIX,ozone.ru`
- `DOMAIN,ad.partner.gifshow.com` ← `DOMAIN-SUFFIX,gifshow.com`
- `DOMAIN,ad.player.baidu.com` ← `DOMAIN-SUFFIX,baidu.com`
- `DOMAIN,ad.qq.com` ← `DOMAIN-SUFFIX,qq.com`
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
- `DOMAIN,adash-emas.cn-hangzhou.aliyuncs.com` ← `DOMAIN-SUFFIX,aliyuncs.com`
- `DOMAIN,adashbc.ut.taobao.com` ← `DOMAIN-SUFFIX,taobao.com`
- `DOMAIN,adashx.m.taobao.com` ← `DOMAIN-SUFFIX,taobao.com`
- `DOMAIN,adashxgc.ut.taobao.com` ← `DOMAIN-SUFFIX,taobao.com`
- `DOMAIN,adblogger.vk.com` ← `DOMAIN-SUFFIX,vk.com`
- `DOMAIN,adblogger.vk.ru` ← `DOMAIN-SUFFIX,vk.ru`
- `DOMAIN,adbox.sina.com.cn` ← `DOMAIN-SUFFIX,sina.com.cn`
- `DOMAIN,adcdn.tencentmusic.com` ← `DOMAIN-SUFFIX,tencentmusic.com`
- `DOMAIN,adclick.tencentmusic.com` ← `DOMAIN-SUFFIX,tencentmusic.com`
- `DOMAIN,addata.jd.com` ← `DOMAIN-SUFFIX,jd.com`
- `DOMAIN,adeventtracker.spotify.com` ← `DOMAIN-SUFFIX,spotify.com`
- `DOMAIN,adexpo.tencentmusic.com` ← `DOMAIN-SUFFIX,tencentmusic.com`
- `DOMAIN,adfilter.imtt.qq.com` ← `DOMAIN-SUFFIX,qq.com`
- `DOMAIN,adfstat.yandex.ru` ← `DOMAIN-SUFFIX,yandex.ru`
- `DOMAIN,adimg.uve.weibo.com` ← `DOMAIN-SUFFIX,weibo.com`
- `DOMAIN,adjust.com` ← `DOMAIN-SUFFIX,adjust.com`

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

剔除条数：`167`（父域已在代理分类中的子域不再 REJECT）

- `DOMAIN,8rn1y79f02-1.algolianet.com` ← covered by `None`
- `DOMAIN,abtest-ch.snssdk.com` ← covered by `None`
- `DOMAIN,ad-cdn.qingting.fm` ← covered by `None`
- `DOMAIN,ad.doubleclick.net` ← covered by `None`
- `DOMAIN,ad.qingting.fm` ← covered by `None`
- `DOMAIN,adclick.g.doubleclick.net` ← covered by `None`
- `DOMAIN,adexp.liftoff.io` ← covered by `None`
- `DOMAIN,admarketing.yahoo.net` ← covered by `None`
- `DOMAIN,ads-api.tiktok.com` ← covered by `None`
- `DOMAIN,ads-api.twitter.com` ← covered by `None`
- `DOMAIN,ads-jp.tiktok.com` ← covered by `None`
- `DOMAIN,ads-sg.tiktok.com` ← covered by `None`
- `DOMAIN,ads.auctions.yahoo.com` ← covered by `None`
- `DOMAIN,ads.finance.yahoo.com` ← covered by `None`
- `DOMAIN,ads.google.cn` ← covered by `None`
- `DOMAIN,ads.linkedin.com` ← covered by `None`
- `DOMAIN,ads.pinterest.com` ← covered by `None`
- `DOMAIN,ads.pubmatic.com` ← covered by `None`
- `DOMAIN,ads.tiktok.com` ← covered by `None`
- `DOMAIN,ads.youtube.com` ← covered by `None`
- `DOMAIN,adsense.google.cn` ← covered by `None`
- `DOMAIN,adserver.unityads.unity3d.com` ← covered by `None`
- `DOMAIN,adservice.google.com` ← covered by `None`
- `DOMAIN,adspecs.yahoo.com` ← covered by `None`
- `DOMAIN,adstudio-assets.scdn.co` ← covered by `None`
- `DOMAIN,adstudio.spotify.com` ← covered by `None`
- `DOMAIN,adtago.s3.amazonaws.com` ← covered by `None`
- `DOMAIN,adtech.yahooinc.com` ← covered by `None`
- `DOMAIN,advertising-api-eu.amazon.com` ← covered by `None`
- `DOMAIN,advertising-api-fe.amazon.com` ← covered by `None`
- `DOMAIN,advertising-api.amazon.com` ← covered by `None`
- `DOMAIN,advertising.apple.com` ← covered by `None`
- `DOMAIN,advertising.yahoo.com` ← covered by `None`
- `DOMAIN,advertising.yandex.ru` ← covered by `None`
- `DOMAIN,advice-ads.s3.amazonaws.com` ← covered by `None`
- `DOMAIN,afs.googlesyndication.com` ← covered by `None`
- `DOMAIN,an.facebook.com` ← covered by `None`
- `DOMAIN,analytics.pinterest.com` ← covered by `None`
- `DOMAIN,analytics.pointdrive.linkedin.com` ← covered by `None`
- `DOMAIN,analytics.query.yahoo.com` ← covered by `None`
- `DOMAIN,analytics.s3.amazonaws.com` ← covered by `None`
- `DOMAIN,analytics.tiktok.com` ← covered by `None`
- `DOMAIN,analyticsengine.s3.amazonaws.com` ← covered by `None`
- `DOMAIN,api-adservices.apple.com` ← covered by `None`
- `DOMAIN,api.statsig.com` ← covered by `None`
- `DOMAIN,app-measurement.com` ← covered by `None`
- `DOMAIN,auction.unityads.unity3d.com` ← covered by `None`
- `DOMAIN,beacons.gvt2.com` ← covered by `None`
- `DOMAIN,bingads.microsoft.com` ← covered by `None`
- `DOMAIN,books-analytics-events.apple.com` ← covered by `None`

## 子域并入父分类

移动条数：`393`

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
- `DOMAIN-SUFFIX,100classicbooks.com` → 胜出 `gaming`；涉及 gaming, global
- `DOMAIN-SUFFIX,11222.com` → 胜出 `china`；涉及 china, global
- `DOMAIN-SUFFIX,17gouwuba.com` → 胜出 `reject`；涉及 china, reject
- `DOMAIN-SUFFIX,198game.com` → 胜出 `china`；涉及 china, global
- `DOMAIN-SUFFIX,1rtb.com` → 胜出 `reject`；涉及 china, reject
- `DOMAIN-SUFFIX,1sapp.com` → 胜出 `reject`；涉及 china, reject
- `DOMAIN-SUFFIX,2hua.com` → 胜出 `china`；涉及 china, global
- `DOMAIN-SUFFIX,360.com` → 胜出 `china`；涉及 china, global
- `DOMAIN-SUFFIX,3721zh.com` → 胜出 `reject`；涉及 china, reject
- `DOMAIN-SUFFIX,4009997658.com` → 胜出 `reject`；涉及 china, reject
- `DOMAIN-SUFFIX,5684t.net` → 胜出 `china`；涉及 china, global
- `DOMAIN-SUFFIX,58pic.com` → 胜出 `china`；涉及 china, global
- `DOMAIN-SUFFIX,61draw.com` → 胜出 `china`；涉及 china, global
- `DOMAIN-SUFFIX,6333.tv` → 胜出 `china`；涉及 china, global
- `DOMAIN-SUFFIX,6d63d3.com` → 胜出 `reject`；涉及 china, reject
- `DOMAIN-SUFFIX,72qq.com` → 胜出 `china`；涉及 china, global
- `DOMAIN-SUFFIX,880.net` → 胜出 `china`；涉及 china, global
- `DOMAIN-SUFFIX,91cy.app` → 胜出 `china`；涉及 china, global
- `DOMAIN-SUFFIX,91short.com` → 胜出 `china`；涉及 china, global
- `DOMAIN-SUFFIX,99thz.com` → 胜出 `china`；涉及 china, global
- `DOMAIN-SUFFIX,9cao9.com` → 胜出 `china`；涉及 china, global
- `DOMAIN-SUFFIX,9ht.com` → 胜出 `china`；涉及 china, global
- `DOMAIN-SUFFIX,a1.mzstatic.com` → 胜出 `china`；涉及 china, service
- `DOMAIN-SUFFIX,a2.mzstatic.com` → 胜出 `china`；涉及 china, service
- `DOMAIN-SUFFIX,a2z.com` → 胜出 `shopping`；涉及 global, shopping
- `DOMAIN-SUFFIX,a3.mzstatic.com` → 胜出 `china`；涉及 china, service
- `DOMAIN-SUFFIX,a4.mzstatic.com` → 胜出 `china`；涉及 china, service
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
- `DOMAIN-SUFFIX,acs.org` → 胜出 `china`；涉及 china, global
- `DOMAIN-SUFFIX,adcdownload.apple.com` → 胜出 `china`；涉及 china, service
- `DOMAIN-SUFFIX,adcdownload.apple.com.akadns.net` → 胜出 `china`；涉及 china, developer
- `DOMAIN-SUFFIX,adsame.com` → 胜出 `reject`；涉及 china, reject
- `DOMAIN-SUFFIX,adukwai.com` → 胜出 `reject`；涉及 china, reject
- `DOMAIN-SUFFIX,adwangmai.com` → 胜出 `reject`；涉及 china, reject
- `DOMAIN-SUFFIX,adxvip.com` → 胜出 `reject`；涉及 china, reject
- `DOMAIN-SUFFIX,aesworkshops.com` → 胜出 `shopping`；涉及 global, shopping
- `DOMAIN-SUFFIX,age.tv` → 胜出 `china`；涉及 china, global
- `DOMAIN-SUFFIX,agedm.app` → 胜出 `china`；涉及 china, global
- `DOMAIN-SUFFIX,agefans.com` → 胜出 `china`；涉及 china, global
- `DOMAIN-SUFFIX,agora.io` → 胜出 `china`；涉及 china, global
- `DOMAIN-SUFFIX,aiclk.com` → 胜出 `reject`；涉及 china, reject
- `DOMAIN-SUFFIX,aimoon.com` → 胜出 `china`；涉及 china, global
- `DOMAIN-SUFFIX,airasia.com` → 胜出 `china`；涉及 china, global
- `DOMAIN-SUFFIX,aiv-cdn.net` → 胜出 `shopping`；涉及 global, shopping
- `DOMAIN-SUFFIX,aiv-delivery.net` → 胜出 `shopping`；涉及 global, shopping
- `DOMAIN-SUFFIX,alexa.com` → 胜出 `shopping`；涉及 global, shopping
- `DOMAIN-SUFFIX,alibabacloud.com` → 胜出 `china`；涉及 china, global
- `DOMAIN-SUFFIX,alicloud.com` → 胜出 `china`；涉及 china, global
- `DOMAIN-SUFFIX,amaaozn.com` → 胜出 `shopping`；涉及 global, shopping
- `DOMAIN-SUFFIX,amazon` → 胜出 `shopping`；涉及 global, shopping
- `DOMAIN-SUFFIX,amazon-adsystem.com` → 胜出 `shopping`；涉及 global, shopping
- `DOMAIN-SUFFIX,amazon-fashions.com` → 胜出 `shopping`；涉及 global, shopping
- `DOMAIN-SUFFIX,amazon-jp-recruiting.com` → 胜出 `shopping`；涉及 global, shopping
- `DOMAIN-SUFFIX,amazon-lantern.com` → 胜出 `shopping`；涉及 global, shopping
- `DOMAIN-SUFFIX,amazon-launchpad.com` → 胜出 `shopping`；涉及 global, shopping
- `DOMAIN-SUFFIX,amazon.ae` → 胜出 `shopping`；涉及 global, shopping
- `DOMAIN-SUFFIX,amazon.ca` → 胜出 `shopping`；涉及 global, shopping
- `DOMAIN-SUFFIX,amazon.co.jp` → 胜出 `shopping`；涉及 global, shopping
- `DOMAIN-SUFFIX,amazon.co.uk` → 胜出 `shopping`；涉及 global, shopping
- `DOMAIN-SUFFIX,amazon.com` → 胜出 `shopping`；涉及 global, shopping
- `DOMAIN-SUFFIX,amazon.com.au` → 胜出 `shopping`；涉及 global, shopping
- `DOMAIN-SUFFIX,amazon.com.br` → 胜出 `shopping`；涉及 global, shopping
- `DOMAIN-SUFFIX,amazon.com.mx` → 胜出 `shopping`；涉及 global, shopping
- `DOMAIN-SUFFIX,amazon.com.tr` → 胜出 `shopping`；涉及 global, shopping
- `DOMAIN-SUFFIX,amazon.de` → 胜出 `shopping`；涉及 global, shopping
- `DOMAIN-SUFFIX,amazon.es` → 胜出 `shopping`；涉及 global, shopping
- `DOMAIN-SUFFIX,amazon.fr` → 胜出 `shopping`；涉及 global, shopping
- `DOMAIN-SUFFIX,amazon.in` → 胜出 `shopping`；涉及 global, shopping
- `DOMAIN-SUFFIX,amazon.it` → 胜出 `shopping`；涉及 global, shopping
- `DOMAIN-SUFFIX,amazon.jobs` → 胜出 `shopping`；涉及 global, shopping
- `DOMAIN-SUFFIX,amazon.jp` → 胜出 `shopping`；涉及 global, shopping
- `DOMAIN-SUFFIX,amazon.nl` → 胜出 `shopping`；涉及 global, shopping
- `DOMAIN-SUFFIX,amazon.red` → 胜出 `shopping`；涉及 global, shopping
- `DOMAIN-SUFFIX,amazon.sg` → 胜出 `shopping`；涉及 global, shopping
- `DOMAIN-SUFFIX,amazonalexavoxcon.com` → 胜出 `shopping`；涉及 global, shopping
- `DOMAIN-SUFFIX,amazonauthorinsights.com` → 胜出 `shopping`；涉及 global, shopping

## 编译输出校验

- 状态：**PASS**
- 问题数：`0`

## 中国直连安全过滤

- 原始中国规则：`120680`
- 发布中国域名规则：`111379`
- 移除非域名/关键词/IP规则：`8086`
- 移除非 CN TLD：`848`
- 移除显式海外回归域名：`2`
- 移除与海外高优先级分类重叠：`321`
