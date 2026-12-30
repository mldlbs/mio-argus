# M752 预注册（最小 6 模型路由 v13 环境稳健性重试：基线双截图稳定门 + LO 启动 35→60s + ensure_fg 重试≤3；23 目标×3=69 trials；判据 ≥22/23 目标、restored≥68/69、guard 0、nonown 0、infer_median≤1.3s；0 训练）

> 日期：2026-12-30（M751 路由 v12 partial：22/23 目标达标、infer_median 0.93s≤1.3 达成=3.2× 快于 M749、Calc 打印 3/3 恢复；但 3 个非模型环境瞬态致 strict 63/69/restored 66/69 <68：Writer PDF t1 LO 启动 35s 超时 window_not_found、Impress 打印 t1 ensure_fg 一次失败 window_not_foreground、Impress PDF t3 base 截图含外部 Windows 通知“向日葵远程控制 DESKTOP-H8IDHNV 正在远程桌面 2026/12/30 13:25:46 好的”而 restore 时通知消失致 pd_restore 3.82942 误判）
> 本轮（2026-12-30 13:39:32 起）距 last_run 2026-12-30T13:34:49 仅 4m43s <20min → 防抖动窗口，仅写预注册+脚本+state prep，不启动 live 评估；M752 执行留待下一轮（≥20min）。
> - `experiments/computer_use/m752_minimal6_routed_suite_v13_guarded.py`（0 训练/0 采集；桌面探测失败 abort；加载 6 冻结 checkpoint 并集 1,184,160 ≤10⁸；路由/等待保持 M751：`帮助(H) Alt+H`、`直接导出为 PDF` → 6 模型；其余 21 目标 → M687+M698 2 模型；恢复等待 VLC Esc 0.6/neutral 1.2；LO 0.8/1.2/0.8；Sumatra 0.8/1.2/0.8；点击后等待 VLC 1.2/LO 2.0/Sumatra 1.6s）：
>   1. **基线双截图稳定门**：每 trial 取 base 前调用 `stable_base_screenshot(max_tries=5, interval=0.6)`——鼠标中性 (1280,720) 后连续截两张（间隔 0.6s），若 `pixdiff_f32(cur, prev) <= 0.01` 则采用最新帧为 base 并记录 `base_stability_tries`；否则最多重试 5 次取最新帧，避免外部通知浮窗/瞬变叠加污染 base→restore 比较。
>   2. **LO 启动等待 35→60s**：`wait_hwnd(... SALFRAME, timeout=35)` 改为 timeout=60s，应对慢启动 `window_not_found`；**ensure_fg 重试≤3 次**（每次 0.5s）替代单次调用，记录 `foreground_tries`，应对 `window_not_foreground`。
>   3. 其余协议/护栏不变（client-area 掩码 GetClientRect+ClientToScreen 内缩 2px 后 argmax、非自己新窗快照 guard、VLC run_vlc / Writer/Calc/Impress/Draw run_lo / Sumatra run_sumatra、Impress 主窗 UIA 模板关闭、通用新窗/Qt popup/float32 pd_after>0.01 反馈、Esc+自己新窗 WM_CLOSE、无自己新窗且 pd_restore<0.05、own processes/temp profiles/temp PDF 清理）；每行记录 `ensemble_branch`；计算 `infer_median`。
>   4. 目标（23 个，各 3 trials=69 trials）：VLC 7、Writer 4、Calc 5、Impress 2、Draw 3、SumatraPDF 2；严格成功 = pred_in_gt 且 opened_feedback 且 restored；输出 `m752_minimal6_routed_suite_v13_guarded.json` + MD；判据 `752-ok` = **≥22/23 目标 ≥2/3 严格成功 且 restored ≥68/69 且 guard_violations=0 且无非自己新窗 且 infer_median ≤1.3s**（预期 22/23 目标、strict 66/69=95.65%、operational 66/69、restored 69/69=100%、infer median ~0.9–1.0s；Sumatra 打印 0/3 严格边界保留但 restored 3/3；若第三次尝试仍失败按 §5 换路并保持 M749 主证据）；0 训练/0 采集；预计 ~25–27min live；10¹⁰ 仍本地不可用/离线 boundary 未测；不宣称 screenshot-only 通用 GUI 已解。

## 1. 边界
- 仅 live 评估（0 训练/0 采集）；仅点击前台 app client 矩形内；仅自己进程/temp profile/temp PDF；仅关闭自己新窗；不触碰 explorer/GIMP/QGIS。

## 2. 判定
- **752-ok**：≥22/23 目标 ≥2/3 严格成功 + restored ≥68/69 + guard_violations=0 + 无非自己新窗 + infer_median ≤1.3s + JSON/MD + check_status_numbers；**partial**：不足/桌面不可用/环境瞬态仍失败（记录逐目标诊断；按 §5 第三次失败后换路，保持 M749 主证据）。
