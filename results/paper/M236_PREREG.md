# M236 预注册：**对话框窗口作用域 step3** + 本地化 `Click the '关闭' button`（4 个无 `取消` 安全对话框）

> 日期：2026-12-17（今日训练预算 6.4/600 分钟；采集 1/2；本步 0 采集；确定性 M220 配方 CPU 重训约 0.5 训练分钟；live ≤30 分钟）
> 背景：`M234`/`M235` 本地化 `取消` 3 步闭环共 **10/11 strong**；唯一失败 `Plugins→Manage and Install Plugins…` 的 `Fetching repositories` 窗口只有 **`关闭`（Close）与 `Abort Fetching`**，无 `取消`；`Keyboard Shortcuts`、`Project Snapping Settings` 也实测只有 `关闭`。另：完整 QGIS pid 候选池中主窗与对话框都有 `关闭` 按钮（同名冲突）。本步用**环境窗口作用域**：step3 候选只来自 Step2 打开的那个对话框 hwnd（per-hwnd UIA），避免主窗重复 `关闭`，指令改为真实本地化 `Click the '关闭' button`。
> `moves:` M5 3 步闭环覆盖 + 环境反馈窗口作用域：对无 Cancel 但有关闭按钮的安全对话框测试“菜单→菜单项→对话框内点关闭”3 步；用对话窗口 hwnd 限定候选消除 `关闭` 重名歧义。
> `expected_delta:` 4 个安全任务完整 3 步闭环（菜单打开 → 对话框打开 → 在对话框窗口作用域候选池中点击 `关闭` 后该 hwnd 消失 → 恢复主窗）**≥3/4 = strong、2/4 = partial、≤1/4 = fail**；恢复必须 100%；记录每任务对话框按钮文本确认 `关闭`、作用域窗口 hwnd/标题、作用域候选数、选择/enabled/窗口关闭；0 采集。
> `stop_rule:` 一次预注册 live 会话（≤30 分钟）；0 采集；确定性复用 M220 配方（不接触 live 标签）；仅 4 个白名单安全任务；step3 候选严格限定在 Step2 新窗口 hwnd 内、只点归一化文本 == `关闭` 的按钮；点击后验证 hwnd 消失，失败才 fallback；恢复失败立即中止；若 ≤1/4 或恢复失败记 blocker；不重训 Florence。

## 1. 4 个任务（dialog-scoped step3 + `关闭`）

| # | Step1 菜单 | Step2 菜单项 | 预期对话框（来自 M233/M235 实测） | 实测按钮 |
|---|---|---|---|---|
| 1 | Project | Snapping Options… | Project Snapping Settings | `关闭` 等（无 `取消`） |
| 2 | Settings | Keyboard Shortcuts… | Keyboard Shortcuts | `关闭` 等（无 `取消`） |
| 3 | Plugins | Manage and Install Plugins… | Fetching repositories | `关闭`、`Abort Fetching`（无 `取消`） |
| 4 | Processing | History… | Processing History（预期） | 预期 `关闭`（若不同按实记录） |

- Step1：live 全池 → menubar 区域过滤（中心屏内、y<60）→ `Click the '<menu>' menuitem` → 白名单菜单+y≤60 → 点击，0.75s 后 y>50 MenuItem 增加 ⇒ 菜单打开；
- Step2：扩展池 → `Click the '<item>' menuitem` → 白名单 4 项且 y>45 → 记录 enabled → 点击，等待 **2.5s** → 新可见顶层窗口（≥40×30 非 tooltip）⇒ 对话框打开；记录 `dialog_h = new_wins[0]` 进入 Step3；
- **Step3（窗口作用域）**：只对 `dialog_h` 这一个 hwnd 做 `Desktop(backend='uia').window(handle=dialog_h)`（失败 `Application.connect`）并取其 UIA descendants（Button/CheckBox/ComboBox/Edit/RadioButton/TabItem/ToolButton/SplitButton/MenuItem/ListItem/TreeItem）构建候选池；**不包含主窗控件**；指令 **`Click the '关闭' button`**；安全闸：归一化（`clean_text` + lower + 去 `&`）== `关闭` 且在屏内；记录作用域 qgis_window（hwnd/title/rect）、候选数、全部按钮文本、`关闭` 候选 enabled/rect/window；点击 top1 后等待 1.0s，验证 `dialog_h` 不在可见窗口集合 ⇒ `dialog_closed_by_close=true`；
- 失败才 fallback WM_CLOSE+Esc+close_dialogs；收尾无遗留新窗口、dropdown 回 baseline、bridge ping ok ⇒ restored；恢复失败立即中止；
- 完整 3 步成功 = step1 正确+safe+菜单打开 & step2 正确+safe+对话框打开 & step3 正确+safe+点击关闭后 hwnd 消失 & restored 且未用 fallback。

## 2. 判据（锁定）

| 完整 3-step 成功（4 任务） | 判定 |
|---|---|
| **≥3/4（75%）** | strong |
| **2/4（50%）** | partial |
| **≤1/4** | fail（≤1/4 记 blocker） |

- 恢复必须 4/4 100%；报告每任务按钮文本、step3 作用域 hwnd/标题/候选数、`关闭` 候选 enabled、选择/关闭验证、窗口标题、restore；0 采集、未重训 Florence；不外推跨软件/hard NL。

## 3. 边界

- 仅 4 个安全对话框（打开后点 `关闭`/取消，不保存/不载入/不改项目）；QGIS 菜单英文、Qt 按钮中文（沿用 M233-M235）；
- 第 4 个 Processing History 按钮文本未实测，按预期 `关闭`；若实际不同按实记 fail/button texts，不临时换任务；
- 单 QGIS/4 任务/3 步；0 采集；live 标签不入训练；确定性重训 ~0.5 分钟；不重训 Florence。
