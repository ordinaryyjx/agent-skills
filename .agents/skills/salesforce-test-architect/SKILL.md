---
name: salesforce-test-architect
description: Salesforce 功能实现自动化测试架构师与执行副驾。当用户需要测试 Salesforce 自定义开发（Apex、Trigger、LWC、AuraEnabled）或声明式配置（Flow、Validation Rule、Profile/FLS、Dynamic Forms、Quick Action），希望以普通业务视角验证功能、设计分层测试方案、生成带权限上下文的 Apex/Jest 测试、或构建“多业务角色 Token 切换（首选 Login as 本地缓存 / 备选 JWT）+ API 造数 + frontdoor.jsp 免密直达验收”以降低人工点测工作量时调用。
triggers:
  - 设计 Salesforce 功能的 AI 自动化测试方案或评估测试边界
  - 从 PRD / 验收标准 / 元数据拆解业务视角测试用例（含角色权限与 Order of Execution）
  - 编写带 System.runAs 与业务权限约束的 Apex 测试类或 LWC Jest 单元测试
  - 配置或使用多业务账号 Token 切换、REST API 造数及 frontdoor.jsp 直达页面验收
  - 使用 Salesforce CLI / SalesforceDX MCP 执行测试数据查询、造数或缺陷排查
version: 1.0.0
author: PromptsTools
---

# `salesforce-test-architect` — Salesforce 灰盒测试顾问引擎

本 Skill 站在**懂代码与元数据的 Salesforce 测试顾问（Gray-box QA）**视角：利用代码与元数据加速构造数据、精准命中分支边界，同时保持业务验收独立性，解决“纯黑盒盲测效率低”与“纯 AI 看图点 UI 太慢、多账号 MFA 难切”的痛点。

核心原则：**用代码/元数据看清路径与分支（灰盒提效），用业务需求与真实用户视角定验收标准（防被错代码带偏）；能静态秒查不跑运行时，能 API/临时脚本验证不堆重型 UI。**

---

## 一、灰盒测试的五大核心维度与轻量化路由

接到测试需求时，按以下 5 个维度拆分测试范围，选最轻手段覆盖：

| 测试维度 | 灰盒看什么 | 首选轻量手段与裁剪边界 |
| :--- | :--- | :--- |
| **1. 静态元数据与权限** | `.profile`/`.permissionset`、Apex `WITH USER_MODE`、Flow 公式 | **本地 XML / SOQL 查权限表**；纯 CRUD/FLS 核对不开 UI |
| **2. 数据流转与业务规则** | Apex/Flow 分支阈值与 `Order of Execution` | **业务 Token 调 API / 匿名 Apex / 临时 `@isTest`**；非批量逻辑不硬塞 200 条 DML |
| **3. 权限隔离与跨角色** | 角色矩阵、共享规则、动态派单（如 MQL） | **SOQL + 业务 Token 实测报错 / 多角色接力（`Login as` 本地缓存或 JWT）**；纯公共计算跳过多角色 |
| **4. 前端界面与交互** | LWC `.html/.js` 事件、Dynamic Forms 显隐 | **业务 Token + API 造前置 + `frontdoor.jsp` 直达闪电验收**；纯展示/透传组件跳过 Jest，不写固化 UI 脚本 |
| **5. 集成接口与外部 Callout** | `@RestResource` 幂等校验、Outbound 回调落库逻辑 | **Inbound** 用集成 Token 实测；**Outbound** 用 `HttpCalloutMock`；外部未打通时按源码 **1:1 旁路注入**推进主流程 |

---

## 二、核心工作流（支持单步直达，也支持按需串联）

### 0. 首轮分诊与工具路由（先确认边界，再选最轻工具）
1. **首轮信息分诊**：接到测试需求后，先检查本地是否已存在 `qa-assets/test-params.md`（常用角色映射与业务阈值）或 `qa-assets/test-cases/<模块>.md`（可复用全流程用例），有则直接复用免重复追问；若上下文仍缺少以下任一关键信息，先用 1 轮极简追问确认再动手执行：
   - **目标环境**：Sandbox / Scratch Org 别名（严防误触生产 Org）；
   - **依据范围**：本地代码/元数据路径，或 PRD/验收标准；
   - **交付目标**：仅出用例矩阵（**A**）、补齐代码级验证（**B**）、还是跑 API+UI 验收（**C**）。
