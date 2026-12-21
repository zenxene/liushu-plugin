# 贡献指南

欢迎提交 RSS 源建议或修订。改动应小、可复现，并尊重发布者与读者。

## 推荐一个源

请先搜索 [`plugins/rss/data/feeds.json`](plugins/rss/data/feeds.json) 确认没有重复，然后提交 Issue 或 Pull Request，包含：

- 公开可访问的 RSS、Atom 或 JSON Feed 地址；
- 发布者网站地址；
- 建议分类（category）与归属合集（packs）；
- 简短说明为什么值得订阅；
- 该地址当前能解析且至少含 1 条内容。

优先接受官方源、第一方研究/工程博客、持续更新的独立作者和有明确编辑标准的频道；不接受镜像抓取、需要凭据才能读的私有地址、垃圾源、SEO 农场或纯推广链接。

中文独立博客、社区、安全、科技媒体、技术周刊、微信公众号与大厂技术源按原有整理标准维护：近期有更新、内容可解析、去重后不与现有源重复。`top200` 必须覆盖全部分类且保持 200 个源。

## 修改数据与生成文件

Python 3.10+ 即可，无第三方依赖：

```bash
python3 scripts/catalog.py generate
python3 scripts/catalog.py check
python3 scripts/build_registry.py
python3 scripts/build_registry.py --check
python3 -m unittest discover -s tests -v
```

- 只手动编辑 `plugins/rss/data/feeds.json` 与 `plugins/rss/plugin.json`；
- 不要手改 `plugins/rss/opml/`、`plugins/rss/reports/catalog-summary.md`、`registry.json`，它们由脚本生成；
- 新增插件类型或插件目录时，保持 `plugin.json` 与 `schema/plugin.schema.json` 一致。

## 删除或修正源

当源永久不可用、被接管、返回空列表或不再代表原发布者时，欢迎移除或替换；请附上复核日期与证据，单纯的临时超时不足以删除。

## 权利与隐私

本仓库只记录公开订阅端点与说明，不转载文章正文。Feed 标题、商标与文章版权归各自权利人所有。提交贡献即表示同意按本仓库的 MIT 许可发布；历史来源说明见 [NOTICE.md](NOTICE.md)。
