# liushu-plugin

流枢（Liushu）的官方插件仓库：项目编译完成后，通过安装/加载插件扩展能力，不需要重新编译主程序。

当前仓库只包含一个 **RSS 源目录插件（纯数据、不执行代码）**。后续会按 [插件类型规划](#插件类型规划) 增加声明式模板、沙箱 JS 插件等；第三方可执行插件放在各自作者的 GitHub 仓库，通过插件市场索引按链接加载。

## 当前插件

| 插件 | 类型 | 版本 | 内容 |
| --- | --- | --- | --- |
| [rss](plugins/rss/README.md) | `source.catalog.rss` | `1.0.0` | 718 个公开 RSS / Atom / JSON Feed 源，16 个 OPML 合集；只读数据，无代码执行 |

机器可读索引：[`registry.json`](registry.json)；插件清单规范：[`schema/plugin.schema.json`](schema/plugin.schema.json)。

## 仓库结构

```text
liushu-plugin/
├── registry.json              # 自动生成的插件索引（路径、版本、文件 SHA-256）
├── schema/                    # 插件清单与 RSS 目录 schema
├── plugins/
│   └── rss/
│       ├── plugin.json        # RSS 插件清单
│       ├── data/feeds.json    # 718 个源（唯一数据真源）
│       ├── opml/              # 由 feeds.json 生成的 16 个 OPML + SHA256SUMS
│       ├── sources/           # 来源归档（手动整理、大厂技术、微信）
│       └── reports/           # 自动生成的目录摘要
├── scripts/
│   ├── catalog.py             # 校验目录并生成 OPML / 摘要
│   ├── build_registry.py      # 校验插件清单并生成 registry.json
│   └── live_check.py          # 可选的线上源存活检查
├── tests/
└── .github/workflows/validate.yml
```

## 流枢如何加载 RSS 源目录插件

1. 用户在流枢中填写或选择本仓库地址，流枢拉取 `registry.json`。
2. 按插件条目读取 `plugins/rss/plugin.json`，核验 `files` 中的 SHA-256。
3. 展示插件提供的 16 个合集（如“精选 Top 200”“中文独立博客”）及 `data/feeds.json` 里的源。
4. 用户勾选合集或单个源后，流枢把对应 `feed_url` 添加为 RSS 订阅；可随时重新拉取更新列表。

RSS 直链本身不是插件；这个仓库提供的是“RSS 源目录插件（source catalog）”，负责把一批经过整理的订阅地址带给流枢。整个插件是纯数据，不需要授权、不执行任意代码。

## 插件类型规划（未排期）

- **声明式（declarative）**：RSS/OPML 源目录（本仓库）、HTTP API 源模板、定时任务/主题/通知模板、导入器。
- **沙箱 JS（sandboxed script）**：数据转换/过滤、视图渲染、自动化 hook；独立运行在受控环境。
- **外部进程（external process）**：MCP / Agent 工具、只读 CLI 来源；凭据认证型 CLI（auth CLI）必须展示风险提示。
- **供应商适配器（provider adapter）**：模型 / 检索 / Embedding 配置型接入。

## 本地校验

Python 3.10+，无第三方依赖：

```bash
python3 scripts/catalog.py generate
python3 scripts/catalog.py check
python3 scripts/build_registry.py
python3 scripts/build_registry.py --check
python3 -m unittest discover -s tests -v
```

修改 `plugins/rss/data/feeds.json` 后必须重新运行 `catalog.py generate` 和 `build_registry.py`；不要手改 `opml/`、`reports/catalog-summary.md` 或 `registry.json`。

## 许可与来源

本仓库采用 [MIT License](LICENSE)。RSS 目录数据与脚本改编自 `fuxiaoai/tidings-rss`（原 CC0-1.0），未复制 Tidings 产品截图与图标；详见 [NOTICE.md](NOTICE.md)。投稿与修订请先读 [CONTRIBUTING.md](CONTRIBUTING.md)。
