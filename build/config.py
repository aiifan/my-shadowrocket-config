# -*- coding: utf-8 -*-
"""全局配置 —— 分桶后这里只放全局参数。

规则桶在 build/buckets/ 目录，一桶一文件:
  direct.py / proxy.py / reject.py / ios.py
手工域名在 build/lists/ 目录，一桶一清单（桶文件 RULES_FILE 引用）:
  direct.list / proxy.list / reject.list
想加新策略桶（如 game.py）:
  1. 复制 direct.py 改名，改 POLICY/TITLE/UPSTREAMS/RULES_FILE
  2. 新建 build/lists/game.list
  3. build/templates/main.conf.template 注释里补一行 {{URL::game.module}}
     并在小火箭里手动添加该模块
桶文件字段说明见 direct.py 头部注释。
"""

# GitHub 路径 = 订阅 URL 的基础。仓库在 GitHub 上的实际 owner/repo 与默认分支
REPO = "aiifan/my-shadowrocket-config"  # TODO: 确认与你 GitHub 新建仓库一致，不一致改这里
BRANCH = "main"

# 订阅 URL 方案:
#   jsdelivr  国内可达（约 12h 缓存）  https://cdn.jsdelivr.net/gh/REPO@BRANCH/...
#   raw       GitHub 直链，更新即时但需代理可达
URL_SCHEME = "jsdelivr"
