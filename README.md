# shadowrocket 规则聚合

个人 Shadowrocket 分流规则：多上游自动聚合、GitHub Actions 每日构建、固定 URL 订阅。三桶模式（拦截 / 直连 / 代理）+ iOS 服务独立通道（APNs 推送 / iCloud）+ 手工域名清单（build/lists/），策略仅 DIRECT / PROXY / REJECT（PROXY = 首页当前选中节点，单节点友好）。


## 仓库结构

```
build/
├── build.py                  # 构建引擎（拉取→解析→合并→防线校验→产出）
├── config.py                 # 全局配置（REPO/URL_SCHEME）
├── buckets/                  # 规则桶，一桶一文件（加策略=复制一个文件）
│   ├── direct.py             #   国内直连桶 -> dist/direct.module
│   ├── proxy.py              #   代理桶     -> dist/proxy.module
│   ├── reject.py             #   拦截桶     -> dist/reject.module
│   └── ios.py                #   iOS 服务桶(APNs+iCloud) -> dist/ios.module（手写，无上游）
├── lists/                    # 手工域名清单，一桶一清单（桶文件 RULES_FILE 引用）
│   ├── direct.list           #   直连手工域名
│   ├── proxy.list            #   代理手工域名
│   └── reject.list           #   拦截手工域名
└── templates/                  # 主配置模板（多套并存，小火箭端二选一）
    ├── main.conf.template          #   默认: 模块未命中走代理
    └── main-whitelist.conf.template #   白名单: 模块未命中走直连
dist/                         # 构建产物（提交入库，供手机远程订阅）
.github/workflows/build.yml         # 每日构建 + 变更提交
```

## 数据来源

