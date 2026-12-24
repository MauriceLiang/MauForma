<div align="center">

# MauForma

**让设计有依据，让实现有品质。**

面向 Coding Agent 的知识驱动型设计工程 Skill。<br>
独特的视觉表达，连贯的交互体验，细腻的动效。

[English](README.md) · [简体中文](README.zh-CN.md)

[快速开始](#快速开始) · [核心能力](#核心能力) · [探索资源](#探索资源)

</div>

## 项目介绍

MauForma 将产品理解、设计决策、知识检索、前端实现与实际界面验收连接在同一个 Skill 中，帮助编码 Agent 从真实需求出发，形成具有产品辨识度的 Web 体验，而非套用预设风格。

让内容决定构图，让交互决定动效，让产品形成自己的视觉语言。以现有系统及用户方向为边界。

## 核心能力

| 能力 | 设计价值 |
| :--- | :--- |
| **产品体验** | 信息架构、用户路径、任务流程与交互方式。 |
| **视觉创作** | 内容驱动构图、艺术指导、排版、色彩、空间与材质。 |
| **设计系统** | 组件一致性、语义化设计变量、响应式布局与可访问性。 |
| **动效与连续性** | 共享元素、空间转场、状态反馈与创意动效编排。 |
| **前端工程** | 框架适配、组件选型、可复用实现与授权设计还原。 |
| **设计验收** | 真实页面审查、浏览器取证、交互回归与迭代精修。 |

适用于业务工作台、数据分析、阅读平台、品牌官网与沉浸式体验。支持 React、Vue、Svelte、Angular、Solid、Astro 与原生 Web 技术，以及 Electron、Tauri 中的 Web 界面；不直接生成原生系统 UI。

## 工作方式

![MauForma 系统架构](docs/assets/architecture.zh-CN.svg)

唯一的 [Agent 入口](SKILL.md) 识别任务与权限。双语、多意图章节检索将需求关联到知识和兼容资源；Focus 推荐最多三个指南，指出尚未覆盖的意图，并支持渐进式阅读。可选工作引擎负责组合步骤、保留决策与恢复交付进度。

例如“上传失败只重试失败项，翻页还要保留勾选”，Agent 可以用 `--need` [逐项目标对照原文](core/WORKFLOW.md#matching-user-outcomes)，再用 `--brief` 一次读取选中的章节。指南没有覆盖的细节，回到实际项目中核实。

| 路径 | 适用任务 |
| :--- | :--- |
| Direct | 从问题归属处修复局部缺陷。 |
| Focused | 解决单个组件或功能的专项决策。 |
| Design | 创建或大幅改造产品界面。 |
| Review | 审查并报告；修改需要授权。 |
| Research | 按明确要求独立进行对照研究。 |

简单任务无需规划文件，长任务可使用检查点与阅读预算。宿主 Agent 始终使用自身的模型、工具与工作空间。详见[系统架构](docs/ARCHITECTURE.md)与[知识体系](docs/KNOWLEDGE-SYSTEM.md)。

## 快速开始

将 MauForma 克隆或复制到当前 Coding Agent 配置的 Skill 根目录下，单独放入一个子目录。

```bash
git clone https://github.com/MauriceLiang/MauForma.git mauforma
```

通过宿主的 Skill 机制调用 `mauforma`。若宿主不能自动发现 Skill，提供 [SKILL.md](SKILL.md) 的实际路径即可。无需额外账户、API Key、模型、插件或 Agent 会话。Python 用于可选的本地 CLI，不具备该环境时仍可阅读指南执行。中文 README 用于项目介绍，不是另一份执行指令。

> 使用 mauforma 优化当前界面，在保留功能和视觉身份的基础上改善构图、交互和转场，并验证真实操作效果。

[安装与任务示例](docs/GETTING-STARTED.md) · [工作流规范](core/WORKFLOW.md)

## 探索资源

| 资源 | 探索方向 |
| :--- | :--- |
| [设计方法](knowledge/guides/design-craft-loop.md) · [Figma 还原](knowledge/guides/figma-fidelity-workflow.md) | 设计决策与授权实现 |
| [原创设计研究](laboratory/examples/design-studies/README.md) | 产品构图与完整交互 |
| [潮汐档案](laboratory/examples/tide/index.html) · [离线画面对照](laboratory/diagnostics/sightline.html) | 用同一组数据对照两种任务布局，在本地检查视觉层级 |
| [纸间版画研究](laboratory/examples/press/README.md) | 同一组作品如何决定展厅、套色台和印刷排程的构图与操作 |
| [空间连续性](laboratory/examples/design-studies/continuity/index.html) · [跨文档研究](laboratory/examples/design-studies/continuity/documents/index.html) | 共享身份与空间转场 |
| [创意场景](laboratory/examples/creative-scenes/README.md) | 滚动编排、媒体与渲染 |
| [Glisse 展示](laboratory/examples/glisse-showcase/README.md) · [动效实验室](laboratory/diagnostics/motion-continuity-lab.html) | 光学材质与动效诊断 |
| [组件系统](knowledge/guides/component-library-first-gate.md) · [高级设计创作](knowledge/guides/advanced-design-craft.md) | 组件选型与艺术指导 |
| [动效工艺](knowledge/guides/motion-craft-and-continuity.md) · [空间连续性指南](knowledge/guides/spatial-motion-continuity.md) · [动效词汇](knowledge/guides/expressive-motion-vocabulary.md) | 交互与转场编排 |
| [光学液态玻璃](knowledge/guides/liquid-glass-optics.md) · [动效逐帧检查](knowledge/guides/motion-rehearsal-and-evidence.md) | 可选光学效果与动效证据 |
| [参考索引](knowledge/guides/reference-routing.md) · [执行手册](knowledge/guides/execution-handbook.en.md) · [工具](knowledge/guides/skill-gap-workflows.md) | 专项指导与资源 |

[启动统一实验室](laboratory/README.md) · [完整能力说明](docs/CAPABILITIES.md) · [知识地图](maps/README.md)

## 质量保障

[仓库 CI](.github/workflows/skill-quality.yml) 检查知识归属、检索、工作流契约与可运行示例。[产品验收](core/REVIEW.md) 需要真实目标产品的证据。独立视觉评审与 Agent 对照实验不同于仓库测试，参见[评估协议](verification/evaluation/README.md)。[浏览器验收](knowledge/guides/browser-qa-protocol.md)支持基于证据的精修。不宣称未经测量的效果提升或 Token 节省。

## 文档导航

[系统架构](docs/ARCHITECTURE.md) · [使用指南](docs/GETTING-STARTED.md) · [知识体系](docs/KNOWLEDGE-SYSTEM.md) · [能力说明](docs/CAPABILITIES.md) · [贡献指南](docs/CONTRIBUTING.md)

[英文执行边界](knowledge/guides/semantic-boundaries.en.md) · [中文规范](knowledge/guides/semantic-boundaries.zh-CN.md) · [结构化契约](resources/data/semantic-boundary-contract.json)

## 开源参考与致谢

感谢 Stageshow、Scrolltide 及开放设计与 Web 技术社区带来的启发。完整[参考来源与许可声明](ACKNOWLEDGMENTS.md)。

[GitHub Releases](https://github.com/MauriceLiang/MauForma/releases)
