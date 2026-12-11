# Agent Skills

一组可直接复用的通用型与专项 Agent Skills，专注于解决大模型输出与研发测试中的五个高频痛点：**废话注水与幻觉（`output-director`）**、**提示词写不准（`prompt-architect`）**、**方案盲区没人挑刺（`socratic-inquisitor`）**、**踩过的反直觉大坑反复重演（`synthetic-scars`）**、**Salesforce 功能灰盒测试与多角色验收效率低（`salesforce-test-architect`）**。

遵循 `.agents/skills/` 规范，可直接接入 Antigravity 或其他支持 `SKILL.md` 规范的 Agent 工作区。

---

## 技能总览与适用场景

| Skill | 解决什么问题 | 什么时候调用 | 触发词 / 指令示例 |
| :--- | :--- | :--- | :--- |
| **[`output-director`](.agents/skills/output-director/SKILL.md)** | 消除客套废话、AI 腔和事实脑补 | 需要高密度技术分析、写 PRD/文档、或润色文章 | `/output-director`、“不要废话”、“直接给结论”、“去 AI 味”、“防脑补” |
| **[`prompt-architect`](.agents/skills/prompt-architect/SKILL.md)** | 把模糊需求变成可控、防注入的生产级 Prompt | 编写/优化日常 Prompt、设计 Agent System Prompt、从好回答中逆向提炼模板、构建裁判打分标准、多轮修改后全文审计 | `/prompt-architect`、“帮我写/优化一个 Prompt”、“提炼成模板” |
| **[`socratic-inquisitor`](.agents/skills/socratic-inquisitor/SKILL.md)** | 打破模型顺从迎合，逼出方案死穴 | 审查商业计划、PRD、技术架构、代码逻辑、合同或重大决策 | `/socratic-inquisitor`、“挑刺”、“魔鬼代言人”、“找盲区” |
| **[`synthetic-scars`](.agents/skills/synthetic-scars/SKILL.md)** | 沉淀反直觉踩坑教训，事前防呆避雷 | 刚排完雷/复盘需归档教训，或做核心实现、定方案、高风险决策前核对历史避雷记录 | `/synthetic-scars`、“记录踩坑”、“避雷归档”、“事前防呆” |
| **[`salesforce-test-architect`](.agents/skills/salesforce-test-architect/SKILL.md)** | 解决 Salesforce 黑盒盲测慢、多账号 MFA 难切 | 测试 Apex/Trigger/LWC/Flow/权限配置，拆解业务用例、临时 `@isTest` 验证或 API 造数 + `frontdoor.jsp` 验收 | `/salesforce-test-architect`、“测 Salesforce 功能”、“设计 SF 测试方案” |

---

## 每个 Skill 具体能做什么

### 1. `output-director`（高信噪比输出纪律与去 AI 味引擎）
- **砍掉前后废话**：去掉开场客套和结尾追问，每节第一句直接给结论。
- **防脑补护栏**：遇到输入中未提供的私有数据、指标、版本号或出处，禁止瞎编，统一标注 `[待现场确认]` 或 `[NOT SPECIFIED IN CONTEXT]`。
- **去机器人腔**：禁用空洞黑话（如“全面赋能、核心抓手、里程碑意义”）、机械过渡词与固定对比排比，保留正常的代码/日志引用原貌。
- **可跨技能叠加**：不绑定固定业务模板，可与 `prompt-architect` 或你的个人写作模板叠加使用。

### 2. `prompt-architect`（提示词工程与系统指令架构师）
- **按场景自适应设计**：区分“日常单次任务”、“文本管道（强制 `{INPUT}` / `<input>` 数据隔离防注入）”、“Agent 系统指令（边界 + 异常分支 + 工具规范）”，不死套同一种长模板。
- **模糊输入不硬中断**：自动补齐通用最佳实践，涉及未知业务参数时用 `{{变量名}}` 占位并提示填空。
- **范例逆向提炼**：给它一篇好文章或一次好对话，可剥离具体业务内容，提炼出可复用的结构骨架与风格指令。
- **按需裁判评估**：需要评估 Prompt 质量或生成 LLM-as-a-Judge 裁判提示词时，自动加载 [`references/rubric_eval.md`](.agents/skills/prompt-architect/references/rubric_eval.md) 进行量化打分。
- **迭代后全文审计**：Prompt 或 Skill 经历多轮修改需要封版时，通读全文及关联文件核对旧残留、跨处一致性、重复过度约束与逻辑冲突。

