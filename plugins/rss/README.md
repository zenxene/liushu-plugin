# RSS 源目录插件（`rss`）

- 插件清单：[`plugin.json`](plugin.json)
- 类型：`source.catalog.rss`（声明式、纯数据插件）
- 认证：`auth: none`；风险提示：`risk_notice: null`（不读取凭据、不执行代码）
- 数据：718 个公开 RSS / Atom / JSON Feed 源，见 [`data/feeds.json`](data/feeds.json)
- 目录摘要（自动生成）：[`reports/catalog-summary.md`](reports/catalog-summary.md)

## OPML 合集

共 16 个合集，文件位于 [`opml/`](opml/)，校验和见 [`opml/SHA256SUMS.txt`](opml/SHA256SUMS.txt)：

| 合集 id | 说明 | 文件 |
| --- | --- | --- |
| `top200` | 精选 Top 200 | `liushu-rss-top200.opml` |
| `all` | 完整合集（718 个源） | `liushu-rss-all.opml` |
| `blogs` | 中文独立博客 | `liushu-rss-blogs.opml` |
| `communities` | 技术社区 | `liushu-rss-communities.opml` |
| `security` | 安全 | `liushu-rss-security.opml` |
| `tech-media` | 科技媒体 | `liushu-rss-tech-media.opml` |
| `weeklies` | 技术周刊 | `liushu-rss-weeklies.opml` |
| `ai` | 人工智能 | `liushu-rss-ai.opml` |
| `videos` | 视频频道 | `liushu-rss-videos.opml` |
| `podcasts` | 播客 | `liushu-rss-podcasts.opml` |
| `news` | 新鲜新闻 | `liushu-rss-news.opml` |
| `research` | 科研与科学 | `liushu-rss-research.opml` |
| `chinese` | 中文内容 | `liushu-rss-chinese.opml` |
| `engineering` | 工程与技术 | `liushu-rss-engineering.opml` |
| `company-tech` | 大厂技术 | `liushu-rss-company-tech.opml` |
| `wechat` | 微信公众号 | `liushu-rss-wechat.opml` |

## `feeds.json` 字段

每个源包含：`id`、`title`、`feed_url`、`site_url`、`description`、`category`、`kind`（`article`/`video`/`podcast`）、`language`（`en`/`zh`）、`packs`（所属合集）、`sources`、`validated_at`、`latest_item_at`（如有）。

## 更新方式

```bash
python3 scripts/catalog.py generate
python3 scripts/catalog.py check
python3 scripts/build_registry.py
python3 scripts/build_registry.py --check
```

源地址与 ID 保持不变可避免流枢重复订阅；合集命名、文件与摘要由 `scripts/catalog.py` 统一生成。
