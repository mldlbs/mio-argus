# M708 预注册（M707 修复后 live 重跑：VS Code Settings Ctrl+F 搜索 / Firefox about:addons 动态残差容忍 / VLC Preferences 过滤 Qt5QWindowIcon；0 训练；3 trials/任务）

> 日期：2026-12-29（M707 partial 1/3：Firefox addons 2/3 pd_r 0.043 但动态 chrome 残差 4；VLC prefs 1/3 严格恢复其余误选 tooltip 窗；VS Code Settings 搜索框不在 UIA Edit → 本步修复重跑）
> - `experiments/computer_use/m708_live_suite_round2_fixed.py`（0 训练；冻结 M220 7.7k ranker + 通用 UIA/像素/窗口反馈；桌面探测失败 abort；仅自己进程/temp profile 清理；VLC 只 Cancel 不改配置）：
>   1. **VS Code Settings 搜索**：同 M707 启动/基线稳定化→Ctrl+, 等 2s；主路径 `Ctrl+F` 聚焦设置搜索框→粘贴 `word wrap`→验证 UIA 文本变化/含 wrap 或自动换行/TreeItem 数量变化或 pd>0.01；若无效果回退：UIA 找 `User` TabItem 几何推算搜索框位置（user.x+300, user.y+60）点击→粘贴→再验证；清除（Ctrl+A Backspace + Esc）→Ctrl+W 关闭设置页→稳定化→恢复判据 pd<0.05、removed==0、added<=2（记录样本）。
>   2. **Firefox about:addons 搜索**：同 M707 Edit-only 流程；恢复判据 pd_restore<0.05、removed==0、导航 TabItem 集合不变、**added<=6**（记录动态 chrome 残差样本）。
>   3. **VLC Preferences 取消严格恢复**：Ctrl+P 后等待循环（≤6s）仅选 class==`Qt5QWindowIcon`、hwnd!=main、标题非空（排除 MicrosoftWindowsTooltip）；捕获 UIA（~88）→M.click_text 冻结 ranker 点 `关闭/Cancel`（回退直接点击）→验证对话框关闭 + 主窗 pd<0.05、removed==0、added<=2（记录样本）。
>   4. 判定 `708-ok` = ≥2/3 任务 ≥2/3 成功且恢复核对通过；否则 partial；0 训练/0 采集；不宣称 10¹⁰。

## 1. 边界
- 仅 live 评估（0 训练/0 采集）；仅自己启动进程/临时 profile；VLC 只 Cancel；不 kill explorer.exe；GIMP/QGIS 不触碰。

## 2. 判定
- **708-ok**：≥2/3 任务 ≥2/3 成功+恢复 + JSON/MD + check_status_numbers；**partial**：不足/桌面不可用。