### 3. `socratic-inquisitor`（苏格拉底反事实质询引擎）
- **只提问，不代写**：质询阶段不给廉价赞美，也不直接替你改方案，先点破 1~3 条最脆弱的隐含前提。
- **带具体边界的反问**：不问“有没有性能问题”这种空话，而是给出具体恶劣条件与受损后果（例如：*“如果上游在 100ms 内重复推送 3 次相同请求，当前状态机没有幂等键，会在哪一步发生重复扣款？”*）。
- **可控退出**：当你回复并明确追问“怎么改 / 给方案”时，自动退出质询模式切回正常解答。

### 4. `synthetic-scars`（踩坑经验沉淀与事前防呆避雷引擎）
- **准入分界**：只收“按直觉做看似没问题、但在真实边界极易踩雷或返工”的反直觉陷阱，拒绝把伤疤库塞成普通百科。
- **精准脱敏与同题合并**：自动抹除个人隐私、密钥和内网信息，保留公开避雷对象；同主题坑位直接合并或以新替旧，防止碎片膨胀。
- **两步按需过滤与过时核验**：检索时先看标题摘要筛掉无关项，只加载与当前动作直接相关的伤疤；若旧记录 `context` 前提已过时，联动 `output-director` 标出 `[待现场确认]` 提醒核实。
- **跨环境存储**：优先使用已挂载的知识库工具（如 `basic-memory`），无 MCP 时自动回退到项目本地 `.agents/scars/` Markdown 文件。

### 5. `salesforce-test-architect`（Salesforce 灰盒测试顾问引擎）
- **灰盒分层路由**：按“静态元数据与权限 / 数据流转 / 跨角色隔离 / 前端交互 / 集成 Callout”5 个维度选最轻手段，能静态 SOQL/XML 核对就不开 UI，不扛 75% 覆盖率 KPI，临时 `@isTest` 测完即删。
- **按需组合工作流（A / B / C）**：支持独立或串联执行——读代码找分支但按 PRD 定预期（A）、匿名 Apex/临时测试类/LWC Jest 验证（B）、以及多角色 `Login as` 缓存或 JWT Token 切换 + REST API 造数 + `frontdoor.jsp` 直达闪电验收（C），完整配置模板见 [`references/auth_and_api_setup.md`](.agents/skills/salesforce-test-architect/references/auth_and_api_setup.md)。
- **防污染与可核验回执**：严格限制在 Sandbox / Scratch Org 执行，写前先查 `sobject describe`，测后清理临时数据与测试类，并交付带证据（`recordId`、状态码、截图或人工核对清单）的测试回执。

---

## 快速接入

### 方式一：拷贝到目标项目（推荐）
```bash
git clone https://github.com/ordinaryyjx/agent-skills.git
```
将克隆下来的 `.agents/skills/` 目录（或其中需要的单个技能文件夹）复制到你的项目根目录下：
```text
your-project/
└── .agents/
    └── skills/
        ├── output-director/
        ├── prompt-architect/
        ├── socratic-inquisitor/
        ├── synthetic-scars/
        └── salesforce-test-architect/
```

### 方式二：作为 Git Submodule 引入
```bash
git submodule add https://github.com/ordinaryyjx/agent-skills.git .agents/skills-upstream
```

---

## 仓库结构

```text
.agents/skills/
├── output-director/
│   ├── SKILL.md
│   └── tests/test_output_director.py
├── prompt-architect/
│   ├── SKILL.md
│   ├── references/rubric_eval.md
│   └── tests/test_prompt_architect.py
├── socratic-inquisitor/
│   ├── SKILL.md
│   └── tests/test_socratic_inquisitor.py
└── synthetic-scars/
    ├── SKILL.md
    └── tests/test_synthetic_scars.py
└── salesforce-test-architect/
    ├── SKILL.md
    └── references/auth_and_api_setup.md
```
