# PaperReading Assistant

[中文](README.md) · [Sample report](examples/demo-report.md) · [Offline poster](examples/demo-poster.html)

Use this AI agent skill to decide which papers deserve a closer look, question experimental evidence, and turn a discussion into a reading report. The instructions and examples are in Chinese. Ask for English responses if needed.

## Try one paper

1. Select **Code → Download ZIP** on GitHub. Extract the archive and open the folder containing this README in an AI client that can read local files.
2. Attach a PDF you have permission to share. Chat-based reading requires no Python setup or reader profile.
3. Send this prompt.

> Follow paper-reading/SKILL.md and respond in English. I have 20 minutes. Do the experiments support the main claim? Assess the paper and wait for my choice. Do not create files.

Expect a summary, a score out of five and suggested next steps. Choose a conversational overview immediately after the assessment, read independently, or request a short or detailed report. You can also request a report in your first message.

## Reuse in Codex

Copy the entire `paper-reading` folder into `~/.agents/skills/` for all projects or `.agents/skills/` inside one project. Choose one location. In a new session, attach a paper and try `$paper-reading Which baseline should I check first?`

## Optional PDF export

From the extracted repository root, run these commands with Python 3.9 or later.

```sh
python -m pip install -r paper-reading/requirements.txt
python paper-reading/scripts/check_env.py --strict
```

Local PDF export also needs Poppler, XeLaTeX and Chinese fonts. Ask for a Markdown draft if tools are unavailable. See the Chinese [installation guide](docs/INSTALL.md) and [troubleshooting guide](docs/USAGE.md).

Keep papers, reports and reader profiles outside public repositories. Personalization is off by default. Verify claims against the original paper.

[Apache License 2.0](LICENSE)
