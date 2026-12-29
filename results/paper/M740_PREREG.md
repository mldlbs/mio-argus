# M740 预注册（M687+M698 双 197k 平均 logits 集成策略 guarded live screenshot-only 套件 v6：6 应用 21 目标×3=63 trials 单次会话；394,720 参数 ≤10⁸；0 训练）

> 日期：2026-12-30（M737 M687 套件 19/20 目标 57/60 严格但 Draw 图像 0/3；M739 M698 套件 19/21 目标 57/63 严格修复 Draw 图像 3/3 但 Calc 打印预览 0/3 回归；只读离线诊断显示 M687+M698 平均 logits 热图 + client 掩码在分歧目标上分别命中 GT：Calc 打印预览 [230,66] in [210,48,33,35]、Draw 图像 [662,66] in [646,48,33,35]）
> 本轮（2026-12-30 03:38:58 起）距 last_run 2026-12-30T03:30:34 仅 8m24s <20min → 防抖动窗口，仅写预注册+脚本+state prep，不启动 live 评估；M740 执行留待下一轮（≥20min）。
> - `experiments/computer_use/m740_ensemble_full_suite_v6_guarded.py`（0 训练/0 采集；桌面探测失败 abort；**冻结 M687 + M698 两 checkpoint**（各 197,360 params，合计 394,720 ≤10⁸；old vocab80 顺序 assert 相同）；决策只用截图+两模型滑窗 logits+前台窗口 client 几何，不用 GT/UIA（Impress 模板关闭除外）；仅自己 VLC/soffice/SumatraPDF 进程、temp profile/PDF 清理；保存截图）：
>   1. 目标（21 个，各 3 trials=63 trials）：同 M739——VLC 6（媒体/视图/工具/播放/播放列表/字幕）、Writer 3（查找与替换/打印/拼写）、Calc 5（查找与替换/打印/拼写/直接导出为 PDF/打印预览）、Impress 2（直接导出为 PDF/打印）、Draw 3（直接导出为 PDF/打印/图像）、SumatraPDF 2（打开/打印）。
>   2. **集成预测**：对每个滑窗位置两模型分别前向取目标词 logit 热图（raw_max stride 128×96），像素级热图取平均 `0.5*heat_M687+0.5*heat_M698`；再用统一 **client-area 掩码护栏**（GetClientRect+ClientToScreen 内缩 2px，掩码外格点 -1e9）后 argmax（记录 raw 无掩码 xy 与 pred_in_client）；仅 client 内点击，pred 在 client 外不点击记 out_of_client/guard_violation；点击前后可见顶层窗口快照检测非自己新窗记 nonown_new_windows/guard_violation（若诱导系统安全窗仅对该单窗 WM_CLOSE 清理并记录）。
>   3. 其余流程完全沿用 M739（VLC run_vlc / Writer/Calc/Impress/Draw run_lo / Sumatra run_sumatra；通用新窗/Qt popup/float32 像素反馈 + Esc/WM_CLOSE + 无自己新窗且 pd_restore<0.05；own processes/temp profiles/temp PDFs 清理；GT 角色 {Button,MenuItem} 离线）。严格成功 = pred_in_gt 且 opened_feedback 且 restored；输出 `m740_ensemble_full_suite_v6_guarded.json` + MD；判据 `740-ok` = **≥20/21 目标 ≥2/3 严格成功 且 guard_violations=0 且无非自己新窗事件**（预期 20/21 目标：M687 Calc 打印预览 3/3 + M698 Draw 图像 3/3 同时保留，其余 18 目标保持 → strict 60/63、operational 60/63、restored 63/63；SumatraPDF 打印 0/3 边界如实计入；若集成回归如实记录并保持 M687/M737 为主证据）；0 训练/0 采集；预计 ~19–21min live；不宣称 screenshot-only 通用 GUI 已解或 10¹⁰。

## 1. 边界
- 仅 live 评估（0 训练/0 采集）；仅点击前台 app client 矩形内（绝不任务栏/OS chrome）；仅自己进程/temp profile/temp PDF；仅关闭自己新窗；不触碰 explorer/GIMP/QGIS。

## 2. 判定
- **740-ok**：≥20/21 目标 ≥2/3 严格成功 + guard_violations=0 + 无非自己新窗 + JSON/MD + check_status_numbers；**partial**：不足/桌面不可用/集成回归 >1 目标（记录逐目标诊断并保持 M687/M737 为主证据）。
