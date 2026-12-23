# PaperReading Assistant

[简体中文](README.md) · [Install](#install) · [Workflow](#workflow) · [Examples](#examples) · [Contribute](#contribute)

PaperReading Assistant is a skill for AI agents such as Codex. It helps you decide which papers to read, check claims against experiments, and write reading reports. If you prefer to read independently, you can ask the agent to quiz you one question at a time.

I built the skill around three questions I ask when reading a paper. **How much time should I spend on it? Which results support the authors’ claims? What experiment would I run next?** You can start with any of the three.

[What’s new in v1.1](CHANGELOG.md) · Reports use page limits, short reports adapt to eight paper types, and Zotero notes include the reading date and personal ratings.

## Install

### Ask Codex to install it

Paste this into a Codex session with internet access and permission to write local files. A user-level installation works across projects.

```text
Install the paper-reading skill from https://github.com/Nolearnnodo/PaperReading-Assistant.
Copy only the complete paper-reading directory into ~/.agents/skills/ for my user account.
If another copy exists, show me its location and the differences before overwriting anything.
Check for SKILL.md, references, scripts and agents, then tell me how to invoke the skill.
I only want to try chat for now. Skip PDF export dependencies.
```

### Try it on a paper

Start a new session and attach a PDF, for example [Attention Is All You Need](https://arxiv.org/pdf/1706.03762). The skill defaults to Chinese, so specify English if needed.

```text
$paper-reading Respond in English. I have 20 minutes. Assess this paper and explain which figure or table I should study first. Wait before writing a report.
```

Expect a one-sentence TL;DR after the paper details, a summary, a reading priority score out of five, and a choice of next steps. If Codex cannot find the skill, check for a duplicate nested `paper-reading` folder and restart the client.

<details>
<summary><strong>Install manually, use one project, or try without installing</strong></summary>

[Download the ZIP](https://github.com/Nolearnnodo/PaperReading-Assistant/archive/refs/heads/main.zip), extract it and copy the entire `paper-reading` folder to one location.

| Scope | Expected entry point |
| --- | --- |
| Windows user | `%USERPROFILE%\.agents\skills\paper-reading\SKILL.md` |
| macOS or Linux user | `~/.agents/skills/paper-reading/SKILL.md` |
| One project | `<project>/.agents/skills/paper-reading/SKILL.md` |

For a one-off trial, open the extracted repository in a local file-capable agent, attach a paper and ask it to follow `paper-reading/SKILL.md`. See the [client guide in Chinese](docs/INSTALL.md#平台入口) for ChatGPT, Google Antigravity and DeepSeek Harness.

</details>

<details>
<summary><strong>Set up PDF export and charts</strong></summary>

Chat requires no Python setup. For local reports, run these commands from the extracted repository root with Python 3.9 or later.

```sh
python -m pip install -r paper-reading/requirements.txt
python paper-reading/scripts/check_env.py --strict
```

The first command installs Pillow. The second checks fonts, Poppler and XeLaTeX. If tools are missing, ask for a Markdown draft. See the Chinese [setup](docs/INSTALL.md#本地报告环境) and [troubleshooting](docs/USAGE.md#故障排查) guides.

</details>

## Workflow

![Assess a new paper, request a report directly or resume a previous reading. Choose a chat overview, a short report, an in-depth report or independent reading. Discuss, pause or revise as needed. Confirm completion to record applicable ratings and get a Zotero note.](docs/images/workflow-en.svg)

When you send a new paper without further instructions, the agent assesses it and waits. Request a specific report in the first message to go straight to that format. For returning papers, the agent checks the version and available records first.

| Goal | Try saying | Result |
| --- | --- | --- |
| Understand the method | Walk me through one example in chat. | A conversational overview |
| Prepare for journal club | Write a short report comparing the baselines. | Markdown and PDF |
| Audit the claims | Write a detailed report checking each ablation. | Markdown, PDF and an offline HTML poster |
| Read independently | Only explain this symbol for now. | Answers as you go, with an optional report later |

The main text usually spans 4–6 pages for a short report (maximum 8) and 12–15 for an in-depth report (maximum 20). Paper details, discussion and references are counted separately. For a survey, the short report covers the literature, synthesizes findings and identifies evidence gaps.

Choose the conversational overview immediately after the initial assessment. During discussion, try “Grill me on the experimental design, one question at a time.” To resume later, ask to save open questions and research ideas, then provide the paper and the notes folder in your next session.

**Original files** · A written report may move a local PDF into its own archive folder. Use a copy for testing or explicitly ask for export only and leave the original in place.

## Examples

### 1. Does adding attention heads always improve translation?

Ask the agent to compare the base model and group (A) in [Table 3 of Attention Is All You Need](https://arxiv.org/html/1706.03762v7#S6.T3). Which other parameters change with the head count?

On the English–German development set newstest2013, both 8 and 16 heads scored 25.8 BLEU. At 32 heads the score fell to 25.4. The authors also adjusted the key and value dimensions per head to hold compute constant. The experiment gives a counterexample to “more is always better.”

![Chart of BLEU by number of heads. Scores for 1, 4, 8, 16 and 32 heads are 24.9, 25.5, 25.8, 25.8 and 25.4.](docs/images/attention-heads.png)

<details>
<summary>Reproduce the chart with the included script</summary>

The [input file](examples/attention-heads.json) uses values from Table 3. Run this from the repository root with an unused output filename.

```sh
python paper-reading/scripts/draw_figure.py examples/attention-heads.json heads.png
```

</details>

### 2. Is feedback worth paying for?

In this **fictional exercise**, two strategies get two attempts each. Independent retries solve four questions. Revising with feedback solves six. Give the agent the [sample report](examples/demo-report.md) and ask how to test whether paid feedback is worth the cost.

A useful answer identifies the missing cost data. Charge feedback against the same budget and let the retry strategy spend the equivalent amount on extra attempts. The screenshot below shows the [offline poster](examples/demo-poster.html) opened in a browser.

![Teaching poster comparing independent retries with feedback and proposing a cost-matched experiment.](docs/images/demo-poster.png)

## Contribute

[Open an issue](https://github.com/Nolearnnodo/PaperReading-Assistant/issues) to share a reading habit or report a problem. Include the client, a public paper link, your prompt, and expected and actual behavior. Remove personal details from screenshots.

The optional [reader profile](paper-reading/references/personalization.md) is off by default. To change the workflow itself, fork the project and start with the [scoring rubric](paper-reading/references/rubric.md), [discussion rules](paper-reading/references/discussion.md), [short report](paper-reading/references/quick-report.md), [deep report](paper-reading/references/deep-report.md) or [export scripts](paper-reading/scripts/).

[Pull requests](https://github.com/Nolearnnodo/PaperReading-Assistant/pulls) are welcome. Include a public example that demonstrates the change. Keep private profiles, unpublished papers and discussion notes out of your contribution.

[Apache License 2.0](LICENSE) · [Usage](docs/USAGE.md) · [Changelog](CHANGELOG.md)
