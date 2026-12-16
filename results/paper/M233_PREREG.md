# M233 预注册：修复 step3 窗口枚举后重测 **3 步闭环**（同 6 个安全对话框任务；win32gui 按 QGIS pid 枚举全部顶层 hwnd + per-hwnd UIA）

> 日期：2026-12-17（今日训练预算 4.7/600 分钟；采集 1/2；本步 0 采集；确定性 M220 配方 CPU 重训约 1 训练分钟；live ≤30 分钟）
> 背景：`M232` 3 步闭环 0/6 是**仪器 bug**：step3 用 `pywinauto.Desktop.windows(visible_only=True)` 过滤 `element_info.process_id` 时漏掉刚打开的 QDialog（step2 win32gui 已看到新顶层窗口），step3 候选池只有主窗 119 项、无 Cancel 候选，模型未点错（safe_cancel 拦截），恢复 6/6。`M229`/`M231` 两步闭环 14/14 strong。本步修 step3 观测后重测同 6 任务。
> `moves:` M5 3 步闭环：用操作系统级窗口枚举（win32gui EnumWindows + GetWindowThreadProcessId == QGIS pid）拿到包含 QDialog 的全部可见顶层窗口，逐个 hwnd 包 UIA 读取控件；真正测试“菜单→菜单项→对话框内 Cancel 按钮”3 步环境反馈。
> `expected_delta:` 同 6 个安全任务完整 3 步闭环（step1 菜单打开 → step2 对话框打开 → step3 点击 Cancel 后对话框消失 → 恢复主窗）从 M232 仪器失败 **0/6 → ≥5/6 = strong、4/6 = partial、≤3/6 = fail**；恢复必须 100%；记录每个对话框按钮文本（确认 Cancel 存在）、step3 候选池 qgis 窗口数/候选数、Cancel enabled、选择正确与窗口关闭验证。
> `stop_rule:` 一次预注册 live 会话（≤30 分钟）；0 采集；确定性复用 M220 配方（不接触 live 标签）；仅 6 个白名单安全任务；step3 仅允许点击归一化后文本为 `cancel`（去 `&` 助记符）的白名单按钮；点击后验证对话框 hwnd 消失，失败才 fallback；恢复失败立即中止；若仍 ≤1/6 或恢复失败记 blocker；若 2–3/6 记录边界；不重训 Florence。

## 1. 修复后的 step3 观测（锁定）

- 用 `win32gui.EnumWindows` + `win32process.GetWindowThreadProcessId == QGIS pid` 列出所有**可见顶层窗口**（矩形>2×2），返回 `qgis_windows`（handle/title/class/rect，应同时含主窗与打开的 QDialog）；
- 对每个 hwnd 调 `Desktop(backend='uia').window(handle=hwnd)`（失败回退 `Application(backend='uia').connect(handle=hwnd).window(handle=hwnd)`）；读取其 UIA descendants 中控件类型 Button/CheckBox/ComboBox/Edit/RadioButton/TabItem/ToolButton/SplitButton/MenuItem，收集非空 text/rect/enabled/control_type（dedupe text+rect）；
- 记录每 trial 的 `qgis_windows`、`n_cands_all_qgis`、所有按钮文本 `dialog_button_texts`（含窗口标题），以及 clean_text 去 `&` 后等于 `cancel` 的候选列表；
- Step3 指令仍为 `Click the 'Cancel' button`；安全闸：top1 归一化 clean text == `cancel` 且在屏幕内；点击 top1 中心，等待 1.0s；验证 step2 新窗口 hwnd 不再在可见窗口集合 ⇒ `dialog_closed_by_cancel=true`；若失败才 WM_CLOSE/close_dialogs fallback；
- 其余同 M229/M231：step1 menubar 区域过滤（中心在屏幕内 y<60、2.5s step2 等待、白名单安全、Esc/close_dialogs 恢复）；完整 3 步成功 = step1 正确+菜单打开 & step2 正确+对话框打开 & step3 选择正确+safe+cancel 关闭 & restored 且未用 fallback。

## 2. 6 个任务（同 M232）

Project→Properties…；Project→Snapping Options…；Settings→Keyboard Shortcuts…；Settings→Interface Customization…；Settings→Options…；Raster→Raster Calculator…。

## 3. 判据（锁定）

| 完整 3-step 成功（6 任务） | 判定 |
|---|---|
| **≥5/6（≥83.3%）** | strong |
| **4/6（66.7%）** | partial |
| **≤3/6** | fail（≤1/6 记 blocker） |

- 恢复必须 6/6 100%；报告 step1/2/3 选择、菜单/对话框打开、按钮文本（Cancel 是否找到）、qgis_windows 列表、new window 标题、restore；0 采集、未重训 Florence；不外推跨软件/hard NL。

## 4. 边界

- 6 个任务均为 M229 已验证安全对话框；step3 只点 Cancel（不点 OK/Apply、不改文件）；若对话框按钮文本不是 Cancel（本地化/不同命名）则按实记录 fail/button texts，不临时换任务；
- 单 QGIS/6 任务/3 步；0 采集；live 标签不入训练；确定性重训计约 1 训练分钟。
