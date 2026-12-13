<div align="center">

# MauForma

**让设计有依据，让实现有品质。**

面向 Coding Agent 的设计与前端工程 Skill。<br>
独特的视觉表达，连贯的交互体验，细腻的动效。

[English](README.md) · [简体中文](README.zh-CN.md)

[快速开始](#快速开始) · [核心能力](#核心能力) · [探索资源](#探索资源)

</div>

## 项目介绍

MauForma 将产品体验、视觉创作、前端实现与设计验收融入同一个 Skill，帮助 Agent 从真实的产品需求出发，构建具有完整设计意图的 Web 界面。

让内容决定构图，让交互决定动效，让产品形成自己的视觉语言。不预设固定风格，不依赖统一模板，也不强制绑定某套组件库或动画引擎。

## 核心能力

| 能力 | 设计价值 |
| :--- | :--- |
| **产品体验** | 信息架构、用户路径、任务流程与交互方式。 |
| **视觉创作** | 内容驱动构图、艺术指导、排版、色彩、空间与材质。 |
| **设计系统** | 组件一致性、语义化设计变量、响应式布局与可访问性。 |
| **动效与连续性** | 共享元素、空间转场、状态反馈与创意动效编排。 |
| **前端工程** | 框架适配、组件选型、可复用实现与授权设计还原。 |
| **设计验收** | 真实页面审查、浏览器取证、交互回归与迭代精修。 |

适用于业务工作台、数据分析、阅读与学习平台、品牌官网、产品展示及沉浸式体验。支持 React、Vue、Svelte、Angular、Solid、Astro 与原生 Web 技术，以及 Electron、Tauri 中的 Web 界面；不直接生成原生系统 UI。

## 快速开始

将 MauForma 克隆或复制到当前 Coding Agent 配置的 Skill 根目录下，单独放入一个子目录。

```bash
git clone https://github.com/MauriceLiang/MauForma.git mauforma
```

通过当前 Agent 的 Skill 机制调用 `mauforma`。如果宿主没有 Skill 发现功能，提供 [SKILL.md](SKILL.md) 的实际路径，让 Agent 读取入口和适用的引用文件。两种方式使用同一份入口，并沿用当前工作区和已授予的权限。MauForma 无需额外账户、API Key、模型、插件或 Agent 会话。当前 Agent 使用自身常规配置。

例如：

> 使用 mauforma 优化当前界面，在保留功能和视觉身份的基础上改善构图、交互和转场，并验证真实操作效果。

[SKILL.md](SKILL.md) 是唯一执行入口，按任务检索本地知识、案例与工具。中文 README 用于项目介绍，不是另一份执行指令。

## 工作方式

**根据任务选择工作深度**

局部修复从实际组件入手，单项功能按需查找章节。全新页面从[产品决策](core/DESIGN.md)出发，先完成一条用户能走通的真实路径，再根据[实际界面](core/REVIEW.md)精修。仅审查时保留原代码，批量对照研究单独进行。

长任务可使用[工作流命令](core/WORKFLOW.md)保存进度。`start` 打开或恢复任务，`progress` 记录未完成步骤的现场，`--checkpoint` 保存更新并返回下一步。

## 探索资源

| 资源 | |
| :--- | :--- |
| [设计方法](knowledge/guides/design-craft-loop.md) · [高级设计创作](knowledge/guides/advanced-design-craft.md) | 构图、艺术指导与视觉表达 |
| [组件系统](knowledge/guides/component-library-first-gate.md) · [Figma 还原](knowledge/guides/figma-fidelity-workflow.md) | 前端工程与设计实现 |
| [动效工艺](knowledge/guides/motion-craft-and-continuity.md) · [空间连续性](knowledge/guides/spatial-motion-continuity.md) · [动效词汇](knowledge/guides/expressive-motion-vocabulary.md) | 交互与转场编排 |
| [原创设计研究](laboratory/examples/design-studies/README.md) · [创意场景](laboratory/examples/creative-scenes/README.md) | 可运行参考作品 |
| [动效实验室](laboratory/diagnostics/motion-continuity-lab.html) · [液态玻璃](knowledge/guides/liquid-glass-optics.md) | 按需探索专项技术 |
| [知识地图](maps/README.md) · [工作流](core/WORKFLOW.md) · [统一实验室](laboratory/README.md) | 知识、任务规划及可运行实验 |
| [参考索引](knowledge/guides/reference-routing.md) · [执行手册](knowledge/guides/execution-handbook.en.md) · [工具](knowledge/guides/skill-gap-workflows.md) | 专项资料与工作流 |

## 质量保障

通过[浏览器验收](knowledge/guides/browser-qa-protocol.md)与[动效逐帧检查](knowledge/guides/motion-rehearsal-and-evidence.md)辅助设计精修。[仓库测试](.github/workflows/skill-quality.yml)验证 Skill 契约及示例行为，最终设计品质仍需在真实产品中验证。

[中文执行边界](knowledge/guides/semantic-boundaries.zh-CN.md) · [英文规范](knowledge/guides/semantic-boundaries.en.md) · [结构化契约](resources/data/semantic-boundary-contract.json)

## 开源参考与致谢

感谢 Stageshow、Scrolltide 及开放设计与 Web 技术社区带来的启发。完整[参考来源与许可声明](ACKNOWLEDGMENTS.md)。

[GitHub Releases](https://github.com/MauriceLiang/MauForma/releases)
