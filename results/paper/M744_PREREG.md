# M744 预注册（1600×900 同协议 live 本地 Qwen3-VL-8B-Instruct 4-bit NF4 公平基线：6 应用 21 目标×3=63 live trials；复用 M742 live 流程；0 训练/0 采集；blocking-instrument）

> 日期：2026-12-30（M742 live 800×450 Qwen 1/63，M743 static 1600×900 Qwen 6/63、2/21 目标，M740 394,720 参数集成 live strict 60/63、20/21 目标；本步以 1600×900 同协议 live Qwen baseline 同时关闭“分辨率下采样”和“静态 vs live 协议”两项公平性质疑）
> - `experiments/computer_use/m744_qwen3vl8b_live_1600x900.py`（0 训练/0 采集；离线 GPU 加载 Qwen3-VL-8B-Instruct 4-bit NF4 常驻；桌面探测失败 abort；仅自己 VLC/soffice/SumatraPDF 进程、temp profile/PDF 清理；保存截图）：
>   1. 目标（21 个，各 3 trials=63 trials）：与 M740/M742 完全相同（VLC 6、Writer 3、Calc 5、Impress 2、Draw 3、SumatraPDF 2）。
>   2. 流程完全沿用 M742 same-protocol live（M739/M740 VLC/Writer/Calc/Impress/Draw/SumatraPDF guarded flows；临时 profile/PDF；Impress 主窗 UIA 模板关闭；通用新窗/Qt popup/float32 pd_after>0.01 反馈；Esc+自己新窗 WM_CLOSE；恢复校验 pd_restore<0.05；点击前后非自己新窗快照 guard；own processes/temp 清理；client 矩形外预测 `out_of_client_no_click` 拒绝不点击，不计 guard_violation；GT 角色 {Button,MenuItem} 离线判定）；**唯一修改**：Qwen 预测输入从 800×450 改为 **1600×900** bilinear（4× 像素），prompt `Click the '<target>' <role>. The screenshot is 1600x900 pixels. Reply with only the pixel coordinates x,y.`，`max_new_tokens=12, do_sample=False`，坐标缩放 `2560/1600=1.6, 1440/900=1.6`。
>   3. 严格成功 = pred_in_gt 且 opened_feedback 且 restored；输出 `m744_qwen3vl8b_live_1600x900.json` + MD：63 trials strict/operational/restored、out_of_client_refusals、parse_fail、guard_violations、nonown、infer min/med/max、per-target/per-app，与 M740 小集成 live 60/63（20/21 目标、infer 0.76–0.98s）及 M743 静态 1600×900（6/63、2/21 目标）对照；判据 `744-ok` = 工程完成 63 trials + JSON/MD 且 guard_violations=0 且无非自己新窗（预期 Qwen strict ~3–8/63，仍远低于 60/63）；0 训练/0 采集；预计 ~24–28min live；10¹⁰ 仍本地不可用/离线 boundary 未测；不宣称 screenshot-only 通用 GUI 已解。

## 1. 边界
- live 评估 0 训练/0 采集；仅点击前台 app client 矩形内（client 外拒绝不点击）；仅自己进程/temp profile/PDF；仅关闭自己新窗；不触碰 explorer/GIMP/QGIS；Qwen 8B 非 10¹⁰。

## 2. 判定
- **744-ok**：63 trials 完成 + JSON/MD + guard_violations=0 + 无非自己新窗 + check_status_numbers；**partial**：Qwen 加载/OOM/会话异常（记录错误，保留 M742/M743 边界）。
