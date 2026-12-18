# 功能、命令与故障排查

## 阅读请求

| 目标 | 可以直接这样说 |
| --- | --- |
| 选择论文 | 这篇论文对我的研究有帮助吗？我只有 20 分钟。 |
| 跳过选读菜单 | 给这篇论文生成精读报告，重点关注消融。 |
| 快读 | 生成快读报告。若仅想聊天，在评估后选择“对话式快读”。 |
| 自主思考 | 我先自己读，先别剧透作者的结论。 |
| 逐题质询 | 用 Grill Me 追问我这个假设。退出质询后回到正常讨论。 |
| 暂存与重读 | 保存这次的待解决问题和科研想法。下次可提供原文和草稿路径。 |
| 阅读结束 | 没有其他问题了，最终给 4 分，这篇结束。 |

## 命令索引

先进入 paper-reading 目录。下表中的命令行工具可追加 --help，子命令也可独立查看帮助。参数路径中的空格需加引号。修改、升级、保存与清理的授权仅来自当前用户，不能从档案中推断。

| 命令 | 用途 |
| --- | --- |
| `python scripts/check_env.py` | 检查导出依赖 |
| `python scripts/check_structure.py draft.md` | 检查对话式快读结构 |
| `python scripts/check_length.py skim draft.md` | 检查快读字数，短记改为 note |
| `python scripts/quick_report.py` | [快读](../paper-reading/references/quick-report.md)的 template、crop、check、build、update |
| `python scripts/deep_report.py` | [精读](../paper-reading/references/deep-report.md)的相同子命令和海报配置 |
| `python scripts/draw_figure.py` | [科研绘图](../paper-reading/references/visuals.md)，生成步骤图或条形图 |
| `python scripts/reading_state.py` | [记录](../paper-reading/references/lifecycle.md)的 save、inspect、ideas、score、clean |
| `python scripts/reading_history.py` | [续读核对](../paper-reading/references/collection.md)和统计，status、summary |
| `python scripts/reader_profile.py` | [个人偏好](../paper-reading/references/personalization.md)的 init、check、knowledge、priority |

## 故障排查

| 现象 | 处理 |
| --- | --- |
| 首轮明确要报告却仍要选读法 | 查看实际加载的版本，移除重复引用，检查旧项目说明中是否仍有强制暂停。已有文件需核对属于正常保护。 |
| 找不到 Pillow | 比较 python -m pip show Pillow 与运行脚本使用的解释器，重新用该解释器安装依赖。 |
| 图片中文缺字 | 使用 --font 指定中文字体，确认原图裁剪没有截断图例。 |
| 缺少 PDF 工具或 LaTeX 宏包 | 看检测结果和编译日志，补齐 PATH、ctex 和 Fandol。暂时交付草稿，保留原件。 |
| 目录冲突或文件正在使用 | 先核对版本、报告和临时文件，再退出占用该文件的预览程序。不要删除旧成果绕过检查。 |
| 只有网页附件 | 请在当前环境交付可下载文件，无法落盘时用聊天中的 Markdown。 |
| 不能联网、生成图片或读取 Zotero | 依照[受限环境说明](../paper-reading/references/fallback.md)处理，保留未核实标记。 |
