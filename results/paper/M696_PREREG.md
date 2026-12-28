# M696 预注册（真实应用数据扩展 round 4 采集会话：新应用 VS Code / Firefox / Obsidian + LibreOffice Impress/Draw + NPP Replace / VLC Preferences / Sumatra 更多状态；0 训练）

> 日期：2026-12-29（M687 最佳 12.61% holdout，M688/689/690/693/694/695 全部负结果 → 瓶颈为真实标注数据与应用/状态多样性：77 截图、train 仅 4 应用、holdout 仅 SumatraPDF 111 标注；本步按 §5 换路收集**更多真实应用/状态**）
> - 本轮为防抖动窗口内准备：预注册 + 脚本编写/编译，**不执行采集**；采集留待下一轮（last_run ≥20min）。
> - `experiments/computer_use/m696_real_collection_round4.py`（采集会话，0 训练）：
>   1. 开场桌面探测 `pyautogui.screenshot()`；失败则 abort（写 status=desktop_unavailable，不启动任何 app）。
>   2. 仅操控本脚本启动的进程/窗口；截图 2560×1440 全屏 + 该应用窗口 UIA 控件文本/矩形（enabled、rect≥4px 且屏内、去重），只读/临时内容；临时 profile/scratch 放 `artifacts/computer_use/m5v/noncanvas_ground/m696_screens` 与 `m696_scratch`；结束时仅终止自己启动的 PID（`M.kill_tree` / Firefox 新 PID 差集 / temp-profile marker），清理临时目录，绝不 kill explorer.exe，不触碰 GIMP/QGIS。
>   3. 采集目标（每项 try/except 独立，失败不阻断；同一新应用 UIA=0 只试 1 次记录失败）：
>      - **VS Code**（新应用，Electron UIA）：临时 `--user-data-dir` + scratch 文本文件；main、命令面板（Ctrl+Shift+P）、Settings UI（Ctrl+,）、Save As 原生 #32770 对话框（Ctrl+Shift+S→Cancel）。
>      - **Firefox**（新应用，临时 profile + user.js 禁欢迎/遥测）：about:preferences 页面、应用菜单（Alt+F/按钮）、about:addons 页面（Ctrl+L）。
>      - **Obsidian**（既有 holdout 应用，`--force-renderer-accessibility` + 临时 user-data-dir）：main（若 UIA=0 记录并停止）。
>      - **LibreOffice Impress / Draw**（新应用状态）：临时 UserInstallation，main + File→属性对话框 + Insert 菜单打开态。
>      - **Notepad++**：main + Replace 对话框（Ctrl+H）+ Settings→Preferences 对话框。
>      - **VLC**：main + Preferences 对话框（Ctrl+P）。
>      - **SumatraPDF**（holdout 现有应用）：main + Find bar（Ctrl+F）+ Go to page（Ctrl+G）。
>   4. 输出 `results/computer_use/m696_real_dataset.json`：screens（app/state/screenshot/annotations）、stats（截图/标注按 app）、matched 统计（按当前 M687 checkpoint 词表 vocab80 的匹配标注数，holdout vs 候选 train 应用分别统计）、耗时；不合并训练、不修改 M687 模型。
> - **判定**：`696-capture-ok` = 桌面探测通过 + 至少 2 个应用/状态采集到截图与 UIA 标注 + JSON/MD + 清理核对；`partial` = 部分完成/桌面不可用；0 训练；不宣称 10¹⁰。

## 1. 边界
- 只采集（0 训练）；仅自己启动进程；不捕获其他用户窗口/秘密；清理临时 profile；不触碰 GIMP/QGIS；不宣称 screenshot-only 通用 GUI 已解或 10¹⁰。

## 2. 判定
- **696-capture-ok**：≥2 应用采集成功 + JSON/MD + 清理备注 + check_status_numbers；**partial**：桌面不可用或不足。
