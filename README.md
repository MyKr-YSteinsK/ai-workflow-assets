# 我的 AI 工作流

**工程项目在 Codex 里从想法做到验收，长期学习留在 ChatGPT 网页版。** 这个仓库维护两边要用的源文件。第一次使用先更新本机或网页设置，以后直接在目标项目里说想做成什么。

## 从哪里开始

| 我现在要做什么 | 入口 |
| --- | --- |
| 新建工程、做实验、接手续做 | 在目标目录打开 Codex，描述目标。第一次可复制[工程启动语](项目孵化器/START_PROMPT.txt)，也可以看[四种用法](项目孵化器/01-INCUBATOR_INSTRUCTIONS.md)。 |
| 用网页版讨论、提问和写作 | 将[自定义指令](GPT自定义信息/GPT网页版-ChatGPT%20自定义指令.txt)与[关于你的更多信息](GPT自定义信息/GPT网页版-关于你的更多信息.txt)分别粘贴到个性化设置对应栏。 |
| 在网页版开一门长期课程 | 新对话上传[学习项目孵化器](学习项目孵化器/)内 01–04 四份文件，复制[学习启动语](学习项目孵化器/05-START_PROMPT.md)。先看预览，确认后按交付包的 00 建立或更新 Project。 |
| 查开发档位、选用理由与参考资料 | [唯一选档规则](skills/frugal-dev-runner/references/model-recommendation.md) · [设计依据与实测资料](docs/设计依据.md) |

学习项目的 Project Instructions 会覆盖全局自定义指令。生成的课程会带上关键教学偏好。已有课程要在原项目中更新项目指令，保留最新学习进度。见 [ChatGPT Projects 说明](https://help.openai.com/en/articles/10169521-projects-in-chatgpt)。

## 更新本机 Codex

仓库同步和本机生效分开。仓库根目录的 [AGENTS.md](AGENTS.md) 只负责维护本仓库。日常使用的是[沟通偏好](GPT自定义信息/GPT网页版-ChatGPT%20自定义指令.txt)和 [Codex 工作约定](Codex全局AGENTS/AGENTS.md)组合出的全局文件，以及 [skills](skills/) 下的技能。兴趣背景保留给网页版。

在仓库根目录用 Python 3.9 或更高版本运行[同步工具](tools/sync_codex.py)。第一条只预览。

```powershell
python -X utf8 tools/sync_codex.py
```

确认要安装且没有同名冲突时加 `--apply`。如果本机已有旧版，先核对有没有要保留的本机改动。确认可以整份覆盖后执行

```powershell
python -X utf8 tools/sync_codex.py --apply --replace
```

脚本写到 `$CODEX_HOME/AGENTS.md`（未设置时为 `~/.codex/AGENTS.md`）和 `~/.agents/skills/`。覆盖前备份到 Codex 主目录下的 `workflow-backups/时间戳/`。它按文件替换，不合并本机增补，也不删除未列出的旧文件。要恢复某份旧文件，可把对应备份复制回原位。全局覆盖文件 `AGENTS.override.md` 需要单独核对。

再运行预览，看到“所列源文件与本机一致”后开新会话，检查能否识别实际加载的全局指令和对应技能。手动安装也可按上面的组合与目录复制，带齐技能的 references 和 scripts。详见 [Codex 指令发现顺序](https://learn.chatgpt.com/docs/agent-configuration/agents-md)与[技能加载说明](https://learn.chatgpt.com/docs/build-skills)。

## 开发时会发生什么

给一个目标，Codex 自行判断问题、制定计划、执行、验证和收口。常规小改直接做。正式 Plan 在新项目中从 `docs/plans/001-主题.md` 起顺序留档，已有项目沿用原记录，也能用已授权的 Issue。每轮更新同一份记录。换对话时可直接说“读当前状态和未完 Plan，保留工作树，继续到验收”。

到阶段边界会[通查项目、整理文件和汇总](skills/frugal-dev-runner/references/stage-review.md)。回执先看成果、验证与缺口，再看下一轮最值得做的事和适用档位。旧工程需要迁移时，保留原约束、未完任务与冻结证据，先验证仓库能独立续做。更新本仓库不会改写其他项目。

## 八个技能按需使用

| 技能 | 负责的事 |
| --- | --- |
| [frugal-dev-runner](skills/frugal-dev-runner/SKILL.md) | 工程孵化、Plan、实现、验证、长实验恢复与阶段收口 |
| [research-evidence](skills/research-evidence/SKILL.md) | 从研究问题找关键对照，查文献、核对实验与论文主张 |
| [document-writing](skills/document-writing/SKILL.md) | 论文、技术说明、阶段报告的组织、改写和审稿 |
| [presentation-design](skills/presentation-design/SKILL.md) | PPT 文案、图表、排版、字体、可编辑性和[本地初筛](skills/presentation-design/references/pptx-delivery-checks.md) |
| [ui-real-device-qa](skills/ui-real-device-qa/SKILL.md) | 界面视觉与交互、响应式、浏览器和真机验证 |
| [pwa-release-readiness](skills/pwa-release-readiness/SKILL.md) | 离线缓存、旧客户端升级和数据保留 |
| [engineering-retrospective](skills/engineering-retrospective/SKILL.md) | 追查反复返工、评估流程成本和规则去留 |
| [study-review-notes](skills/study-review-notes/SKILL.md) | 在 Codex 整理已学笔记和参考答案，保留个人思考 |

[系统代理配置](系统代理配置.md)仅供本机环境排障时参考。个人样稿、运行缓存和备份不随仓库分发。
