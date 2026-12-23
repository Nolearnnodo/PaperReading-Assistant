# 安装与验证

只想试读一篇论文，请先按 [README](../README.md) 操作。长期使用时只复制 `paper-reading` 目录，保留其全部子目录和 requirements.txt。

## Codex 安装位置

选择以下一处安装。已有同名版本时先备份，避免同一个项目加载两份。

| 使用范围 | 复制后应当存在的入口 |
| --- | --- |
| Windows 当前用户的所有项目 | `%USERPROFILE%\.agents\skills\paper-reading\SKILL.md` |
| macOS 或 Linux 当前用户的所有项目 | `~/.agents/skills/paper-reading/SKILL.md` |
| 仅当前项目 | `项目根目录/.agents/skills/paper-reading/SKILL.md` |

重新打开会话，输入 `$paper-reading`，确认能选中技能。若找不到，检查文件夹是否多套了一层，必要时重启客户端。

## 平台入口

| 客户端 | 安装与调用 | 检查方法 |
| --- | --- | --- |
| Codex | 将整个目录放在项目根下的 `.agents/skills/paper-reading/`，可用 `$paper-reading` 加阅读请求。 | 让客户端列出可用技能并核对来源，避免工作区同时存在两个同名版本。 |
| ChatGPT | 若账号显示 Skills 的 Add 和 Upload from your computer，可按客户端要求上传只含 paper-reading 的安装材料。只上传技能目录，不附带个人配置。 | 等待扫描，确认可用后附 PDF 试读。不假定其可访问本机路径或工具。缺少上传入口时可在 Codex 项目使用。 |
| Google Antigravity | 全局安装放在 `~/.gemini/config/skills/paper-reading/`，仅当前项目使用时放在 `.agents/skills/paper-reading/`。二选一。 | 确认项目技能已被发现，能按需打开 references 和 scripts。远程工作区需另核对文件可见性。 |
| DeepSeek Harness | 支持文件系统发现时，放入项目根下的 `.agents/skills/paper-reading/`。若使用 `.dsh/skills/paper-reading/`，不要同时安装两份。 | 从项目根启动，核对目录发现和工具加载能力，再请求阅读。若宿主没有相关能力，显式指向入口文件。 |

**通用方式**。能读本地文件的客户端也可直接打开解压目录，发送“请按 paper-reading/SKILL.md 阅读本次提供的论文”。文档核查不等于各客户端实机验收。不同客户端的联网、执行、读写和生图能力分别判断。

## 本地报告环境

在解压后含 README.md 的目录执行。建议先激活独立虚拟环境。以下以 python 代表同一套 Python 3.9 或以上的解释器。

```sh
python -m pip install -r paper-reading/requirements.txt
python paper-reading/scripts/check_env.py --strict
```

- Python 依赖为 Pillow。自绘图需要支持中英文的本地字体，可以通过 --font 指定。
- 安装 Poppler 命令行工具，确保 pdfinfo、pdftoppm 和 pdfimages 在 PATH 中。
- 安装有 XeLaTeX 的 TeX 发行版。需 ctexart、Fandol、geometry、amsmath、amssymb、graphicx、booktabs、longtable、array、needspace、fancyhdr、xcolor、hyperref 及相应依赖。
- 检测只读，既不自动安装也不联网。--strict 在找不到主要导出依赖时退出码为 1。中文字体可手动指定。包和字体是否可实际排版，最终以渲染验收为准。
- 个人配置可通过 reader_profile.py init 在指定的私有目录生成，另行启用。不要把 .local 目录复制到公共工作区或上传客户端。部署后显式告知助手个人配置位置。

## 官方资料

[OpenAI 本地技能目录](https://developers.openai.com/codex/skills/) · [ChatGPT 上传说明](https://help.openai.com/en/articles/20001066-skills-in-chatgpt) · [Antigravity 项目技能](https://antigravity.google/docs/skills/) · [DeepSeek Harness 目录发现](https://github.com/deepseek-ai/deepseek-harness/blob/master/docs/subsystems/skills.md)
