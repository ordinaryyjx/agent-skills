# 多角色 Token 获取（首选 `Login as` 本地缓存 + 备选 JWT）与 API 直达实操模板

本参考文件用于支持 `salesforce-test-architect` 工作流 C 的快速落地。

---

## 一、首选方案：管理员 `Login as` 提取 `sid` + 本地缓存复用（零 Org 改造）

适用场景：日常 QA 测试、多角色权限验证，希望在 Sandbox 里**不新建 App、不建权限集、不改任何元数据**。

### 1. 提取步骤（当本地缓存缺该角色或 Token 过期时执行）
1. **开启权限（仅首次）**：`Setup -> Login Access Policies -> 勾选 Administrators Can Log in as Any User` 并保存。
2. **无痕模拟登录（推荐，不覆盖管理员会话）**：
   - 在主窗口保持管理员登录，打开 **Salesforce Inspector Reloaded → `Users` → 搜索目标用户 → 点击 `Incognito`**，会在独立无痕窗口打开该用户界面（可连续提取多个角色，互不覆盖）。
   - 若无插件，也可在 `Setup -> Users` 点击目标用户左侧 `Login`（注意普通窗口会覆盖当前管理员 Cookie）。
3. **提取 `*.my.salesforce.com` 域的 `sid`（F12）**：
   - 在目标用户窗口按 `F12 -> Application（应用）-> Cookies`，在过滤框输入 `my.salesforce`，复制**网域（Domain）为 `*.my.salesforce.com`** 的 `sid` Value。
   - **重要避坑**：不要复制 `*.lightning.force.com` 域的 `sid`（前端域 Token 调 REST API 会报错）。若左侧仅看到 `lightning.force.com`，在地址栏直接访问 `https://<你的域名>.my.salesforce.com/home/home.jsp`（或点右上角齿轮进 `Setup`）即可刷出 `my.salesforce.com` 的 Cookie。
   - **关键注意**：复制完 `sid` 后**直接关闭该无痕窗口即可，千万不要点击页面顶部的 `Log out as <User>`**，否则会立刻吊销刚刚提取的 `sid`。

### 2. 本地缓存文件结构（`qa-assets/.sf-sessions.local.json`）
> **安全隔离**：`qa-assets/.sf-sessions.local.json` 必须同时加入 `.gitignore` 与 `.forceignore`，严禁提交至 Git 或在工单/群聊中明文转发。

```json
{
  "qa-sandbox": {
    "sales_rep": {
      "username": "sales.rep@example.com.qa",
      "instanceUrl": "https://your-domain--qa.sandbox.my.salesforce.com",
      "accessToken": "<sid>",
      "updatedAt": "2026-12-11T14:50:00+08:00"
    }
  }
}
```

---

## 二、统一 Session 读取与 `frontdoor.jsp` 直达封装（TypeScript）