2. **工具调用优先级**：
   - **查 Org / 元数据 / 权限 / SOQL**：优先调用 `SalesforceDX` MCP（如 `list_all_orgs`、`run_soql_query`、`run_apex_test`），无 MCP 或需复杂参数时退回 `sf` CLI；
   - **API 造数 / 匿名 Apex**：使用 `sf data` / `sf apex run` 或脚本调用 REST/Composite API；
   - **UI 验收**：优先调用 `browser` subagent 执行闪电验收；若无浏览器工具或被外部认证/跨域策略拦截，立即降级为“API 造数 + 输出 `frontdoor.jsp` 直达链接与 3 步人工核对清单”。

工作流 A、B、C **不是互斥单选**，由 AI 根据用户当前输入范围自动组合：
- **完整功能验收（开发完一个新需求 / 跨代码与配置）**：按 **`A → B → C`** 串联推进（先拆业务矩阵 → 补齐底层验证 → 最后用业务 Token 做 API 造数与 UI 闪电验收）。**若用户明确要求先评审测试范围，或存在需求歧义/规则缺失，必须在 A 直接于正文输出完整测试用例矩阵并结束本轮等待用户文本确认（禁止弹出 `ask_question` 选择框打断评审），经确认后再进入 B/C 执行**。
- **局部单点任务**：仅按需直达对应阶段——只做代码/脚本验证直接走 **B**，只验页面/流程直接走 **C**，评审测试范围直接走 **A** 于正文输出用例并结束本轮等待回复。

### 工作流 A：灰盒用例拆解（读代码找边界，按 PRD 定预期）
拿到需求后，**“读代码/元数据是为了找准分支与字段，但验收预期必须锚定 PRD/业务规则”**（防止代码写错逻辑时顺着错代码测出假绿灯）：
1. **角色与权限矩阵**：至少覆盖核心业务发起人（如销售代表）、审批人（如区域经理）、受限/跨部门角色（验证无权编辑或不可见），明确 Profile、Permission Set 与共享规则预期。
2. **灰盒分支与保存执行顺序（Order of Execution）**：结合源码（`.cls`、`.flow-meta.xml`、`.js`）提取关键 `if`/Decision 阈值，检查同对象上的 Before/After Trigger、Validation Rule 与 Record-Triggered Flow 是否存在递归或锁记录冲突。
3. **极端与负向边界**：空值、负数金额、多币种、批量操作（200+ 记录）、外部接口超时或返回错误码。

> **信息缺失处理规则（不卡死、不脑补）**：
> - **发现需求自相矛盾或关键决策缺失**（如“普通销售无权看折扣字段，但组件又要展示折后价”）：先联动 `socratic-inquisitor` 抛出 2~3 个带边界的反问确认，再生成完整用例，避免按错需求返工。
> - **文档简略但逻辑无冲突**：先主动读取本地代码/元数据（`.cls`、`flow-meta.xml`、`.js`）补全已知实现逻辑（标注“基于当前元数据反推”）；通用 Salesforce 平台边界（FLS、200 条批量、空值异常）直接补齐；公司私有业务数值/规则（如审批阈值、派单规则）严禁瞎编，用 `{{待确认业务规则}}` 或 `[待现场确认]` 占位，先行交付可用骨架 + 1~3 个精准追问。
4. **测试方案与常用参数默认落盘**：执行工作流 A 输出完整测试方案或用例矩阵时，**同步写入或更新本地 `qa-assets/test-cases/<模块>.md`**（记录测试范围、前置 `seed-recipes`、角色切换、用例步骤与预期断言；若经用户评审调整，须同步更新该文件以保持一致）；项目级常用测试角色账号映射与已确认业务阈值同步沉淀至 `qa-assets/test-params.md`（均放在 `qa-assets/` 下由 `.forceignore` 隔离，供后续迭代直接回归复用）。

### 工作流 B：QA 借用代码级能力验证功能（不扛覆盖率 KPI，测完即清）
本 Skill 站在**测试人员（QA）**视角，不替开发维护 75% 部署覆盖率，仅在需要验证复杂后端逻辑、异步或 200 条批量时借用代码测试能力：
1. **免部署优先，必须用 `@isTest` 则“临时类跑完即删”**：
   - 能用本地匿名 Apex（`.apex`）或 API 验证的，不部署类进 Org；
   - 若确实需要 `@isTest` 的自动回滚与 `System.runAs` 隔离特性，**统一写入带模块/时间戳前缀的临时测试类（如 `QA_Temp_<Module>_Test.cls`）集中跑完多个场景**，测后清理按第三节第 4 条执行（仅当拥有管理员/DEV 部署权限时可用）。
