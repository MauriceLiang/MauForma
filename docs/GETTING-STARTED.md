# Getting started / 快速开始

## Install / 安装

Clone or copy the repository into a child directory of your coding agent's configured Skill root. Use the actual location supported by your host rather than assuming a universal installation path.

```sh
git clone https://github.com/MauriceLiang/MauForma.git mauforma
```

Invoke `mauforma` using the host's Skill mechanism. If the host cannot discover Skills, provide the absolute path to [SKILL.md](../SKILL.md) and ask it to read the applicable linked guidance. No additional agent session, API key or account is required. Python 3 is needed for the optional local CLI; browser and framework tools depend on the target project.

## Choose a task / 选择任务

| Task / 任务 | Example prompt / 示例 |
| --- | --- |
| Direct | Use MauForma to fix the clipped label without changing other components. |
| Focused | 使用 MauForma 优化设置页表单的错误恢复与键盘交互，保留已有行为。 |
| Design | Design a complete reporting workflow around real data, implement it and review the rendered result. |
| Review | 审查当前页面的信息层级与转场，先报告问题，不修改源码。 |
| Research | Explicitly compare the current design against a controlled alternative using matched conditions. |

## Inspect relevant guidance / 按需查找

From the Skill checkout, optionally run:

```sh
python3 engine/mauforma.py search-sections "Restore selection on browser back" --focus
python3 engine/mauforma.py map motion
```

For a compound request preserve the original wording and add one `--intent` for each independent outcome when necessary. Focus suggests at most three distinct compatible guides. Inspect uncovered clauses and follow the required chapters instead of treating a suggested match as acceptance.

For complex delivery, use the optional `start`, `progress` and `--checkpoint` commands documented in [core/WORKFLOW.md](../core/WORKFLOW.md). Store task state outside the Skill checkout in an authorized workspace. Simple fixes do not require planning files.

## Review and acceptance / 验收

Use the target project's real data, rendered states and authorized tools. Preserve existing functionality, accessibility and localization. Distinguish verified behavior from static checks, demos and untested outcomes. Consult the [review guide](../core/REVIEW.md) and [evaluation guide](../verification/evaluation/README.md).

Explore the [local laboratory](../laboratory/README.md) for runnable studies. For implementation details use the [knowledge maps](../maps/README.md). This document is for humans; the sole Agent entrypoint remains [SKILL.md](../SKILL.md).
