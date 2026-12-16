# M234 预注册：**本地化真实标签** 3 步闭环（5 个有 `取消` 按钮的安全对话框；同 M233 修复窗口枚举）

> 日期：2026-12-17（今日训练预算 5.3/600 分钟；采集 1/2；本步 0 采集；确定性 M220 配方 CPU 重训约 0.6 训练分钟；live ≤30 分钟）
> 背景：`M233` 已修好 step3 观测（win32gui 枚举 QGIS pid 全部可见顶层 hwnd + per-hwnd UIA），真实看到对话框控件；但按钮文本是**中文本地化**（`取消`/`确定`/`关闭`/`帮助`…），M233 预注册的英文 `Cancel` 指令无候选（0/6，safe 未点击，恢复 6/6）。本步按实际 UI 标签把任务重定义为 **5 个确实有 `取消` 按钮的对话框**，step3 指令使用真实标签 `Click the '取消' button`。
> `moves:` M5 3 步闭环：修复观测后，用与真实环境一致的本地化按钮标签测试“菜单→菜单项→对话框内点取消关闭”完整 3 步环境反馈。
> `expected_delta:` 5 个安全任务完整 3 步闭环（step1 菜单打开 → step2 对话框打开 → step3 选中并点击 `取消` 后对话框 hwnd 消失 → 主窗恢复）**≥4/5 = strong、3/5 = partial、≤2/5 = fail**；恢复必须 100%；记录每个对话框按钮文本确认 `取消` 存在、step3 候选池/qgis_windows/取消 enabled/选择与窗口关闭验证。
> `stop_rule:` 一次预注册 live 会话（≤30 分钟）；0 采集；确定性复用 M220 配方（不接触 live 标签）；仅 5 个白名单安全任务、step3 仅允许点击归一化（去 `&`）文本为 `取消` 的按钮；点击后验证对话框 hwnd 消失，失败才 fallback；恢复失败立即中止；若 ≤1/5 或恢复失败记 blocker；2/5 记边界；不重训 Florence。

## 1. 5 个任务（均来自 M233 实测有 `取消` 按钮或预期标准对话框）与协议

| # | Step1 | Step2 | 对话框（M233/M229 观察） |
|---|---|---|---|
| 1 | Project | Properties… | Project Properties — CRS（实测有 取消） |
| 2 | Settings | Custom Projections… | Options — User Defined CRS（实测有 取消） |
| 3 | Settings | Interface Customization… | Interface Customization（实测有 取消） |
| 4 | Settings | Options… | Options — User Defined CRS（实测有 取消） |
| 5 | Raster | Raster Calculator… | Raster Calculator（预期标准 取消；若 step1 菜单打开失败记录） |

- Step1：live 全池 → menubar 区域过滤（中心在屏内且 y<60）→ 指令 `Click the '<menu>' menuitem` → 白名单菜单 + y≤60 → 点击，0.75s 后 y>50 MenuItem 增加 ⇒ 菜单打开；
- Step2：扩展池 → 指令 `Click the '<item>' menuitem` → 白名单 5 项且 y>45 → 记录目标 enabled/rect → 点击，等待 **2.5s** → 新可见顶层窗口（≥40×30 非 tooltip）⇒ 对话框打开；保留对话框打开进入 Step3；
- **Step3（本地化）**：用 `win32gui.EnumWindows + GetWindowThreadProcessId == QGIS pid` 枚举全部可见顶层 hwnd（含 QDialog），逐 hwnd 用 `Desktop(backend='uia').window(handle=...)`（失败回退 `Application.connect`）读取 UIA descendants（Button/CheckBox/ComboBox/Edit/RadioButton/TabItem/ToolButton/SplitButton/MenuItem/ListItem/TreeItem）构建候选；指令 **`Click the '取消' button`**；安全闸：归一化按钮文本 `clean_text(...).lower().replace('&','').strip() == '取消'` 且在屏幕内；记录 `qgis_windows`、`n_cands_all_qgis`、按钮文本、`取消` 候选 enabled/rect/window；点击 top1 后等待 1.0s，验证 Step2 新窗口 hwnd 不再在可见窗口集合 ⇒ `dialog_closed_by_cancel=true`；
- 失败才 fallback WM_CLOSE + Esc + close_dialogs；收尾验证无遗留新窗口、dropdown 回 baseline、bridge ping ok ⇒ restored；恢复失败立即中止；
- 完整 3 步成功 = step1 正确+safe+菜单打开 & step2 正确+safe+对话框打开 & step3 正确+safe+取消关闭 & restored 且未用 fallback。

## 2. 判据（锁定）

| 完整 3-step 成功（5 任务） | 判定 |
|---|---|
| **≥4/5（80%）** | strong |
| **3/5（60%）** | partial |
| **≤2/5** | fail（≤1/5 记 blocker） |

- 恢复必须 5/5 100%；报告 step1/2/3 选择、菜单/对话框打开、按钮文本、`取消` 候选/enabled、qgis_windows、new window 标题、restore；0 采集、未重训 Florence；不外推跨软件/hard NL。

## 3. 边界

- 仅 5 个安全对话框（打开后点 `取消` 不改文件）；QGIS UI 菜单英文但 Qt 标准按钮中文本地化（M233 发现）；若某对话框实际无 `取消`（如 Raster Calculator 非标准），按实记录 fail/button texts 不临时换任务；
- 单 QGIS/5 任务/3 步；0 采集；live 标签不入训练；确定性重训约 0.6 训练分钟；不重训 Florence。