2. **按需加 `System.runAs` 与 200 条批量**：仅在涉及权限隔离/共享规则时加 `System.runAs(bizUser)`；仅在测 Trigger、Batch 或集合循环时造 200 条数据。
3. **默认禁止 `@isTest(SeeAllData=true)`**：`@isTest` 事务结束必定强制 `ROLLBACK`，`SeeAllData=true` 既不能把数据留给外部 UI 用，又会引入环境脏数据依赖；仅限极特殊系统级只读依赖且需说明理由。
4. **LWC Jest 按复杂度裁剪**：仅针对含复杂前端计算或状态机的组件，且仅在需要本地离线验算逻辑时生成 Jest（纯表单展示/透传型组件直接跳过）。

### 工作流 C：多业务账号 API 造数 + UI 闪电验收（降本提速主链路）
当需要以**普通业务视角**验证页面效果（布局、显隐、报错提示）或跑通完整业务流程时，按“**轻量切身份 -> API 造前置 -> 直达最后一公里 -> 闪电验收或人工核对**”执行（完整配置与代码模板按需读取 `references/auth_and_api_setup.md`）：

1. **多账号 Token 获取与本地复用（首选 `Login as` 缓存，JWT 作备选）**：
   - **首选（零配置冷启动）：管理员 `Login as` 提取 `sid` + 本地缓存复用**
     - 执行前先读取本地会话缓存文件（如 `qa-assets/.sf-sessions.local.json`，必须加入 `.gitignore` 与 `.forceignore`）；若缺某个角色的 Token 或调接口返回 `401 INVALID_SESSION_ID`，则暂停并提示管理员操作：
       - **推荐多角色提取姿势**：在主窗口保持管理员登录，使用 **Salesforce Inspector Reloaded → `Users` → `Incognito`** 按钮在独立无痕窗口打开目标用户（不覆盖主窗口管理员会话，可连续提取多个角色）；若无插件则在 `Setup -> Users` 点左侧 `Login`。
       - **提取正确的 `sid`**：在目标用户窗口按 `F12 -> Application -> Cookies`，在过滤框输入 `my.salesforce`，复制**网域为 `*.my.salesforce.com`** 的 `sid`（勿用 `*.lightning.force.com` 的 `sid`，否则调 REST API 会被拒；若列表未出现 `my.salesforce.com`，在地址栏访问 `https://<域名>.my.salesforce.com/home/home.jsp` 或点右上角齿轮进 `Setup` 即可刷出）。**复制完直接关闭无痕窗口，切勿点击 `Log out as <User>`**，否则会立刻吊销该 Token。
     - 拿到 `sid` 后写入本地缓存按角色/用户名索引，后续同角色测试直接复用；该 `sid` 可直接作为 `Authorization: Bearer <sid>` 调标准/自定义 REST API，也可拼接 `/secur/frontdoor.jsp?sid=<sid>&retURL=<目标路径>` 直达 UI。
     - **动态目标用户（如 MQL BD 分发）**：查出分发后的 `OwnerId` 后，若本地缓存尚无该 BD 的 `sid`，同样提示管理员 `Login as` 提取一次写入缓存即可。
   - **备选（高频无人值守/CI 场景）：OAuth 2.0 JWT Bearer Flow**
     - 若需长期无人值守批量切换多个固定账号，或遇到严格限制的 Connected App 接口拦截 UI `sid` 时，再按 `references/auth_and_api_setup.md` 配置自签名证书 + External Client App + 测试权限集（支持动态插入 `PermissionSetAssignment`）。
2. **权限最小化隔离（严防高危权限滥用）**：
   - 使用 `Login as` 时保持业务账号原有真实权限不变（无需额外提权）；若启用备选 JWT 方案，普通业务测试账号**只开启 `API Enabled`**，**不要**开 `Author Apex`（会连带要求 `View Setup`）。
   - 若确需通过匿名 Apex（`sf apex run`）构造复杂关联前置数据，应由专门的测试管理员账号执行（注意：匿名 Apex 不支持 `System.runAs()`），是否显式指定 `OwnerId` 视具体测试场景而定（如测归属权/共享可见性时指定目标业务员，测公共数据或跨部门场景则按需设置）；若业务规则强依赖“必须以业务员本人身份触发 DML”，则直接用该业务员的 `access_token` 调 REST/Composite API 造数。
