# M744 结果：1600×900 同协议 live 本地 Qwen3-VL-8B-Instruct 4-bit NF4 公平基线 **744-ok（63 trials 完成；Qwen live 严格 6/63=9.52%，2/21 目标达标；operational 58/63；restored 61/63；refusals 0；parse_fail 0；guard_violations=0；nonown_new=0；1358.8s≈22.6min，0 训练/0 采集）**——与 M740 394,720 参数 M687+M698 集成相同的 6 应用 21 目标 63 live guarded 协议，Qwen 输入 1600×900（4×像素）、坐标×1.6：命中与静态 M743 完全一致（6/63、VLC `媒体(M) Alt+M` 3/3 [17.6,35.2] in GT [0,23,60,22]；SumatraPDF `打开` 3/3 [19.2,38.4–41.6] in GT [2,26,28,26]），operational 58/63、restored 61/63（Writer 查找与替换 r1/r3 错点击后 pd_restore 1.844/1.843 未恢复，仅自己 temp profile 已清理）；对照 M740 小集成 live **60/63（95.24%）、20/21 目标、operational 60/63、restored 63/63、guard 0、infer 0.76–0.98s**：同时关闭 800×450 下采样与静态/live 协议两项公平性争议后，Qwen 8B 4-bit 仍远低于 394,720 参数小集成

> 日期：2026-12-30（M743 static 1600×900 Qwen 6/63、2/21 目标后，按预注册 `M744_PREREG.md` 做 1600×900 同协议 live Qwen baseline 收尾 H' 8B 公平对照）
> 成本：0 训练/0 采集；live 1358.8s≈22.6min（63 trials；Qwen 加载 ~12s 常驻 GPU；infer min/median/max 3.45/3.61/4.33s；trial 10.4–32.37s 合计 1337.8s）；仅自己进程/temp profile/temp PDF 清理；截图 `m744_scratch/m744_*`。

## 1. 结果（`experiments/computer_use/m744_qwen3vl8b_live_1600x900.py` → `results/computer_use/m744_qwen3vl8b_live_1600x900.json`）
| 应用 | n | 严格成功 | operational | restored | 对比 M740 集成（同协议 21 目标） |
|---|---:|---:|---:|---:|---|
| VLC | 18 | **3**（`媒体(M) Alt+M` 3/3） | 18 | 18 | 18/18 |
| Writer | 9 | 0 | 7 | 7 | 9/9 |
| Calc | 15 | 0 | 15 | 15 | 15/15 |
| Impress | 6 | 0 | 6 | 6 | 6/6 |
| Draw | 9 | 0 | 9 | 9 | 9/9 |
| SumatraPDF | 6 | **3**（`打开` 3/3） | 3 | 6 | 3/6（打开 3/3、打印 0/3） |
| **合计** | **63** | **6/63（9.52%），2/21 目标 ≥2/3** | **58/63** | **61/63** | **60/63（95.24%），20/21 目标，restored 63/63，guard 0** |
- **严格命中**：
  - `vlc:媒体(M) Alt+M` r1–3：pred [17.6,35.2] ×3 in GT [0,23,60,22]；pd_after 0.77908/0.78052/0.77860；pd_restore 0.04100/0.04222/0.04103；infer 4.33/3.59/3.63s。
  - `sumatrapdf:打开` r1–3：pred [19.2,41.6]/[19.2,38.4]/[19.2,38.4] in GT [2,26,28,26]；pd_after 3.87325/3.86959/3.87016；pd_restore 0.00300/0.00092/0.00225；infer 3.52/3.52/3.51s。