```typescript
import { readFileSync } from 'fs';
import { execFileSync } from 'child_process';

export interface SfSession {
  accessToken: string;
  instanceUrl: string;
}

const sessionCache = new Map<string, SfSession>();

/**
 * 优先从本地 qa-assets/.sf-sessions.local.json 读取 Login as 缓存的 sid；
 * 若启用备选 JWT 模式（useJwt = true），则通过 sf cli 静默换取 Token。
 */
export function getBusinessSession(roleOrUsername: string, orgAlias = 'qa-sandbox', useJwt = false): SfSession {
  const cacheKey = `${orgAlias}:${roleOrUsername}`;
  if (sessionCache.has(cacheKey)) {
    return sessionCache.get(cacheKey)!;
  }

  if (!useJwt) {
    const raw = readFileSync('./qa-assets/.sf-sessions.local.json', 'utf-8');
    const store = JSON.parse(raw);
    const entry = store?.[orgAlias]?.[roleOrUsername];
    if (!entry?.accessToken || !entry?.instanceUrl) {
      throw new Error(`本地缓存缺少 [${orgAlias} -> ${roleOrUsername}] 的 Token，请管理员 Login as 提取 sid 后写入缓存`);
    }
    const session = { accessToken: entry.accessToken, instanceUrl: entry.instanceUrl };
    sessionCache.set(cacheKey, session);
    return session;
  }

  // 备选 JWT 模式
  const clientId = process.env.SF_CLIENT_ID;
  const keyFile = process.env.SF_JWT_KEY_PATH || './server.key';
  const loginUrl = process.env.SF_LOGIN_URL || 'https://test.salesforce.com';
  if (!clientId) throw new Error('启用 JWT 模式缺少环境变量 SF_CLIENT_ID');

  try {
    const cachedRaw = execFileSync('sf', ['org', 'display', '-o', roleOrUsername, '--json'], { encoding: 'utf-8' });
    const cached = JSON.parse(cachedRaw);
    const session = { accessToken: cached.result.accessToken, instanceUrl: cached.result.instanceUrl };
    sessionCache.set(cacheKey, session);
    return session;
  } catch {
    execFileSync(
      'sf',
      ['org', 'login', 'jwt', '--client-id', clientId, '--jwt-key-file', keyFile, '--username', roleOrUsername, '--instance-url', loginUrl, '--alias', roleOrUsername],
      { stdio: 'pipe' }
    );
    const raw = execFileSync('sf', ['org', 'display', '-o', roleOrUsername, '--json'], { encoding: 'utf-8' });
    const parsed = JSON.parse(raw);
    const session = { accessToken: parsed.result.accessToken, instanceUrl: parsed.result.instanceUrl };
    sessionCache.set(cacheKey, session);
    return session;
  }
}

/**
 * 拼装免密直达 URL，直接跳过登录页与 MFA
 */
export function buildFrontdoorUrl(session: SfSession, retURL = '/lightning/page/home'): string {
  return `${session.instanceUrl}/secur/frontdoor.jsp?sid=${session.accessToken}&retURL=${encodeURIComponent(retURL)}`;
}
```

---

## 三、API 铺垫前置数据 + 生成 `frontdoor.jsp` 直达链接 + 独立清理（Node.js / TS）

```typescript
import { getBusinessSession, buildFrontdoorUrl } from './sf-auth';

export async function prepareAndOpenTarget() {
  const salesSession = getBusinessSession('sales_rep', 'qa-sandbox');

  const createRes = await fetch(`${salesSession.instanceUrl}/services/data/v62.0/sobjects/Opportunity`, {
    method: 'POST',
    headers: {
      Authorization: `Bearer ${salesSession.accessToken}`,
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({
      Name: `AutoTest_HighDiscount_${Date.now()}`,
      StageName: 'Prospecting',
      CloseDate: '2026-12-31',
      Amount: 150000,
    }),
  });
  if (createRes.status === 401) {
    throw new Error('401 INVALID_SESSION_ID：当前 sid 已过期，请管理员重新 Login as 提取并刷新本地缓存');
  }
  if (!createRes.ok) {
    throw new Error(`造数失败: ${createRes.status} ${await createRes.text()}`);
  }
  const { id: oppId } = await createRes.json();

  // 注意：含 sid 的 URL 等同于实时会话凭证，严禁粘贴至工单、群聊或 Git
  const targetUrl = buildFrontdoorUrl(salesSession, `/lightning/r/Opportunity/${oppId}/view`);
  console.log('直达验收链接:', targetUrl);
  console.log('待验收/核对完成后，执行清理记录 ID:', oppId);

  return { oppId, salesSession };
}

/**
 * 独立清理函数：
 * - 测试记录默认保留，方便测试人员去 Sandbox 查看数据并核对；待用户确认后再调用此函数清理；
 * - 仅当用户明确要求“测完自动清理”时，才放入 try ... finally 中自动调用。
 */
export async function cleanupOpportunity(oppId: string, salesSession = getBusinessSession('sales_rep', 'qa-sandbox')) {
  await fetch(`${salesSession.instanceUrl}/services/data/v62.0/sobjects/Opportunity/${oppId}`, {
    method: 'DELETE',
    headers: { Authorization: `Bearer ${salesSession.accessToken}` },
  });
}
```

---

## 四、备选方案：OAuth 2.0 JWT Bearer Flow（适合高频无人值守/CI）

仅当团队需要长期无人值守批量切换固定账号，或遇到受限 Connected App 接口拦截 UI `sid` 时启用：
1. **生成自签名证书**：
   ```bash
   openssl genrsa -out server.key 2048
   openssl req -new -x509 -sha256 -key server.key -out server.crt -days 1825
   ```
   > `server.key` 严禁提交到 Git，必须加入 `.gitignore`。