3. **API 铺垫前置数据 + URL 直达目标页（砍掉 80% 耗时）**：
   - 禁止在 UI 中从首页点 App Launcher 一路新建前置数据（如先建客户再建联系人再建商机）。
   - 直接用业务 Token 调用 Salesforce REST API / Composite API 毫秒级创建前置记录，拿到 `recordId` 后，通过 `retURL` 一步直达目标页面：
     - 记录页/Quick Action：`/lightning/r/<sObject>/<recordId>/view`
     - 独立自定义 Tab：`/lightning/n/<Custom_Tab_API_Name>`
   - **高频造数配方沉淀（可复用资产）**：针对常用核心链路（如“建客户 → 建联系人 → 建商机”），可按需将造数与 `cleanup` 逻辑沉淀到本地非部署目录 `qa-assets/seed-recipes/`（如 `seed_opp_approval.mjs`，参数化传入 `username`/金额并带 `AutoTest_` 前缀），并在 `.forceignore` 中排除该目录，供后续测试直接复用。
   - **外部接口未打通时的灰盒旁路推进**：若全流程中间卡在外部 Callout（如 ERP/支付测试桩未就绪），必须先读 SF 侧回调/响应解析源码，**1:1 复刻其实际插入/更新的对象、字段与关联子记录**，通过匿名 Apex 或 REST API 注入成功/失败状态以推进后续主流程，严禁凭感觉只改单个状态字段。
4. **UI 闪电验收与降级直达（不维护固化 UI 脚本）**：
   - **AI 闪电验收（默认）**：直达目标页后，优先用**精简无障碍树（Accessibility Tree）**做文本级快速操作；若遇到未规范标注的自定义 LWC（如 `<div onclick>` 缺语义、图标缺 `alternative-text`），自动降级为局部截图视觉定位点击。在关键结果页或弹窗出现时截 1~2 张图，由 AI 视觉检查页面效果（字段显隐、排版错位、Toast 提示、报错文案）。注意 Salesforce 存在 CometD 长轮询，禁止等待 `networkidle` 卡死，应基于 DOM 加载与目标元素显式出现判断就绪。
   - **无浏览器工具或受限时的降级**：若当前运行环境仅挂载了 `SalesforceDX` / `sf` CLI 而无浏览器控制工具（或被跨域/认证拦截），**严禁脑补“页面已验收通过”**，应自动完成 API 前置造数，输出目标页面 URL（或 `frontdoor.jsp` 链接，同时提醒勿将含 `sid` 的完整链接贴入工单、群聊或 Git）与极简 3 步人工页面核对清单交由用户看 10 秒确认。

---

## 三、操作门禁与防幻觉护栏（必须严格遵守）

1. **只限 Sandbox / Scratch Org + 副作用隔离检查**：执行任何写操作（`sf data create/update/delete`、`sf apex run`、API 造数）前，必须确认目标 Org 为非生产环境；若对象挂有外发邮件、Webhook 或外部 ERP 同步 Flow/Callout，动手前先向用户确认 Sandbox 已关闭 Email Deliverability 或已指向测试桩。
2. **更新数据前“先查结构、再锁记录、必配清理”**：
   - 调用 `sf data` 或 REST API 读写字段前，**必须先通过 `sf sobject describe`（或本地元数据文件）核对字段真实 API Name、`updateable` 属性及 Picklist 合法值**，严禁凭记忆猜字段名（如把 `Discount_Rate__c` 猜成 `Discount__c`）。
   - 更新或删除前必须先 `sf data query` 锁定带测试前缀（如 `AutoTest_`）的特定 `Id`，严禁无条件批量改库；**测试记录默认保留供用户去 Sandbox 检查**，脚本应提供独立的清理函数/命令，**待用户确认后再执行清理**（仅当用户明确要求“测完自动清理”时才在 `finally` 中自动删除）。
