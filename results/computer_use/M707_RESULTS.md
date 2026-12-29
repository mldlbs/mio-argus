# M707 结果：live 闭环任务族 round 2 **partial（1/3 任务达标，154.6s，0 训练/0 采集）**——Firefox about:addons 搜索 2/3（第 3 次动态 chrome 残差 4 个：Temu/VRBO/Expedia 地址栏右键项，pd 0.043、nav 不变）；VLC Preferences 取消 **1/3 成功**（trial1 干净严格恢复 pd 0.00189、uia 0/0、Cancel selected_correct；trial2/3 因 `find_new_window` 误选 `MicrosoftWindowsTooltip` 窗口 0 候选失败）；VS Code Settings 0/3（Ctrl+, 确实打开设置页，但搜索框不在 UIA Edit 列表（仅 chat 输入框与 Consolas 字体 Edit），`settings_search_edit_not_found`）

> 日期：2026-12-29（M706 后扩展 round 2；预注册 `M707_PREREG.md`；冻结 M220 7.7k ranker rows=243 variants=972 加载 40.6s + 通用反馈）
> 成本：0 训练/0 采集；live 154.6s；桌面 OK；临时进程/profile 清理（VLC 只 Cancel 未改配置）。

## 1. 结果（`experiments/computer_use/m707_live_suite_round2.py` → `results/computer_use/m707_live_suite_round2.json`）
| 任务 | 成功 | 证据/失败诊断 |
|---|---:|---|
| Firefox about:addons 搜索 | **2/3** | Edit 搜索框 `Search addons.mozilla.org` rect [631,105,300,32]；输入 `ublock` 后 pd 0.069–0.070（UI 响应）；清除后 pd_restore 0.04274/0.04324/0.04312 (<0.05)、nav 不变、removed=0、added=1/1/**4**（动态 chrome 文本 `Open context menu for Temu/VRBO/Expedia`、`Search with Google or enter address`）→ trial3 因 added=4>2 严格判据失败 |
| VLC Preferences 取消 | **1/3** | trial1：对话框标题 `简明偏好设置` class Qt5QWindowIcon，88 候选，cancel 文本 `关闭` rect [1634,316,47,30]，M220 clicked/selected_correct=True，对话框关闭，pd_restore 0.00189，uia 0/0 → 严格恢复成功；trial2/3：`find_new_window` 误选 VLC 子进程的 `MicrosoftWindowsTooltip` 可见窗（class 非 Qt5QWindowIcon、0 候选）→ `cancel_button_not_found`（实现问题） |
| VS Code Settings UI 搜索 | 0/3 | Ctrl+, 打开设置页（uia_edits 找到设置页内 Consolas 字体 Edit [820,877,418,26] 与 chat 输入框），但**设置搜索框不在 UIA Edit 列表**（可能为 ComboBox/webview 控件）→ `settings_search_edit_not_found`；未执行输入/恢复 |
- 结论：三项均未达 ≥2/3；但均为可修复的实现/判据问题：Firefox 动态 chrome 残差（浏览器右键菜单/地址栏项异步出现，页面视觉 pd<0.05 且 nav/removed 均正常）→ 判据可允许 added≤6 并记录动态样本；VLC 对话框选择应按 class=`Qt5QWindowIcon` + 非空标题（排除 tooltip）；VS Code 设置搜索框不在 UIA Edit → 用通用快捷键 Ctrl+F（设置页内聚焦搜索框）或顶部区域点击后输入，用结果文本/UIA 变化验证。
- 诚实边界：partial；不宣称 screenshot-only 通用 GUI 已解或 10¹⁰。

## 2. 下一步（M708，0 训练；live 3 trials/任务；预注册修正）
- 修复后重跑：
  1. **VS Code Settings 搜索**：Ctrl+, 等 2s 打开设置页（记录状态）；`pyautogui.hotkey("ctrl","f")` 聚焦设置搜索框（或点击设置页顶部搜索区），粘贴 `word wrap`，验证 UIA 文本变化/含 wrap 或自动换行/TreeItem 数量变化或 pd>0.01；清除 Ctrl+A Backspace + Esc；Ctrl+W 关闭设置页；稳定化后恢复判据 pd_restore<0.05、removed==0、added<=2。
  2. **Firefox about:addons 搜索**：同 M707；恢复判据 pd_restore<0.05、removed==0、nav 不变、added<=6（记录动态 chrome 残差样本；页面视觉与导航为准）。
  3. **VLC Preferences 取消严格恢复**：启动 VLC；Ctrl+P；等待窗口循环：仅选 class==`Qt5QWindowIcon` 且 hwnd!=main 且标题非空（如 `简明偏好设置`/Preferences/首选项），超时 6s，排除 `MicrosoftWindowsTooltip`；捕获 UIA 候选（~88）→ M.click_text 冻结 ranker 点 `关闭/Cancel` → 验证对话框关闭 + 主窗 pd<0.05、removed==0、added==0/<=2 记录。
- 判据 `708-ok` = ≥2/3 任务 ≥2/3 成功且恢复核对通过；0 训练/0 采集；不触碰 explorer/GIMP/QGIS。

## 3. 变更记录
| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-29 | v1.0 | M707：live suite round 2 **partial 1/3 达标**（Firefox addons 2/3 pd_r 0.043 但第3次动态 chrome 残差4；VLC prefs 1/3 成功严格恢复其余误选 tooltip 窗；VS Code Settings 0/3 搜索框非 UIA Edit；154.6s 0 训练/0 采集；下一步 M708 修复重跑） |
