# M735 预注册（第六应用 SumatraPDF live screenshot-only 闭环：M687 显式 holdout 应用、非 LO 家族 C++ PDF 阅读器；`打开`/`打印` 各 3 trials；冻结 M687 197k 全屏滑窗 + 通用窗口/float32 像素反馈 + Esc/WM_CLOSE；0 训练）

> 日期：2026-12-30（M734 五应用统一套件 18 目标 54/54 严格，但除 VLC 外均为 LO 家族；M687 HOLDOUT_APPS={sumatrapdf, explorer, obsidian, freecad}，SumatraPDF 被排除于训练集/词表构建 → 真正 held-out 应用；M696 SumatraPDF main UIA 候选 `打开 (Ctrl + O)` [2,26,28,26] Button 与 `打印 (Ctrl + P)` [30,26,28,26] Button 归一化后命中旧 vocab80 `打开`/`打印`，工具栏 x 偏移 [2]/[30] 与 LO/VLC 完全不同）
> 本轮（2026-12-30 00:08:53 起）距 last_run 2026-12-29T23:59:04 仅 9m49s <20min → 防抖动窗口，仅写预注册+脚本+状态预算跨日 rollover，不启动 live 评估；M735 执行留待下一轮（≥20min）。
> - `experiments/computer_use/m735_live_screenshot_sumatrapdf_holdout.py`（0 训练/0 采集；桌面探测失败 abort；冻结 M687 197k 全屏滑窗 raw_max stride 128×96；决策不用 UIA；仅自己 SumatraPDF 进程/临时 PDF 清理；保存截图）：
>   1. 目标 = **`打开`**（GT [2,26,28,26] Button，UIA 原文 `打开 (Ctrl + O)`）、**`打印`**（GT [30,26,28,26] Button，UIA 原文 `打印 (Ctrl + P)`），各 3 trials（6 trials）。
>   2. 每 trial：在 `m735_scratch/` 写最小临时 PDF（`M.minimal_pdf`）→`subprocess.Popen([SumatraPDF, pdf])`→等 `SUMATRA_PDF_FRAME` 20s（fallback 自己 pid 窗口标题含 sumatra/m735）→SW_MAXIMIZE→`M703.ensure_fg(h)`→等 1.2s→鼠标中性 (1280,720)→真实 2560×1440 截图→离线 UIA GT（角色 {Button,MenuItem}）→冻结 M687 滑窗预测→点击→等 1.2s→通用反馈：自己 pid 可见新窗（非主窗非 tooltip）或 float32 pd_after>0.01→Esc→等 0.5s→残留自己 SumatraPDF 新窗 WM_CLOSE→等 0.8s→鼠标中性→等 0.5s→抓 restore 截图→无新窗且 float32 pd_restore<0.05；finally `M.kill_tree(proc.pid)` + 删除临时 PDF + 鼠标中性/Esc。
>   3. 严格成功 = pred_in_gt 且 opened_feedback 且 restored；另报 operational_complete；输出 `m735_sumatrapdf_live_screenshot_holdout.json` + MD；判据 `735-ok` = 2/2 目标 ≥2/3 严格成功（若对话框恢复失败记录边界）；0 训练/0 采集；不宣称 screenshot-only 通用 GUI 已解或 10¹⁰。

## 1. 边界
- 仅 live 评估（0 训练/0 采集）；仅自己 SumatraPDF 进程/临时 PDF；仅关闭自己新窗；不触碰 explorer/GIMP/QGIS。

## 2. 判定
- **735-ok**：2/2 目标 ≥2/3 严格成功 + JSON/MD + check_status_numbers；**partial**：不足/桌面不可用（记录逐目标诊断）。
