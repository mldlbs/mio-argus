# M235 预注册：本地化三步闭环 **新 6 个安全对话框任务**泛化（含文件对话框/Mesh/Embed/Plugins）

> 日期：2026-12-17（今日训练预算 5.9/600 分钟；采集 1/2；本步 0 采集；确定性 M220 配方 CPU 重训约 0.6 训练分钟；live ≤30 分钟）
> 背景：`M234` 在 5 个标准设置/属性/计算器对话框上（实际中文 `取消` 按钮）达到 **3 步闭环 5/5=100% strong**（菜单 5/5、对话框 5/5、点击 `取消` 关闭窗口 5/5、恢复 5/5、0 fallback）；`M229/M231` 两步 14/14 strong。本步测试**新 6 个安全对话框任务**（不同菜单/对话框类型，含文件对话框、Mesh Calculator、Embed Layers、Plugin Manager），同修复版 win32gui+per-hwnd UIA 观测与 `Click the '取消' button` 指令。
> `moves:` M5 3 步闭环泛化：用新 6 个安全对话框验证本地化 UIA 按钮点击 3 步闭环不是过拟合 M234 的 5 个对话框/3 个菜单。
> `expected_delta:` 6 个新任务完整 3 步闭环（菜单打开 → 对话框打开 → 点击 `取消` 后对话框 hwnd 消失 → 恢复主窗）**≥5/6 = strong、4/6 = partial、≤3/6 = fail**；恢复必须 100%；记录每个对话框按钮文本（确认是否含 `取消`）、qgis_windows、step3 选择/enabled/窗口关闭、新窗口标题；0 采集。
> `stop_rule:` 一次预注册 live 会话（≤30 分钟）；0 采集；确定性复用 M220 配方（不接触 live 标签）；仅 6 个白名单安全任务；step3 仅允许点击归一化文本为 `取消` 的按钮；点击后验证对话框 hwnd 消失，失败才 fallback；恢复失败立即中止；若 ≤1/6 或恢复失败记 blocker；2–3/6 记录边界；不重训 Florence。

## 1. 6 个新安全任务（均只打开后取消/关闭，不写文件、不改项目）

| # | Step1 菜单 | Step2 菜单项 | 预期窗口/对话框 |
|---|---|---|---|
| 1 | Layer | Embed Layers and Groups… | Select Layers and Groups to Embed |
| 2 | Mesh | Mesh Calculator… | Mesh Calculator |
| 3 | Project | Open… | 文件打开对话框（取消关闭） |
| 4 | Project | Save As… | 文件另存对话框（取消关闭；不保存） |
| 5 | Layer | Add from Layer Definition File… | 文件打开对话框（取消关闭） |
| 6 | Plugins | Manage and Install Plugins… | 插件管理/Fetching repositories 对话框 |

- Step1：live 全池 → menubar 区域过滤（中心在屏内 y<60）→ 指令 `Click the '<menu>' menuitem` → 白名单 13 菜单 + y≤60 → 点击 → 0.75s 后 y>50 MenuItem 增加 ⇒ 菜单打开；
- Step2：扩展池 → 指令 `Click the '<item>' menuitem` → 白名单 6 项且 y>45 → 记录目标 enabled/rect → 点击 → 等待 **2.5s** → 新可见顶层窗口（≥40×30 非 tooltip）⇒ 对话框打开（记录标题/尺寸/class）；保留打开进入 Step3；
- **Step3（同 M234 修复版）**：win32gui 按 QGIS pid 枚举全部可见顶层 hwnd（主窗+对话框）→ per-hwnd UIA 包装读取控件（Button/CheckBox/ComboBox/Edit/RadioButton/TabItem/ToolButton/SplitButton/MenuItem/ListItem/TreeItem）→ 指令 **`Click the '取消' button`**；安全闸：归一化（去 `&`、lower、strip）clean_text == `取消` 且在屏幕内；记录 qgis_windows/候选数/全部按钮文本/取消候选 enabled/rect/window；点击 top1 后等待 1.0s，验证 Step2 新窗口 hwnd 不再可见 ⇒ `dialog_closed_by_cancel=true`；
- 失败才 fallback WM_CLOSE + Esc + close_dialogs；收尾验证无遗留新窗口、dropdown 回 baseline、bridge ping ok ⇒ restored；恢复失败立即中止；
- 完整 3 步成功 = step1 正确+safe+菜单打开 & step2 正确+safe+对话框打开 & step3 正确+safe+取消关闭 & restored 且未用 fallback。

## 2. 判据（锁定）

| 完整 3-step 成功（6 新任务） | 判定 |
|---|---|
| **≥5/6（≥83.3%）** | strong |
| **4/6（66.7%）** | partial |
| **≤3/6** | fail（≤1/6 记 blocker） |

- 恢复必须 6/6 100%；报告按钮文本（确认 `取消` 是否存在；若某对话框只用 `关闭` 等则按实记录 fail 不换任务）、step1/2/3 选择、窗口标题、qgis_windows、restore；0 采集、未重训 Florence；不外推跨软件/hard NL。

## 3. 边界

- 6 个任务均安全：只打开文件/插件/属性对话框后点 `取消`（不保存、不载入文件、不改项目）；QGIS 菜单英文、Qt 标准按钮中文（沿用 M233/M234 发现）；文件对话框可能含 `取消`（Qt 标准中文翻译），若实际按钮文本不同则按实记录；
- 单 QGIS/6 任务/3 步；0 采集；live 标签不入训练；确定性重训约 0.6 分钟；不重训 Florence。
