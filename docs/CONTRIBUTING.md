# Contributing / 贡献指南

Contributions should improve reusable design reasoning, actual implementation or reproducible verification. Keep project-specific details, private captures and temporary work records out of shared guidance.

## Choose the right location / 选择归属

| Change | Canonical home |
| --- | --- |
| Reusable knowledge and rule ownership | [knowledge](../knowledge/) |
| Retrieval terms and discovery facets | [core](../core/) and domain node metadata |
| Workflow steps and orchestration | [workflows](../workflows/), [engine](../engine/) |
| Typed implementation resource | [resources](../resources/) |
| Runnable study or diagnostic | [laboratory](../laboratory/) |
| Validators and evidence protocols | [verification](../verification/) |
| Human documentation | [docs](./), [English README](../README.md), [中文 README](../README.zh-CN.md) |

Inspect the existing owner before adding a rule. Prefer precise links over copied prose. Keep stable IDs and explicit compatibility and permission conditions. Preserve source attribution, licenses and pinned upstream provenance; see [credits](../ACKNOWLEDGMENTS.md).

For retrieval changes add regression coverage without embedding benchmark labels or complete test prompts in search metadata. For workflow changes exercise dependency, authorization, interruption and verification cases. For design resources preserve runnable examples, reduced-motion behavior and meaningful fallbacks.

## Check changes / 验证变更

From the checkout root:

```sh
python3 verification/tools/validate_skill_hygiene.py --tracked
python3 verification/tools/validate_web_skill.py
python3 engine/mauforma.py validate
python3 engine/mauforma.py audit-knowledge --require-full-review
python3 -m unittest discover -s tests -v
```

Follow [CI](../.github/workflows/skill-quality.yml) for the complete browser and regression suite. Follow the [evaluation protocol](../verification/evaluation/README.md) for actual product evidence and independent experiments. Report untested outcomes explicitly.

## Documentation / 文档治理

Keep both README languages aligned and within the existing homepage editorial budget. Keep [SKILL.md](../SKILL.md) as the single execution entrypoint. Human documentation should link to canonical rules rather than duplicate them. Do not turn the homepage into a changelog or advertise unmeasured design quality, performance or token savings. Use a focused pull request, explain the change and include relevant check results.
