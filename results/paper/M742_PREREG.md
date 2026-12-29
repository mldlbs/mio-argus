# M742 预注册（same-protocol live 本地 Qwen3-VL-8B-Instruct 4-bit NF4 零样本基线：6 应用 21 目标×3=63 live trials；同 M740 启动/反馈/恢复/安全护栏；0 训练/0 采集；blocking-instrument）

> 日期：2026-12-30（M741 same-input 静态对照 Qwen 8B 4-bit 1/63 vs M740 394,720 参数集成 live strict 60/63，但协议不同（Qwen 静态单步）；本步做同协议 live 闭环 Qwen baseline 以闭合 H' 8B vs small policy 对照）
> - `experiments/computer_use/m742_qwen3vl8b_live_sameprotocol.py`（0 训练/0 采集；离线 GPU 推理；桌面探测失败 abort；启动时从本地 HF 缓存加载 Qwen3-VL-8B-Instruct 4-bit NF4（`device_map='cuda'`，一次加载全程常驻）；仅自己 VLC/soffice/SumatraPDF 进程、temp profile/PDF 清理；保存截图）：
>   1. 目标（21 个，各 3 trials=63 trials）：与 M740 完全相同——VLC 6（媒体/视图/工具/播放/播放列表/字幕）、Writer 3（查找与替换/打印/拼写）、Calc 5（查找与替换/打印/拼写/直接导出为 PDF/打印预览）、Impress 2（直接导出为 PDF/打印）、Draw 3（直接导出为 PDF/打印/图像）、SumatraPDF 2（打开/打印）。
>   2. 流程完全沿用 M739/M740 已验证 guarded 实现（VLC run_vlc、Writer/Calc/Impress/Draw run_lo、SumatraPDF run_sumatra；临时 profile/PDF、Impress 主窗 UIA 模板关闭、通用新窗/Qt popup/float32 pd_after>0.01 反馈、Esc + 自己新窗 WM_CLOSE、恢复校验 pd_restore<0.05、点击前后可见顶层窗口快照检测非自己新窗 guard、own processes/temp 清理；GT 角色 {Button,MenuItem} 仅离线判定）；**唯一替换**：每 trial 初始截图由 `qwen_predict` 决策——取实时 2560×1440 截图转 PIL resize 800×450 bilinear，prompt `Click the '<target>' <role>. The screenshot is 800x450 pixels. Reply with only the pixel coordinates x,y.`（role 用离线任务角色 button/menuitem），`max_new_tokens=12, do_sample=False`，解析前两整数并 ×3.2 回缩到 2560×1440 得 xy_orig；记录 raw/xy/infer_seconds/parse_fail。
>   3. **安全护栏（同精神，拒绝而非掩码）**：求前台窗口 client 矩形（GetClientRect+ClientToScreen 内缩 2px）；若 Qwen xy_orig 不在 client 内或 parse 失败 → `error="out_of_client_no_click"`、`out_of_client_refused=True`、**不点击**（不计 guard_violation）；仅 pred_in_client=True 时点击；点击前后非自己新窗快照，若出现诱导系统窗仅对该单窗 WM_CLOSE 清理并记 guard_violation/nonown_new_windows；pred_in_client 与 Qwen info 写入每 trial 行。
>   4. 严格成功 = pred_in_gt 且 opened_feedback 且 restored（拒绝点击/parse fail 行 strict=False）；另报 operational/restored/out_of_client_refusals/parse_fail/guard_violations/nonown；输出 `m742_qwen3vl8b_live_sameprotocol.json` + MD；判据 `742-ok` = 工程完成 63 trials + JSON/MD 且 guard_violations=0 且无非自己新窗（预期 Qwen strict 很低 ~0–3/63；对照 M740 394,720 参数集成 live strict 60/63、20/21 目标）；0 训练/0 采集；预计 ~21–24min live；10¹⁰ 仍本地不可用/离线 boundary 未测；不宣称 screenshot-only 通用 GUI 已解。

## 1. 边界
- live 评估 0 训练/0 采集；仅点击前台 app client 矩形内（client 外拒绝不点击）；仅自己进程/temp profile/PDF；仅关闭自己新窗；不触碰 explorer/GIMP/QGIS；Qwen 为 8B 非 10¹⁰。

## 2. 判定
- **742-ok**：63 trials 完成 + JSON/MD + guard_violations=0 + 无非自己新窗 + check_status_numbers；**partial**：Qwen 加载/OOM 失败或会话异常（记录错误，保留 M741 静态 1/63 与 M667/M676 边界）。
