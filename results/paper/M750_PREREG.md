# M750 预注册（最小 6 模型路由 v11：仅 VLC `帮助` + Writer `直接导出为 PDF`→6 模型 / 其余 21 目标→2 模型；23 目标×3=69 trials；效率优化判据 infer_median≤1.3s；0 训练）

> 日期：2026-12-30（M749 路由 v10 749-ok 22/23 目标、66/69 严格=95.65%、restored 69/69=100%、guard 0、restore failures 0，但 20 目标走 6 模型分支致 infer median 2.95s；M740 2 模型 M687+M698 已通过除 VLC 帮助/Writer PDF/Sumatra 打印外的所有目标（含 Draw 图像、Sumatra 打开、全部打印 restored 3/3），6 模型只需服务 M746 修复的两目标）
> 本轮（2026-12-30 11:38:58 起）距 last_run 2026-12-30T11:37:23 仅 1m35s <20min → 防抖动窗口，仅写预注册+脚本+state prep，不启动 live 评估；M750 执行留待下一轮（≥20min）。
> - `experiments/computer_use/m750_minimal6_routed_suite_v11_guarded.py`（0 训练/0 采集；桌面探测失败 abort；加载 6 冻结 checkpoint 并集 1,184,160 ≤10⁸；路由仅按目标词：`target in ("帮助(H) Alt+H", "直接导出为 PDF")` → 6 模型均值（1,184,160；M746 分支）；其余 21 目标 → M687+M698 2 模型均值（394,720 参数，索引 0+4；M740 分支）；每模型滑窗 raw_max stride 128×96；统一 client-area 掩码护栏 + 非自己新窗 guard；保留 M749 加长恢复等待（VLC Esc 0.6s/neutral 1.2s；LO 0.8/1.2/0.8；Sumatra 0.8/1.2/0.8）；每行记录 `ensemble_branch`；own processes/temp profiles/temp PDF 清理；保存截图；计算并记录 `infer_median`）：
>   1. 目标（23 个，各 3 trials=69 trials）：VLC 7（帮助 + 媒体/视图/工具/播放/播放列表/字幕）、Writer 4（直接导出为 PDF + 查找与替换/打印/拼写）、Calc 5（查找与替换/打印/拼写/直接导出为 PDF/打印预览）、Impress 2（直接导出为 PDF/打印）、Draw 3（直接导出为 PDF/打印/图像）、SumatraPDF 2（打开/打印）；流程沿用 M749/M747 verified guarded 实现（VLC run_vlc；Writer/Calc/Impress/Draw run_lo；SumatraPDF run_sumatra；Impress 主窗 UIA 模板关闭；通用新窗/Qt popup/float32 pd_after>0.01 反馈；Esc+自己新窗 WM_CLOSE；恢复校验无自己新窗且 pd_restore<0.05；GT 角色 {Button,MenuItem} 离线判定）。
>   2. 严格成功 = pred_in_gt 且 opened_feedback 且 restored；输出 `m750_minimal6_routed_suite_v11_guarded.json` + MD scorecard/每目标/每应用/分支/infer 统计；判据 `750-ok` = **≥22/23 目标 ≥2/3 严格成功 且 restored ≥68/69 且 guard_violations=0 且无非自己新窗 且 infer_median ≤1.3s**（预期 22/23 目标、strict 66/69=95.65%、operational 66/69、restored 69/69=100%，63/69 trials 走 2 模型分支 infer median ~0.9–1.0s 较 M749 2.95s 约 3× 快；Sumatra 打印 0/3 严格边界保留但 2 模型 restored 3/3；若 2 模型分支出现回归或 infer_median>1.3s 如实记录并保持 M749/M747 主证据）；0 训练/0 采集；预计 ~21–23min live；10¹⁰ 仍本地不可用/离线 boundary 未测；不宣称 screenshot-only 通用 GUI 已解。

## 1. 边界
- 仅 live 评估（0 训练/0 采集）；仅点击前台 app client 矩形内；仅自己进程/temp profile/temp PDF；仅关闭自己新窗；不触碰 explorer/GIMP/QGIS。

## 2. 判定
- **750-ok**：≥22/23 目标 ≥2/3 严格成功 + restored ≥68/69 + guard_violations=0 + 无非自己新窗 + infer_median ≤1.3s + JSON/MD + check_status_numbers；**partial**：不足/桌面不可用/2 模型回归/时延未达（记录逐目标诊断并保持 M749/M747 主证据）。