| 产物 | 上游 | 说明 |
|---|---|---|
| direct.module | [Loyalsoldier/v2ray-rules-dat](https://github.com/Loyalsoldier/v2ray-rules-dat) `direct-list.txt`（geosite:cn） | 每日构建，源自 [v2fly/domain-list-community](https://github.com/v2fly/domain-list-community) 与 dnsmasq-china-list |
| direct.module | [Loyalsoldier/v2ray-rules-dat](https://github.com/Loyalsoldier/v2ray-rules-dat) `apple-cn.txt` | 苹果国内业务域名 |
| direct.module | [blackmatrix7/ios_rule_script](https://github.com/blackmatrix7/ios_rule_script) WeChat（上游 ACL4SSR） | 微信域名 + USER-AGENT catch-all |
| proxy.module | [Loyalsoldier/v2ray-rules-dat](https://github.com/Loyalsoldier/v2ray-rules-dat) `proxy-list.txt`（geolocation-!cn） | 已知国外域名 |
| proxy.module | [blackmatrix7/ios_rule_script](https://github.com/blackmatrix7/ios_rule_script) OpenAI / Anthropic / Netflix / YouTube / Disney / Telegram / Apple_Domain | 分领域补充（Telegram 含官方 IP 段） |
| reject.module | [AdGuard DNS filter](https://github.com/AdguardTeam/FiltersRegistry)（filter_15） | DNS 层广告/隐私拦截 |
| reject.module | [pgl.yoyo.org](https://pgl.yoyo.org/adservers/) 广告域名表 | 可选补充 |
| ios.module | Apple 官方文档（APNs 章节，手写） | 推送域名（push.apple.com 等）+ 5223 端口 + iCloud 同步主域（美区账号显式走代理） |

各上游的具体快照（sha1、条数、跳过数）见构建产物 `dist/report.txt`。

## 使用方法（小火箭端）

1. **首页** → 添加节点订阅并选中节点（PROXY 即指向它）
2. **配置** → 右上角 + → 添加主配置（两套方案二选一，每套各有 jsdelivr / raw 两个链接）：<br>
   • `main.conf` 默认模式：模块未命中的域名走代理（外网站全通，未收录国内站会误走代理）<br>
   • `main-whitelist.conf` 白名单模式：模块未命中的域名走直连（国内站全通，未收录外网站打不开时补 proxy.list）；**需把代理模块拖到直连模块上面**：

   - jsdelivr：`https://cdn.jsdelivr.net/gh/aiifan/my-shadowrocket-config@main/dist/main.conf`
   - raw 直链：`https://raw.githubusercontent.com/aiifan/my-shadowrocket-config/main/dist/main.conf`
   - jsdelivr（白名单）：`https://cdn.jsdelivr.net/gh/aiifan/my-shadowrocket-config@main/dist/main-whitelist.conf`
   - raw 直链（白名单）：`https://raw.githubusercontent.com/aiifan/my-shadowrocket-config/main/dist/main-whitelist.conf`

   > **模块精简规则**：兜底策略已含某桶的策略时，该模块可省——<br>
   > 白名单配置（FINAL 直连）→ 直连模块可省，只留 拦截 / iOS / 代理 三件，省 10.8 万条规则匹配；<br>
   > 默认配置（FINAL 代理）→ 代理模块可省，但去掉后已收录外站会先本地解析走 GEOIP 判定，建议保留。

3. **配置 → 模块** → 右上角 +，依次添加并启用，**顺序必须从上到下如下**（上 = 优先级高）：

   - 拦截模块
      - `https://cdn.jsdelivr.net/gh/aiifan/my-shadowrocket-config@main/dist/reject.module`
      - `https://raw.githubusercontent.com/aiifan/my-shadowrocket-config/main/dist/reject.module`
   - ios服务模块（可选）
      - `https://cdn.jsdelivr.net/gh/aiifan/my-shadowrocket-config@main/dist/ios.module`
      - `https://raw.githubusercontent.com/aiifan/my-shadowrocket-config/main/dist/ios.module`
   - 直连模块
      - `https://cdn.jsdelivr.net/gh/aiifan/my-shadowrocket-config@main/dist/direct.module`
      - `https://raw.githubusercontent.com/aiifan/my-shadowrocket-config/main/dist/direct.module`
   - 代理模块
      - `https://cdn.jsdelivr.net/gh/aiifan/my-shadowrocket-config@main/dist/proxy.module`
      - `https://raw.githubusercontent.com/aiifan/my-shadowrocket-config/main/dist/proxy.module`

   > ios服务模块为可选项，如果 ios id 不是国区的，将 ios模块放在直连模块前让 ios服务走代理

   > main.conf 头部注释里嵌的是 jsdelivr 链接；想让生成产物改嵌 raw，
   > 把 build/config.py 的 URL_SCHEME 改为 "raw" 重跑构建即可。

4. 分流逻辑（main.conf）：拦截 > iOS服务(推送+iCloud) > 直连 > 代理 > CN 的 IP 直连(GEOIP) > 其余走代理(FINAL)<br>
   分流逻辑（main-whitelist.conf）：拦截 > iOS服务 > **代理** > 直连 > **其余走直连(FINAL)**（代理模块必须排在直连上面）
   想临时全代理 / 全直连，直接关闭对应模块即可。两套配置可共用同一模块顺序（代理在上），差异仅 ~2% 灰色双收录域名。

## 构建与维护

```bash
python build/build.py             # 拉上游 -> 解析 -> 合并 -> 校验 -> 产出 dist/
python build/build.py --offline   # 断网，仅用 .cache/ 本地缓存
python build/build.py --selftest  # 仅跑内置解析器自测
```

- **改手工域名**：`build/lists/` 对应清单（每行一个域名，后缀语义；也可写 `类型,值` 带类型规则，策略自动=桶策略）
- **改某桶上游/手工补充**：`build/buckets/` 对应文件（`UPSTREAMS` / `RULES_FILE`，桶内策略自动统一）
- **改 General/DNS/兜底**：`build/templates/` 对应主配置模板（main.conf.template / main-whitelist.conf.template）
- **加新策略桶**：复制 `buckets/direct.py` 改名并新建 `build/lists/<桶名>.list`（把 RULES_FILE 指向它）→ 模板头部【导入步骤】补一行同款引用 → 小火箭手动添加模块。构建会自动发现新桶，模板漏引用会有告警
- 防线机制：每桶有 [下限,上限] 条数区间，上游改版导致桶空/残缺时构建失败而非发出坏模块；产物 LF / 无 BOM 字节校验；自动源 DOMAIN-KEYWORD 一律丢弃（关键词规则只能手写进 build/lists/ 清单，防误杀）

## CI（GitHub Actions）

- `build`：每日北京时间 10:30 自动构建（cron `30 2 * * *`），产物有变化才提交，无空提交；push 到 main（改动 `build/**`）也会触发；手动触发：Actions → build → Run workflow

## 仓库初始化 / 同步

首次（本机已有内容推到远端空仓库）：

```bash
git init -b main
git remote add origin git@github.com:aiifan/my-shadowrocket-config.git
git add -A
git commit -m "init: shadowrocket 规则聚合流水线"
git push -u origin main
```

日常：改完桶/模板后本地跑 `python build/build.py` 核对产物，再 push；或直接 push 让 CI 构建（定时任务每天兜底重跑）。

> 注意：`dist/` 是构建产物但**需要提交入库**（手机订阅靠它）；`.cache/` 为上游缓存，不入库。
> 仓库需保持 **public**：jsdelivr / raw.githubusercontent 只服务公开仓库，改私有后手机订阅会 404（私有仓库 Actions 仍可用，Free 账户每月 2000 分钟，但需另行设计配送，如另建公开配送仓库）。
