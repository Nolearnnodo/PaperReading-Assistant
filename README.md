# PaperReading Assistant

[English](README.en.md) · [快速安装](#快速安装) · [阅读流程](#阅读流程) · [测试案例](#测试案例) · [参与开发](#参与开发)

PaperReading Assistant 是一个给 Codex 等 AI 助手使用的论文阅读 Skill。它可以帮你筛选论文、核对实验结论、生成阅读报告，也可以在你自读时逐题追问，帮你检验自己对论文的理解。

我把读论文时经常要做的几个判断写进了这个项目。**这篇论文值得花多少时间？哪些结论有实验支持？如果要沿着它继续做研究，最值得补哪个实验？** 读者可以从其中任何一个问题开始。

[v1.1 更新日志](CHANGELOG.md) · 报告按正文页数控制，快读按论文类型组织证据，Zotero 短记加入阅读日期和个人评分。

## 快速安装

### 让 AI 帮你安装（推荐）

把下面这段话复制给能联网、能读写本地文件的 Codex。安装到当前用户的技能目录后，各个项目都可以调用。

```text
请帮我安装 https://github.com/Nolearnnodo/PaperReading-Assistant 中的 paper-reading Skill。
只把仓库里的 paper-reading 目录完整复制到当前用户的 ~/.agents/skills/ 下。
如果已经有同名技能，请先告诉我位置和差异，不要覆盖。
安装后检查 SKILL.md、references、scripts 和 agents 是否齐全，告诉我如何调用。
我先用对话模式，暂时不用安装 PDF 导出工具。
```

### 第一次试读

新开一个 Codex 会话，附上一篇论文 PDF，发送以下消息。想和下方案例对照，可以用 [Attention Is All You Need](https://arxiv.org/pdf/1706.03762)。

```text
$paper-reading 我有 20 分钟。请评估这篇论文，推荐最值得看的图表，并说明理由。先别生成报告。
```

如果助手在信息表后给出一句 TL;DR、论文梗概、五分制的阅读建议和可选读法，并停下来等你选择，就完成了第一次试读。若找不到技能，检查安装路径中是否多套了一层 `paper-reading`，再重启客户端。

<details>
<summary><strong>手动安装、只在一个项目里使用，或免安装试读</strong></summary>

点击 [下载源码 ZIP](https://github.com/Nolearnnodo/PaperReading-Assistant/archive/refs/heads/main.zip) 并解压。找到包含 `SKILL.md` 的 `paper-reading` 文件夹，完整复制到下表中的一处。

| 使用范围 | 复制后应能找到的文件 |
| --- | --- |
| Windows 当前用户 | `%USERPROFILE%\.agents\skills\paper-reading\SKILL.md` |
| macOS / Linux 当前用户 | `~/.agents/skills/paper-reading/SKILL.md` |
| 仅当前项目 | `项目根目录/.agents/skills/paper-reading/SKILL.md` |

只想体验一次，可以用能读取本地文件的助手打开解压后的仓库，附上 PDF，发送“请按 paper-reading/SKILL.md 评估这篇论文”。

ChatGPT、Google Antigravity 和 DeepSeek Harness 的安装方式见[其他客户端说明](docs/INSTALL.md#平台入口)。

</details>

<details>
<summary><strong>需要导出 PDF 或绘图时，如何配置环境？</strong></summary>

对话试读无需额外安装 Python。要使用本地报告工具，请在解压后的仓库根目录用 Python 3.9 或更高版本执行以下命令。

```sh
python -m pip install -r paper-reading/requirements.txt
python paper-reading/scripts/check_env.py --strict
```

第一条命令安装 Pillow。第二条检查本机字体、Poppler 和 XeLaTeX 等工具。缺少依赖时可先让助手给出 Markdown 草稿，详见[报告环境](docs/INSTALL.md#本地报告环境)和[故障排查](docs/USAGE.md#故障排查)。

</details>

## 阅读流程

![新论文先评估或直接指定报告，续读时核对已有记录。可选对话快读、快读报告、精读报告或先读原文，按需讨论、暂停续读或修订。确认读完后，按情况记录评分并给出 Zotero 短记。](docs/images/workflow.svg)

只发一篇新论文时，助手先评估，读法由你决定。已经想好要哪种报告，可以在第一条消息里直接说。再次打开同一篇论文时，助手会先核对能访问到的版本和阅读记录。

| 你想做什么 | 试试这样说 | 会得到什么 |
| --- | --- | --- |
| 快速弄懂方法 | 我选对话式快读，用一个例子解释方法。 | 在对话里讲解，可继续追问 |
| 为组会做准备 | 生成快读报告，重点比较实验基线。 | Markdown 和 PDF 报告 |
| 复核论文结论 | 生成精读报告，检查每项消融实验。 | Markdown、PDF 和离线 HTML 海报 |
| 先独立思考 | 我先自己读。请只解释公式里的这个符号。 | 按问题答疑，之后可把讨论整理进精读报告 |

快读报告的正文通常为 4–6 页，最多 8 页。精读报告的正文通常为 12–15 页，最多 20 页。档案、阅读讨论和参考资料单独计算。阅读综述时，快读报告会说明文献范围、综合发现和证据缺口。详见[报告验收与短记](docs/USAGE.md#v11-报告验收与短记)。

对话式快读在首次评估后选择。讨论中可以随时说“用 Grill Me 追问我，每次只问一个问题”。想下次接着读，可以说“保存未解决的问题和科研想法”，下次提供论文和记录所在目录。

**关于原件**　生成书面报告时，助手可能会将主题目录中的 PDF 归档到论文专属目录。首次测试建议使用副本，或明确要求“仅导出报告，保留原件位置”。

## 测试案例

### 1. 读表核查 · 注意力头越多，翻译效果越好吗？

读完 [Attention Is All You Need 的表 3](https://arxiv.org/html/1706.03762v7#S6.T3) 后，可以用这个问题测试助手能否找到反例。

> 请比较表 3 的 base 和 (A) 组。头数增加时，BLEU 一直上升吗？作者还调整了什么？

在英译德开发集 newstest2013 上，8 个头和 16 个头的 BLEU 都是 25.8，增加到 32 个头后降至 25.4。作者同时调整了每个头的键和值的维度，以保持计算量相当。这组结果无法支持“头越多越好”，也无法确定所有任务的最佳头数。

![项目脚本重绘的表 3 数据，1、4、8、16、32 个头分别得到 24.9、25.5、25.8、25.8、25.4 BLEU](docs/images/attention-heads.png)

<details>
<summary>用项目自带的绘图脚本复现这张图</summary>

[绘图数据](examples/attention-heads.json)来自原论文表 3。在仓库根目录运行下面的命令，输出文件名需尚未使用。

```sh
python paper-reading/scripts/draw_figure.py examples/attention-heads.json heads.png
```

</details>

### 2. 设计对照实验 · 多答对两道题就值得付费吗？

这是一个**虚构的教学案例**。两组模型都有两次作答机会。独立重试解出 4 道题，获得对错反馈再修订解出 6 道题。把[教学报告](examples/demo-report.md)交给助手，再问一句。

> 如果反馈来自收费模型，这组实验足以证明反馈更划算吗？请设计一个更公平的对照。

关键在于两组的总成本未知。可以把反馈费用也计入预算，让独立重试组用同样的费用多试几次，再比较解题数。下图截自[离线 HTML 海报](examples/demo-poster.html)，下载后可直接在浏览器中打开。

![教学海报截图，展示独立重试与反馈修订的流程、解题数和同预算对照实验](docs/images/demo-poster.png)

## 参与开发

欢迎在 [Issues](https://github.com/Nolearnnodo/PaperReading-Assistant/issues) 分享使用体验、报告问题或提出新的读法。反馈问题时，请附上客户端、可公开的论文链接、提问原文、预期与实际结果。截图请先隐去个人信息。

每个人读论文的习惯都不同。想调整讲解深度或研究方向，可以先用[个人配置](paper-reading/references/personalization.md)，默认关闭。想改变阅读流程，欢迎 Fork 后从以下文件改起。

| 想调整的内容 | 对应文件 |
| --- | --- |
| 论文筛选和五档评分 | [rubric.md](paper-reading/references/rubric.md) |
| 自读答疑和逐题质询 | [discussion.md](paper-reading/references/discussion.md) |
| 快读和精读报告结构 | [quick-report.md](paper-reading/references/quick-report.md) · [deep-report.md](paper-reading/references/deep-report.md) |
| 报告导出和绘图 | [scripts](paper-reading/scripts/) |

欢迎提交 [Pull Request](https://github.com/Nolearnnodo/PaperReading-Assistant/pulls)，带上一个能说明改动效果的公开案例。请将私人配置、未公开论文和讨论记录保留在本地。

[Apache License 2.0](LICENSE) · [更多用法](docs/USAGE.md) · [更新记录](CHANGELOG.md)
