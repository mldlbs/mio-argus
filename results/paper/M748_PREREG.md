# M748 预注册（word-conditioned 路由集成 v9：`打开`+`打印`→M687+M698 2 模型 / 其余 21 目标→6 模型；23 目标×3=69 trials；目标 restored 69/69=100%；0 训练）

> 日期：2026-12-30（M747 路由 v8 22/23 目标 66/69 严格 95.65%、operational 66/69、guard 0、restored 66/69：唯一失败 SumatraPDF 打印 0/3 由 6 模型分支 pred [362,22] 错点击且未恢复；M740 2 模型分支下所有应用 `打印` 目标均 3/3 严格且 Sumatra 打印 pred [630,50] pd_after 0.0091–0.0095 <0.01 无副作用、restored 3/3）
> 本轮（2026-12-30 09:38:53 起）距 last_run 2026-12-30T09:33:00 仅 5m53s <20min → 防抖动窗口，仅写预注册+脚本+state prep，不启动 live 评估；M748 执行留待下一轮（≥20min）。
> - `experiments/computer_use/m748_word_routed_ensemble_suite_v9_guarded.py`（0 训练/0 采集；桌面探测失败 abort；加载 6 冻结 checkpoint 并集 1,184,160 ≤10⁸；路由仅按目标词：`target in ("打开", "打印")` → M687+M698 2 模型均值（394,720 参数，索引 0+4；M740 分支）；其余 21 目标 → 全部 6 模型均值（1,184,160；M746 分支）；每模型滑窗 raw_max stride 128×96；统一 client-area 掩码护栏 GetClientRect+ClientToScreen 内缩 2px 掩码后 argmax；仅 client 内点击；每行记录 `ensemble_branch`；non-own 窗口快照 guard；own processes/temp profiles/temp PDF 清理；保存截图）：
>   1. 目标（23 个，各 3 trials=69 trials）：VLC 7（帮助 + 媒体/视图/工具/播放/播放列表/字幕）、Writer 4（直接导出为 PDF + 查找与替换/打印/拼写）、Calc 5（查找与替换/打印/拼写/直接导出为 PDF/打印预览）、Impress 2（直接导出为 PDF/打印）、Draw 3（直接导出为 PDF/打印/图像）、SumatraPDF 2（打开/打印）。
>   2. 流程沿用 M747/M740 verified guarded 实现（VLC run_vlc；Writer/Calc/Impress/Draw run_lo；SumatraPDF run_sumatra；Impress 模板关闭；通用新窗/Qt popup/float32 pd_after>0.01 反馈；Esc+自己新窗 WM_CLOSE；无自己新窗且 pd_restore<0.05；GT 角色 {Button,MenuItem} 离线判定）。
>   3. 严格成功 = pred_in_gt 且 opened_feedback 且 restored；输出 `m748_word_routed_ensemble_suite_v9_guarded.json` + MD scorecard/每目标/每应用/分支统计；判据 `748-ok` = **≥22/23 目标 ≥2/3 严格成功 且 restored ≥68/69 且 guard_violations=0 且无非自己新窗**（预期 22/23 目标、strict 66/69=95.65%、operational 66/69、**restored 69/69=100%**；Sumatra 打印 0/3 严格边界保留但 2 模型分支 pred [630,50] 无副作用 restored 3/3；所有应用其它 `打印` 目标 2 模型分支在 M740 已 3/3 严格；若 2 模型打印分支出现回归如实记录并保持 M747/M740 主证据）；0 训练/0 采集；预计 ~22–24min live；不宣称 screenshot-only 通用 GUI 已解或 10¹⁰ 已测。

## 1. 边界
- 仅 live 评估（0 训练/0 采集）；仅点击前台 app client 矩形内；仅自己进程/temp profile/temp PDF；仅关闭自己新窗；不触碰 explorer/GIMP/QGIS。

## 2. 判定
- **748-ok**：≥22/23 目标 ≥2/3 严格成功 + restored ≥68/69 + guard_violations=0 + 无非自己新窗 + JSON/MD + check_status_numbers；**partial**：不足/桌面不可用/打印分支回归（记录逐目标诊断并保持 M747/M740 主证据）。
