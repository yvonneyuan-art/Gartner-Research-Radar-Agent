# Gartner Research Radar Agent

**一个 HTML，持续追加。** 首期回看近一个月，此后在同一个 `index.html` 的核心判断、主题进展和跨主题趋势模块内追加内容，从新到老排列。研究汇总按规范 URL 去重，每篇仅保留一份完整摘要及原文链接，按发布日期降序排列，未知日期按首次收录日期排列。飞书始终发送同一个页面链接，并带本期定位锚点。仅检索公开信息，不登录 Gartner。

## 当前范围

| 主题 | 重点关键词/产品关联 |
|---|---|
| Cloud / Private & Hybrid | Private Cloud、Hybrid Cloud、Distributed Hybrid Infrastructure、Sovereign Cloud、Cloud Repatriation；Cloud/ZCF |
| Virtualization | Server Virtualization、Hypervisor、VMware Alternative、VM Migration；ZSphere/ZVF |
| HCI | Hyperconverged Infrastructure、Full-stack Infrastructure、Integrated Systems；超融合 |
| Kubernetes | Container Management、Platform Engineering、KubeVirt、Internal Developer Platform；Zaku |
| Cloud Management & FinOps | CMP、Hybrid Cloud Operations、AIOps、FinOps、AI FinOps、Token Cost；多云运营与成本治理 |
| AI Infrastructure | Private AI、Enterprise AI Platform、Model Serving、Inference Platform、MLOps/LLMOps；AIOS |
| Agentic AI | Agent Runtime、Agent Orchestration、Multiagent、AI Agents for I&O；企业智能体运行与运维 |
| AI Security | AI TRiSM、AI Governance、AI Gateway、Model Gateway、Agent Identity、Runtime Controls；Zentrix |

按用户要求，不单独跟踪 GPU、存储、备份容灾、桌面云、边缘云、数据库等其他产品方向。它们作为相关平台研究中的附带内容可能出现，但不会据此新增专题。