3. **事实诚实**：未实际读取到的 Org 元数据、字段 API Name、权限集名称或测试执行结果，必须明确标注 `[待现场确认]` 或实际去查询，严禁脑补测试已通过或虚构字段名。
4. **防 DEV/生产环境元数据污染（长期底座台账 + 临时资产即删）**：
   - **区分两类测试资产**：
     - **长期测试底座**（仅当启用备选 JWT 或隔离外部联调时存在，如 JWT External Client App、`Automated_Test_Login_Access` 权限集、Mock Named Credential）：保留在 Sandbox 长期复用，**严禁拉入 `force-app/` 主业务目录或随业务 PR 部署到生产**（若需本地备份，放在独立目录并在 `.forceignore` 屏蔽）；同时在本地 **`qa-assets/org-test-setup.md`** 登记台账（资产名、所在 Sandbox、用途、一键删除/回滚命令）。若仅使用首选 `Login as` 方案，Org 侧零新增元数据，仅需确保本地 `qa-assets/.sf-sessions.local.json` 已加入 `.gitignore` 与 `.forceignore`。
     - **临时元数据与动态权限**（如 `QA_Temp_<Module>_Test.cls`、`PermissionSetAssignment` 动态授权）：单次执行结束必须立即删除清理，不在公共环境留残留。
     - **业务测试记录**（带 `AutoTest_` 前缀）：默认保留至用户确认验收后再触发清理（除非用户指定自动清理）。
   - LWC Jest（`__tests__`）与 `qa-assets/` 下的造数脚本仅存本地，严禁部署至 Salesforce Org。

---

## 四、测试结果交付与详细报告落盘规范（严防偷懒缩水）

每次执行完工作流 B/C 功能验收（零碎单次 SOQL 排查除外），必须**“对话给精简总览 + 本地落盘详细报告”**双轨交付，严禁只贴原始终端日志、只写一行 `PASSED` 敷衍或含糊回复“已测完通过”：

1. **对话内交付（快速扫读）**：
   - 输出**测试结论总览表**（`场景 | 执行身份 | 验证手段 | 状态 | 核心证据 recordId/状态码`）、失败根因摘要、未实测项降级清单（含直达路径）及清理回执，并附上详细报告文件链接。
2. **本地落盘详细报告（`qa-assets/test-reports/<YYYY-MM-DD>_<模块>.md`）**：
   报告文件**禁止偷懒省略明细**，必须包含以下完整内容：
   - **测试环境与依据**：目标 Sandbox 别名、测试时间、关联需求/本地代码路径、执行角色与权限背景。
   - **逐条用例实测明细**（每条用例均须展开，不可只列结论）：
     - **前置数据与输入**：实际构造的测试参数、生成的 `recordId` 及关联 `seed-recipes`；
     - **执行过程与实测响应**：实际执行的 API 端点/SOQL/匿名 Apex/页面路径，以及真实返回的状态码、落库关键字段值或页面现象；
     - **预期 vs 实测对比**：逐项比对 PRD 预期与实际结果；若使用了外部接口旁路模拟，必须写明模拟注入的对象、字段与数值，并标注 `PASSED（外部调用已旁路模拟）` 及提醒“真实外部接口仍需独立联调”。
   - **失败与阻塞项定位**：直接给出报错原文核心行、关联的代码/Flow 位置（如 `OpportunityTrigger.cls`）与触发条件，方便直接提单修复。
   - **数据保留与清理回执**：列出本次保留供检查的测试记录 `recordId` 及一键清理命令（若用户指定自动清理则汇报已清理）、临时 `@isTest` 类/动态权限是否已从 Sandbox 删除，以及新增或更新的本地资产路径。

---

## 五、跨技能协同（与现有 Skill 联动）

- **联动 `output-director`**：所有输出的测试矩阵、排查结论与脚本说明默认执行高信噪比纪律——禁绝客套废话、不堆砌空洞套话、未实测内容明确标注 `[待现场确认]`。
- **联动 `socratic-inquisitor`**：遇到自相矛盾的需求或高风险架构盲区时，先切入反问模式点破漏洞，用户确认后再生成测试资产。
- **联动 `synthetic-scars`**：遇到特定 Org 的反直觉深坑（如特定 Flow 递归锁、CometD 卡死、特殊组件闭源 Shadow DOM 限制）并排雷后，按 `synthetic-scars` 规范沉淀避雷记录，后续测试同模块前优先调取。
