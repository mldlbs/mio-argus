# M751 预注册（最小 6 模型路由 v12 稳健重试：路由不变 `帮助`+`直接导出为 PDF`→6 模型 / 其余 21 目标→2 模型；点击后反馈等待加长 LO 2.0s / Sumatra 1.6s / VLC 1.2s；23 目标×3=69 trials；判据 ≥22/23 目标、restored≥68/69、guard 0、nonown 0、infer_median≤1.3s；0 训练）

> 日期：2026-12-30（M750 最小 6 模型路由 partial 21/23 目标、63/69 严格、restored 69/69、infer_median 1.23s≤1.3 达成；唯一失败 Calc `打印` 0/3：pred [198,66] in GT [177,48,33,35] 3/3 但 1.2s 内 pd_after 0.001–0.004 未检出打印弹窗，restored 3/3；本轮系统 2 模型 infer 1.5–1.8s 比 M749 0.98–1.0s 慢 ~1.6× → 判断 LO 点击后 1.2s 反馈等待过短、打印对话框在截图/Esc 后才出现）
> 本轮（2026-12-30 12:39:07 起）距 last_run 2026-12-30T12:37:19 仅 1m48s <20min → 防抖动窗口，仅写预注册+脚本+state prep，不启动 live 评估；M751 执行留待下一轮（≥20min）。
> - `experiments/computer_use/m751_minimal6_routed_suite_v12_guarded.py`（0 训练/0 采集；桌面探测失败 abort；加载 6 冻结 checkpoint 并集 1,184,160 ≤10⁸；路由不变，仅按目标词：`帮助(H) Alt+H`、`直接导出为 PDF` → 6 模型均值（1,184,160）；其余 21 目标 → M687+M698 2 模型均值（394,720）；每模型滑窗 raw_max stride 128×96；统一 client-area 掩码护栏 + 非自己新窗 guard；保留 M749 恢复等待 VLC Esc 0.6s/neutral 1.2s；LO Esc 0.8s/WM_CLOSE 1.2s/neutral 0.8s；Sumatra Esc 0.8s/WM_CLOSE 1.2s/neutral 0.8s；**点击后反馈等待加长**：VLC `1.0→1.2s`、Writer/Calc/Impress/Draw `1.2→2.0s`、SumatraPDF `1.2→1.6s`；记录 `infer_median`；own processes/temp profiles/temp PDF 清理；保存截图）：
>   1. 目标（23 个，各 3 trials=69 trials）：VLC 7、Writer 4、Calc 5、Impress 2、Draw 3、SumatraPDF 2（同 M750）；流程沿用 M750/M749 verified guarded 实现。
>   2. 严格成功 = pred_in_gt 且 opened_feedback 且 restored；输出 `m751_minimal6_routed_suite_v12_guarded.json` + MD scorecard/每目标/每应用/分支/infer 统计；判据 `751-ok` = **≥22/23 目标 ≥2/3 严格成功 且 restored ≥68/69 且 guard_violations=0 且无非自己新窗 且 infer_median ≤1.3s**（预期 22/23 目标、strict 66/69=95.65%、operational 66/69、restored 69/69=100%、infer median ~1.1–1.3s；Calc 打印 2 模型分支 pred GT 3/3 在 2.0s 等待后应检出弹窗反馈并恢复；Sumatra 打印 0/3 严格边界保留但 restored 3/3；若 Calc 打印仍失败则确认 2 模型分支对该目标不稳定并保持 M749 主证据）；0 训练/0 采集；预计 ~25–27min live；10¹⁰ 仍本地不可用/离线 boundary 未测；不宣称 screenshot-only 通用 GUI 已解。

## 1. 边界
- 仅 live 评估（0 训练/0 采集）；仅点击前台 app client 矩形内；仅自己进程/temp profile/temp PDF；仅关闭自己新窗；不触碰 explorer/GIMP/QGIS。

## 2. 判定
- **751-ok**：≥22/23 目标 ≥2/3 严格成功 + restored ≥68/69 + guard_violations=0 + 无非自己新窗 + infer_median ≤1.3s + JSON/MD + check_status_numbers；**partial**：不足/桌面不可用/Calc 打印仍失败（记录逐目标诊断并保持 M749 主证据）。