2. **Sandbox 侧配置**：
   - 新建测试权限集（如 `Automated_Test_Login_Access`）：仅开启 `API Enabled`，**不要**开启 `Author Apex`；固定账号可预分配，动态分发场景（如 MQL BD）可在运行时通过 `PermissionSetAssignment` 动态插入并在测后清理。
   - 配置 External Client App（或 Connected App）：开启 `Enable OAuth Settings` 与 `Enable JWT Bearer Flow`，Scopes 至少含 `api`、`web`，上传 `server.crt`，`Permitted Users` 设为 `Admin approved users are pre-authorized`，`IP Relaxation` 设为 `Relax IP restrictions`，关联上述权限集并记录 `Consumer Key (Client ID)`。
   - 会话检查：确认测试账号未开启强制前端 `High Assurance` 会话限制。

---

## 五、常见踩坑速查

| 现象 | 根因 | 解法 |
| :--- | :--- | :--- |
| 调接口报 `401 INVALID_SESSION_ID` | `Login as` 提取的 `sid` 已过期，或提取后误点了 `Log out as` | 管理员重新用 `Incognito` 提取 `sid` 刷新缓存；提取后直接关无痕窗口，勿点退出 |
| 调接口报 `This session is not valid for use with the REST API` | 复制了 `*.lightning.force.com` 域下的前端 `sid` | 在无痕窗口访问 `https://<域名>.my.salesforce.com/home/home.jsp` 后，在 F12 Cookies 过滤 `my.salesforce` 复制对应域的 `sid` |
| `frontdoor.jsp` 跳转后仍弹验证码 | Profile 限制了 IP 或开启了 High Assurance 会话 | Sandbox Profile 放开当前测试机出口 IP；确认会话级别为 Standard |
| 调 API 报 `API_DISABLED_FOR_ORG` | 业务 Profile 默认没开 `API Enabled` | JWT 模式下在 `Automated_Test_Login_Access` 开启 `API Enabled`；`Login as` 模式下改用管理员按场景造数（如指定 `OwnerId`）再进 UI 验收 |
| 浏览器自动化等待页面加载超时 | 等待了 `networkidle`，被 Salesforce CometD 长轮询阻塞 | 改为基于 DOM 加载完毕 + 目标元素显式出现判断就绪 |
| 无障碍树里看不到自定义 LWC 的按钮/输入框 | 组件内用了 `<div onclick>`、纯图标缺 `alternative-text` 或原生 `<input>` 无 `label`/`aria-label` | AI 闪电验收时自动降级为截图视觉定位点击；开发期优先用 `<lightning-*>` 或补齐 `aria-label` |

---

## 六、本地隔离与测试底座台账模板

### 1. `.forceignore` 与 `.gitignore` 分级隔离
- **`.forceignore`**（防止 `sf project deploy` / `retrieve` 推入 Org）：
  ```gitignore
  qa-assets/
  server.key
  server.crt
  ```
- **`.gitignore`**（仅屏蔽敏感凭证，保留 `test-cases/`、`seed-recipes/` 与台账进 Git 共享）：
  ```gitignore
  qa-assets/*.local.json
  server.key
  server.crt
  ```

### 2. `qa-assets/org-test-setup.md` 台账模板（仅启用备选 JWT 或隔离 Mock 时登记）
```markdown
# Sandbox 测试底座台账（严禁部署至生产）

| 资产类型 | API Name / 名称 | 适用 Org 别名 | 用途说明 | 清理 / 回滚方式 |
| :--- | :--- | :--- | :--- | :--- |
| External Client App | `QA_JWT_Test_App` | `qa-sandbox` | 多业务账号 JWT 免密直达 | Sandbox Setup 中停用或删除 |
| Permission Set | `Automated_Test_Login_Access` | `qa-sandbox` | 仅含 `API Enabled`，供测试账号登录/造数 | `sf data delete` 清理分配记录后删权限集 |
| Named Credential | `Mock_ERP_Endpoint` | `qa-sandbox` | 指向测试桩，隔离真实 ERP | 切回默认或删除测试凭证 |
```
