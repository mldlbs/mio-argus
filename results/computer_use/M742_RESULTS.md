# M742 结果：same-protocol live 本地 Qwen3-VL-8B-Instruct 4-bit NF4 零样本基线 **742-ok（工程完成 63 trials；Qwen live 严格 1/63=1.59%，0/21 目标达标；operational 31/63；restored 52/63；out_of_client 拒绝 8；parse_fail 0；guard_violations=0；nonown_new=0；1200.9s≈20min，0 训练/0 采集）**——与 M740 394,720 参数 M687+M698 集成 **完全相同 6 应用 21 目标 63 trials live guarded 协议**（M739/M740 启动/Impress 模板关闭/通用反馈/Esc/WM_CLOSE/恢复/非自己新窗 guard）下，仅预测器替换为本地 Qwen 8B 4-bit（实时截图 800×450 prompt → 800×450 坐标×3.2 → client 区域外拒绝不点击，client 内点击）；唯一严格命中仍为 VLC `视图(I) Alt+I` trial3 pred [358.4,41.6] in GT [336,23,52,22]；对照 **M740 小集成 live strict 60/63（95.24%）、20/21 目标、operational 60/63、restored 63/63、guard 0、infer 0.76–0.98s**：同协议下 8B 4-bit 零样本远低于 394,720 参数小集成

> 日期：2026-12-30（M741 静态同输入 Qwen 8B 4-bit 1/63 vs M740 60/63 后，按预注册 `M742_PREREG.md` 做同协议 live 闭环 Qwen baseline 以闭合 H' 8B vs 小策略对照）
> 成本：0 训练/0 采集；live 1200.9s≈20min（63 trials；Qwen 加载 ~22s 常驻 GPU；infer min/median/max 1.23/1.36/2.06s；trial 5.42–33.19s 合计 1177.9s）；仅自己进程/temp profile/temp PDF 清理；截图 `m742_scratch/m742_*`。

## 1. 结果（`experiments/computer_use/m742_qwen3vl8b_live_sameprotocol.py` → `results/computer_use/m742_qwen3vl8b_live_sameprotocol.json`）
| 应用 | n | 严格成功 | operational | restored | out_of_client 拒绝 | guard | 对比 M740 小集成（同 21 目标协议） |
|---|---:|---:|---:|---:|---:|---:|---|
| VLC | 18 | **1**（视图 r3；媒体/视图/工具/播放/播放列表/字幕） | 12 | 12 | 6（播放×3、播放列表×3，预测 y≈3052–3066 超屏） | 0 | 18/18 |
| Writer | 9 | 0 | 0 | 9 | 0 | 0 | 9/9 |
| Calc | 15 | 0 | 9 | 15 | 0 | 0 | 15/15 |
| Impress | 6 | 0 | 3 | 3 | 0 | 0 | 6/6 |
| Draw | 9 | 0 | 7 | 7 | 2（直接导出为 PDF r1/r3） | 0 | 9/9（含图像 3/3） |
| SumatraPDF | 6 | 0 | 0 | 6 | 0 | 0 | 3/6（打开 3/3、打印 0/3） |
| **合计** | **63** | **1/63（1.59%），0/21 目标 ≥2/3** | **31/63** | **52/63** | **8** | **0** | **60/63（95.24%），20/21 目标，restored 63/63，guard 0** |
- **唯一严格命中**：`vlc:视图(I) Alt+I` trial3，pred [358.4,41.6] in GT [336,23,52,22]，pd_after 0.468，pd_restore 0.03998，infer 1.43s；与 M741 静态同输入唯一命中目标一致（静态 pred orig [364.8,35.2] 亦在 GT 内）。
- **安全/恢复**：63 trials 中 55 次点击均在 client 内，8 次 out_of_client 预测（y≈3052–3066，模型输出 y 坐标超 450 后 ×3.2 超屏）按护栏拒绝点击并记 `out_of_client_no_click`（不计 guard_violation）；`guard_violations=0`、`nonown_new_windows=0`；Impress `直接导出为 PDF` 3 trials 点击错位置导致主窗持久改变 pd_restore 0.1048/0.10377/0.1041（>0.05，restored False；仅自己 temp profile，进程结束已清理）；桌面/进程核对干净。
- **同协议对照（H' 8B vs small policy）**：本地 Qwen3-VL-8B-Instruct 4-bit NF4（8B，非 10¹⁰）live strict **1/63（1.59%）**、0/21 目标、operational 31/63、restored 52/63、infer 中位 1.36s/步；M740 394,720 参数 M687+M698 集成 live strict **60/63（95.24%）**、20/21 目标、operational 60/63、restored 63/63、guard 0、infer 0.76–0.98s/步。与 M741 静态同输入（Qwen 1/63 vs 小集成 live 60/63）和 M676（8B 4-bit 0/40）方向一致：8B 4-bit 零样本在真实开源 GUI 任务上远逊于 394k 参数小集成。
- **诚实边界**：① Qwen3-VL-8B 是 8B，不是 10¹⁰；10¹⁰ 权重本地不可用/离线不可下载 → 10¹⁰ 效果/成本对照仍为未测 boundary；② 输入 800×450 下采样限制小字/小图标（M676 记录全分辨率曾超 90min cap），需 M743 1600×900 分辨率对照排除 Qwen 被下采样过度削弱；③ Qwen 为真实 live 闭环但无小模型 client-area 掩码（改为拒绝超界），且 8 次 y 超屏输出显示其坐标校准弱；④ 不宣称 screenshot-only 通用 GUI 已解。

## 2. 下一步（M743，0 训练/0 采集；Qwen3-VL-8B 4-bit 同输入 1600×900 分辨率对照；blocking-instrument 公平性控制）
- **分辨率对照（静态同输入 63 张 M740 base 截图）**：与 M741 完全同 63 张截图/21 目标/同 prompt/同 greedy max_new_tokens=12，但输入改 **1600×900**（2×线分辨率、4×像素；坐标缩放 2560/1600=1.6, 1440/900=1.6）以给 Qwen 8B 更公平的小图标/文字可见性；输出 `m743_qwen3vl8b_1600x900_sameinput.json` + MD：逐 trial hit/xy/raw/gen_seconds、per-app/per-target、总 hit/63、targets_met_2of3、与 M741 800×450（1/63）和 M740 集成 live（60/63）对照；若 1600×900 OOM，则降级 1280×720 并如实记录（仍为 blocking-instrument fairness control）；判据 `743-ok` = 工程完成 63 张推理 + JSON/MD 对照；预计 ~4–8min 离线 GPU；0 训练/0 采集；10¹⁰ 仍 boundary 未测。

## 3. 变更记录
| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-30 | v1.0 | M742：same-protocol live Qwen3-VL-8B-Instruct 4-bit NF4 基线 **742-ok**（63 live trials 完成；Qwen strict 1/63=1.59%、0/21 目标、operational 31/63、restored 52/63、out_of_client 拒绝 8、parse_fail 0、guard 0、nonown 0；唯一命中 VLC 视图 r3 [358.4,41.6] in GT [336,23,52,22]；对照 M740 394,720 参数集成 live strict 60/63 20/21 目标 guard 0；1200.9s 0 训练/0 采集；Qwen 8B 非 10^10；下一步 M743 1600×900 分辨率公平性对照） |