- **安全/恢复**：`pred_in_client 63/63`、`out_of_client_refusals=0`、`parse_fail=0`、`guard_violations=0`、`nonown_new_windows=0`；Writer `查找与替换` r1/r3 错点击后主窗持久改变 pd_restore 1.84368/1.84271（>0.05，restored False；仅自己 temp profile，进程结束已清理）；桌面/进程核对干净。
- **完整公平对照表（同一 63 截图/21 目标/同 live 协议或同输入）**：
| 方法 | 输入/协议 | 严格/命中 | 目标达标 | operational/restored | infer | 参数 |
|---|---|---:|---:|---|---:|---:|
| M741 Qwen 8B 4-bit | 800×450 静态 | 1/63（1.59%） | 0/21 | — | 中位 1.31s | 8B |
| M742 Qwen 8B 4-bit | 800×450 live | 1/63（1.59%） | 0/21 | 31/63 / 52/63（拒绝 8） | 中位 1.36s | 8B |
| M743 Qwen 8B 4-bit | 1600×900 静态 | 6/63（9.52%） | 2/21 | — | 中位 3.61s | 8B |
| **M744 Qwen 8B 4-bit** | **1600×900 live** | **6/63（9.52%）** | **2/21** | **58/63 / 61/63** | **中位 3.61s** | **8B 4-bit** |
| **M740 小集成线** | **全分辨率滑窗 live guarded** | **60/63（95.24%）** | **20/21** | **60/63 / 63/63** | **0.76–0.98s** | **394,720** |
- **结论**：① M744 关闭“800×450 下采样”与“静态 vs live”两项公平性争议：Qwen 8B 4-bit 在最佳已测分辨率 1600×900 + 同 live 协议下 strict 6/63（9.52%）、2/21 目标，与 M743 静态 1600×900 命中完全一致（6 个 hit 相同目标）；M740 394,720 参数小集成 live strict 60/63（95.24%）、20/21 目标、restored 63/63、infer 0.76–0.98s；② operational 58/63 vs 60/63、restored 61/63 vs 63/63：Qwen 更常做无效/错动作且 2 个 Writer trial 错点击致恢复失败；③ 即便给 8B 4-bit 更好分辨率与同 live 协议，小集成仍绝对领先（60 vs 6 / 63）；但 8B 不是 10^10，10^10 本地不可用/离线不可下载 boundary 未测。
- **诚实边界**：① Qwen3-VL-8B 是 8B 非 10¹⁰；10¹⁰ 效果/成本对照仍为未测 boundary；② 1600×900 仍低于原图 2560×1440（全分辨率曾超 90min cap）；③ Qwen live 无小模型 client-area 掩码（用拒绝超界；本次 0 次拒绝），错点击造成 2 次 Writer 恢复失败（自己 temp profile 已清理）；④ 小集成 0 训练（复用冻结 checkpoint）、394,720 参数；不宣称 screenshot-only 通用 GUI 已解。

## 2. 下一步（M745，0 训练/0 采集；H' capstone 证据汇总与 claim-gap 最终边界报告；docs-only 里程碑 consolidation）
- **H' capstone consolidation**：写 `results/paper/H_PRIME_CAPSTONE_20261230.md` + 更新 GOAL/report/M486/state，汇总 H' 全链条证据：M687/M698 197k 单模型 → M740 394,720 参数集成 live guarded 6 应用 21 目标 20/21 目标 60/63 严格、operational 60/63、restored 63/63、guard 0、infer 0.76–0.98s；M741–M744 本地 Qwen3-VL-8B 4-bit 同输入/同协议/分辨率对照（静态/live 800×450 1/63；静态/live 1600×900 6/63、2/21 目标、live operational 58/63 restored 61/63）；参数比 394,720 vs 8B（~20,000×）、checkpoint 大小、0 训练 ensemble；已知边界 Sumatra 打印 0/3、VLC 帮助 0/3、Writer PDF 0/3、Impress 拼写 side-effect 0/6、Qwen Writer restore 失败；10^10 离线不可用 boundary；成本 1/100 在 live GUI 仅参数/显存占优，延迟比非 100×（明确记录，不夸大）；成本/离线/安全护栏/隐私清理声明；0 训练/0 采集；仅文档与 state 更新。

## 3. 变更记录
| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-30 | v1.0 | M744：1600×900 同协议 live Qwen3-VL-8B 4-bit NF4 公平基线 **744-ok**（63 trials 完成 guard 0 nonown 0；strict 6/63=9.52%、2/21 目标：VLC 媒体 3/3 + SumatraPDF 打开 3/3；operational 58/63、restored 61/63、refusals 0、parse_fail 0；与静态 M743 1600×900 6 命中一致；infer 中位 3.61s；对照 M740 394,720 参数集成 live strict 60/63 20/21 目标 restored 63/63 infer 0.76–0.98s；1358.8s 0 训练/0 采集；Qwen 8B 非 10^10；下一步 M745 H' capstone 汇总与最终边界报告） |