产品线映射参考 [ZStack 官方产品矩阵](https://www.zstack.io/)，具体研究归纳是本工具的推断，非 Gartner 对产品的评价。详细配置见 [关键词说明](docs/topics.md)。

## 已交付的首期

[直接打开持续研究笔记](examples/index.html)：**2026-08-19—2026-09-18**，11 项 Gartner 官方公开研究/新闻稿，含日期、分析师、摘要、目录转述、原文与关注理由。这是真实公开资料整理，不是虚构排版样例；并不声称覆盖 Gartner 全库。首期结构化数据在 `bootstrap/2026-09-18.json`。

默认云端工作流首次发现空历史时导入这份基线，再补充运行日对应的新一期。后续继续沿用去重历史。没有基线的全新本地运行自动回看一个日历月；有历史时默认扫描近七天，漏跑时从上一期之后补齐日期。

## 页面行为

- 全站只有 `site/index.html`，不再生成每周一个 HTML；每期 JSON 是内部数据，不是阅读页面。
- 新内容按期号追加，重跑同一期不重复。历史期的 HTML 锚点包含期号，同一报告更新后也不会造成链接冲突。
- 本期主题进展只增加有确认新增/更新研究的主题内容；历史主题洞察继续保留并默认折叠，不创建无新增的本期空框。
- 期末一句话汇总无新增的主题；检索失败会注明，不能把失败说成“没有发布”。
- 研究汇总只保留一份完整摘要与来源。类型与核实状态保留在内部数据；本周首次入库标为“本周收录”。当周实质发布/更新进入“本周进展”，本周新发现的往期研究可择优进入“本期补读”。
- 网页每次从历史 JSON 重建，并以原子替换更新 `index.html`；已有旧格式数据会迁移，移除旧的日期 HTML。

## 本地使用

建议 Python 3.12：

```sh
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m unittest discover -s tests -v
# 先导入已经整理好的首期，不需要 API 密钥
python -m radar.runner import-report --input bootstrap/2026-09-18.json --data-dir data
python -m http.server 8000 --directory data/site
```

访问 `http://localhost:8000/`。导入只允许空历史，避免覆盖已有期号与发送状态。

后续自动研究需要 API 密钥：复制 `.env.example` 为 `.env`，自行填入并加载：

```sh
set -a
source .env
set +a
python -m radar.runner generate --data-dir data
```

同一天已有报告则复用；未来新日期才会继续研究。无 API 密钥时不会用样例冒充结果。离线测试模式仍可用 `generate --demo --as-of 2026-09-18 --data-dir data-demo`，但不能将 demo 推送为正式周报。

## 搜索与模型

Tavily 负责联网发现 Gartner 公开网页；DeepSeek 负责元数据提取与中文分析。两者凭据分别为 `TAVILY_API_KEY` 和 `DEEPSEEK_API_KEY`。模型请求直接发往 `https://api.deepseek.com/chat/completions`，默认 `deepseek-flash`（可用 `DEEPSEEK_MODEL` 覆盖），无需 OpenAI key。

## 云端与飞书

当前站点使用 **GitHub Actions → Cloudflare Pages → 飞书 webhook**，每周一北京时间 09:00 开始运行，无常驻服务器。公开入口：[Gartner 周报](https://enterprise-research-weekly.pages.dev/)。当前配置见 [Cloudflare 部署指南](docs/cloudflare.md)，原 GitHub Pages 配置见 [逐步配置指南](docs/deployment.md)。

| 配置位置 | 内容 |
|---|---|
| Actions Secrets | 检索、模型、飞书及 Cloudflare 发布密钥 |
| Actions Variables | 模型名、飞书模式、`HOSTING_PROVIDER`、`CLOUDFLARE_PROJECT_NAME` |
| `config.json` | 主题、同义词、时间窗口、处理上限 |
| `.github/workflows/weekly.yml` | 定时计划 |
| `radar-data` 分支 | 历史 JSON、去重记录、唯一 HTML |

发布后：

```sh
python -m radar.runner notify --data-dir data --as-of 2026-09-18 --base-url https://enterprise-research-weekly.pages.dev/
```

链接为 `/index.html#edition-2026-09-18`。可选应用模式上传的是同一个累计 HTML，使用 `notify --mode app`；配置 app_id/app_secret/chat_id 环境变量即可。文件能否在线预览由飞书客户端决定。

## 证据、成本和恢复

官方 document、newsroom 和 analyst blog 是研究来源；不把 Peer Insights 评论或用户先前生成的文本当作验证材料。分析师与日期进行短引文匹配，未知字段保留未知。公开摘要不代表全文免费；不抓取付费正文。模型输出仍需要必要的人工复核。

每主题两组同义词：初始月度扫描通常 16 次高级搜索；每周扫描和回溯共 32 次，漏跑补齐超过回溯窗口时只查补齐窗口。候选上限初始 100 项、每周 60 项，每项一次抽取，另一次趋势综合。重试可能增加调用；API 按各自账户额度计费。

文档 ID/规范 URL 用于跨主题、跨期去重。只有明确的新发布时间/更新时间才记为本期新增/更新；模型改写不算研究更新。公开索引可能漏检旧页面更新，不能保证穷尽。

全部检索或提取失败时不写新报告；部分失败会标记缺口。先保存报告，再发布网页，再发送飞书。失败发送不记为成功；Webhook 无幂等键，网络结果不明或发送后状态提交失败可能导致重跑重复，需先看群里是否收到。历史状态不用短期缓存，持久化到 `radar-data`。

## Skill 与文件

`skills/gartner-research-radar/SKILL.md` 可复用到支持 Skill 的 Agent，配合本项目 runner 使用。

```text
radar/research.py               发现、元数据证据、分类、趋势
radar/runner.py                 月度初始化、每周追加、状态、发送
radar/templates/notebook.html   单一累计 HTML 外壳
radar/delivery.py               飞书 webhook 与应用上传
bootstrap/2026-09-18.json        已核对的首期公开数据
examples/index.html             可直接阅读的首期
config.json                    非敏感配置
.env.example                   环境变量模板
.github/workflows/weekly.yml    生产定时流程
.github/workflows/test.yml      无密钥 CI 测试
```

来源与 API 文档见部署指南。此工具独立于 Gartner，不代表其官方意见。

### 仅更新排版

在 Actions 手动运行时勾选 `refresh_only`，使用已保存的研究重建并部署页面，不搜索、不调用模型、不重复推送。原始每期 JSON 保留用于追溯；页面按模块合并，不再逐期堆叠整篇周报。核心、主题与跨主题判断须有当期可确认的研究支撑。补读仅从近 30 个自然日（含期末当天）发布或有明确更新的往期研究中选取，最多 3 篇。每篇显示研究日期，并须有公开发现及具体产品启示；更早或日期未知的资料仅供在研究库中查阅。研究汇总先按技术方向归类，再依次分为 P1 优先阅读、P2 专题参考、P3 待核实线索、P4 低相关归档。打开方向即可阅读 P1 标题，各级内按日期从新到老。跨方向研究只在主方向计数，其他相关方向保留编号链接。可搜索方向、编号、优先级或关键词，引用会展开并高亮目标。

页面配色参考 ZStack 官网：品牌蓝 `#115391`、深蓝 `#0c3d6b`、白色卡片与浅灰底色；收录与进展使用浅蓝标签。

研究汇总、跨方向引用、逐篇盘点和周报邮件统一使用中文译名。可以用中文译名或原文标题检索文章，点击标题可打开 Gartner 原文。

文章编号按发布日期从老到新从 `001` 连续编排，未知日期按首次收录日期。同一文章跨期合并，所有模块引用统一使用 `[编号]` 并跳转到对应文章。页面仍按新到老展示。补录较早研究后会重新编排编号，页内引用同步更新，原有文章锚点保留。

核心判断按日期分块：本次新增判断用深蓝色卡片展开，历史判断用浅色折叠块默认收起，点击日期可查看。若本次没有新增判断，不显示深色卡片。

点击引用编号后，对应研究卡片会持续以浅蓝底、蓝色边框高亮，切换到另一条引用时高亮随之移动。正文会清理模型输出的内部文章 ID，保留统一的三位数引用。

桌面页面距离窗口左侧 16px 固定显示周报目录，正文相对整个窗口居中，提供模块跳转与返回顶部；窄屏使用顶部吸附的横向导航，打印时隐藏导航。

## Cloudflare Pages

支持将网页改为 Cloudflare Pages 免费网址，后台仍按原计划每周运行。迁移配置见 [Cloudflare 部署指南](docs/cloudflare.md)。设置 `HOSTING_PROVIDER=cloudflare` 才会切换；配置期间原发布流程继续有效。

## 核心判断与历史折叠

核心判断只写具体发现及产品/业务影响，区分 Gartner 观点与我们的产品启示。不以检索总结、资料数量、证据质量说明或空泛趋势凑数；每期可为 0–3 条。主题与跨主题趋势同样需要实质内容。

页首可选择研究方向。核心判断、主题进展、跨主题信号和研究汇总共用这个选择，每个方向的链接可直接分享给对应团队。跨主题判断可在涉及的各方向查阅。主题研究库按 P1 至 P4 列出主方向和相关方向的文章，支持在本主题内搜索。本周进展和本期补读默认展开，历史洞察在各自的主题下按日期倒序折叠。核心判断和跨主题趋势信号仍按日期展示。只有本周核心判断使用深蓝底。最新维护约定见 [研究 skill](skills/gartner-research-radar/SKILL.md)。定时任务直接执行 Python，调整生成标准需同步模型提示词，不能只修改 skill。

## 钉钉公司邮箱

已发送本人预览及市场邮件组测试。现已启用本机 Codex 定时检查：每周一北京时间 13:00 启动，等待当日新一期发布（每 30 分钟检查，17:00 最后检查并截止），发布后通过已登录的钉钉公司邮箱发送一次，成功后结束，直到下周一再启动。发布失败或等待超时会报错，不发送旧报告。完整周报链接放在正文第一行，正式主题和正文不含测试说明。发送记录在工作区 `work/mail-delivery/marketing.json`，已发送期号不重发。

此邮件任务依赖电脑、Codex 与钉钉登录可用；云端研究和网页发布继续独立运行。尚未配置 GitHub Actions 云端邮箱授权。页面刷新不触发重发。
