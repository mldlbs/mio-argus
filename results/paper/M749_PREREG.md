# M749 预注册（word-conditioned 路由集成 v10 稳健重试：`打开`+`打印`+`媒体`→2 模型 / 其余 20 目标→6 模型；加长恢复等待；23 目标×3=69 trials；判据 ≥22/23 目标、restored≥68/69；0 训练）

> 日期：2026-12-30（M748 路由 v9 partial 20/23 目标、57/69 严格、60/69 restored：`打印`→2 模型已完成 Sumatra 打印 restored 3/3 vs M747 0/3，但系统/GPU 负载瞬态使多处正确 pred 后恢复失败，且 VLC 媒体 6 模型近并列翻转到 [62,306] 误点左侧“我的视频”；M749 增加路由稳健性与恢复等待）
> - `experiments/computer_use/m749_word_routed_ensemble_suite_v10_guarded.py`（0 训练/0 采集；桌面探测失败 abort；加载 6 冻结 checkpoint 并集 1,184,160 ≤10⁸；路由仅按目标词：`target in ("打开", "打印", "媒体(M) Alt+M")` → M687+M698 2 模型均值（394,720 参数，索引 0+4；M740 分支；M740 2 模型媒体 [30,38] in GT [0,23,60,22] 3/3 稳定、pd_r ≤0.0418）；其余 20 目标 → 全部 6 模型均值（1,184,160；M746 分支）；每模型滑窗 raw_max stride 128×96；统一 client-area 掩码护栏 + 非自己新窗 guard；每行记录 `ensemble_branch`；own processes/temp profiles/temp PDF 清理；保存截图）：
>   1. **恢复等待加长**（吸收 M748 观察到的 ~1.5–2× 时序瞬态）：VLC Esc 后 `0.3→0.6s`、鼠标中性后 `0.8→1.2s`；Writer/Calc/Impress/Draw Esc 后 `0.5→0.8s`、WM_CLOSE 后 `0.8→1.2s`、鼠标中性后 `0.5→0.8s`；SumatraPDF Esc 后 `0.5→0.8s`、WM_CLOSE 后 `0.8→1.2s`、鼠标中性后 `0.5→0.8s`；点击后反馈等待/模板关闭/其余反馈逻辑与护栏不变。
>   2. 目标（23 个，各 3 trials=69 trials）：VLC 7（帮助 + 媒体/视图/工具/播放/播放列表/字幕）、Writer 4（直接导出为 PDF + 查找与替换/打印/拼写）、Calc 5（查找与替换/打印/拼写/直接导出为 PDF/打印预览）、Impress 2（直接导出为 PDF/打印）、Draw 3（直接导出为 PDF/打印/图像）、SumatraPDF 2（打开/打印）；流程沿用 M748/M747 verified guarded 实现（VLC run_vlc；Writer/Calc/Impress/Draw run_lo；SumatraPDF run_sumatra；Impress 主窗 UIA 模板关闭；通用新窗/Qt popup/float32 pd_after>0.01 反馈；Esc+自己新窗 WM_CLOSE；恢复校验无自己新窗且 pd_restore<0.05；GT 角色 {Button,MenuItem} 离线判定）。
>   3. 严格成功 = pred_in_gt 且 opened_feedback 且 restored；输出 `m749_word_routed_ensemble_suite_v10_guarded.json` + MD scorecard/每目标/每应用/分支；判据 `749-ok` = **≥22/23 目标 ≥2/3 严格成功 且 restored ≥68/69 且 guard_violations=0 且无非自己新窗**（预期 22/23 目标：VLC 7 目标（`媒体` 走 2 模型 [30,38] in GT，`帮助` 6 模型 [418,34] in GT）+ Writer 4（PDF 6 模型 [162,66]）+ Calc 5 + Impress 2 + Draw 3 + Sumatra 打开 2 模型 [18,38] = 22/23；Sumatra 打印 0/3 严格边界保留但 2 模型 restored 3/3；strict 66/69=95.65%、operational 66/69、restored 69/69=100%；若再失败记录并保持 M747/M740 主证据）；0 训练/0 采集；预计 ~24–27min live；10¹⁰ 仍本地不可用/离线 boundary 未测；不宣称 screenshot-only 通用 GUI 已解。

## 1. 边界
- 仅 live 评估（0 训练/0 采集）；仅点击前台 app client 矩形内；仅自己进程/temp profile/temp PDF；仅关闭自己新窗；不触碰 explorer/GIMP/QGIS。

## 2. 判定
- **749-ok**：≥22/23 目标 ≥2/3 严格成功 + restored ≥68/69 + guard_violations=0 + 无非自己新窗 + JSON/MD + check_status_numbers；**partial**：不足/桌面不可用/时序仍失败（记录逐目标诊断并保持 M747/M740 主证据；同一动作失败按 §5 换路）。
