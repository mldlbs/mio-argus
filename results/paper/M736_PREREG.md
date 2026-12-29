# M736 预注册（SumatraPDF live screenshot-only 通用 client-area 安全护栏复测：掩码 M687 heat grid 到前台 app client 矩形、绝不在 client 外点击；`打开`/`打印` 各 3 trials；0 训练）

> 日期：2026-12-30（M735 SumatraPDF holdout 0/6 OOD：predictions 落底部任务栏/页面，[2362,1426] 两次误点系统托盘打开 Windows 安全中心；事后只读 heat 诊断显示 `打开` GT [18,38] 排第 3、掩码任务栏 y≥1380 后 top in-window 峰 [18,38] 命中 GT [2,26,28,26]；`打印` top in-window [90,34] 不在 GT [30,26,28,26]）
> - `experiments/computer_use/m736_live_screenshot_sumatrapdf_clientguard.py`（0 训练/0 采集；桌面探测失败 abort；冻结 M687 197k 全屏滑窗 raw_max stride 128×96；决策只用截图+冻结模型+前台窗口 client 几何，不用 GT/UIA；仅自己 SumatraPDF 进程/temp PDF 清理；保存截图）：
>   1. **通用 client-area 安全护栏**：启动 SumatraPDF 临时最小 PDF（同 M735；SUMATRA_PDF_FRAME，SW_MAXIMIZE + `M703.ensure_fg`）后，用 `GetClientRect(h)` + `ClientToScreen(h,(0,0))` 求屏幕坐标 client 矩形并内缩 2px；在 M687 滑窗 heat grid 上把所有 cell 中心落在 client 外的格点置 -1e9 后再 argmax（同时记录无掩码 raw argmax 供诊断）；若最终预测不在 client 内 → `error="out_of_client"`、**不点击**、guard 计数+1；否则点击并记录 `pred_in_client=True`。
>   2. 每 trial 其余流程同 M735：离线 UIA GT（`打开 (Ctrl + O)` [2,26,28,26]、`打印 (Ctrl + P)` [30,26,28,26]，角色 {Button,MenuItem}）→点击→等 1.2s→通用反馈（自己 pid 可见新窗或 float32 pd_after>0.01）→Esc→等 0.5s→WM_CLOSE 残留自己 SumatraPDF 新窗→等 0.8s→鼠标中性→等 0.5s→restore 截图→无自己新窗且 float32 pd_restore<0.05；另在点击前后做可见顶层窗口快照，检测并记录任何非自己进程新窗（若出现诱导系统窗仅对该窗口 WM_CLOSE 清理并计入 guard_violations）。
>   3. 严格成功 = pred_in_gt 且 opened_feedback 且 restored；另报 operational/restored/pred_in_client/guard_violations；输出 `m736_sumatrapdf_clientguard.json` + MD；判据 `736-ok` = `打开` ≥2/3 严格成功 **且** guard_violations=0；`打印` 按严格 pred_in_gt 诚实报告（预期仍 OOD 边界）；0 训练/0 采集；不宣称 10¹⁰。

## 1. 边界
- 仅 live 评估（0 训练/0 采集）；仅点击前台 app client 矩形内（绝不任务栏/OS chrome）；仅自己 SumatraPDF 进程/temp PDF；仅关闭自己新窗；不触碰 explorer/GIMP/QGIS。

## 2. 判定
- **736-ok**：`打开` ≥2/3 严格成功且 guard_violations=0 + JSON/MD + check_status_numbers；**partial**：不足/桌面不可用（记录诊断；若 `打开` 也失败则确认 SumatraPDF 零样本边界并停止该路线）。
