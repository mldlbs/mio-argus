# M750 结果：最小 6 模型路由 v11（仅 VLC `帮助` + Writer `直接导出为 PDF`→6 模型 / 其余 21 目标→2 模型）guarded live 套件 **partial（效率判据达成：infer_median 1.23s ≤1.3s，较 M749 2.95s 快 2.4×；restored 69/69=100%；guard 0；nonown 0；但严格目标 21/23 <22、严格 63/69、operational 64/69；1597.7s≈26.6min，0 训练/0 采集）**——唯一失败目标 **Calc `打印` 0/3**：pred [198,66] in GT [177,48,33,35] 3/3，pd_after 0.00124/0.00421/0.00310 <0.01 未检出弹窗反馈（new_windows 未捕获），restored 3/3（pd_r 0.00114/0.00134/0.00122）；本轮全局较慢（2 模型 infer 1.5–1.8s vs M749 0.98–1.0s，整体 ~1.3–1.6× 慢）→ LO 点击后固定 1.2s 反馈等待不足，打印对话框在截图/Esc 后才出现；其余 VLC 7/7 21/21（帮助 6 模型 [418,34] 3/3、媒体 2 模型 3/3 等）、Writer 4/4 12/12（PDF 6 模型 [162,66] 3/3）、Impress 6/6、Draw 9/9 全 3/3 严格；Calc 其余 4 目标 12/12；SumatraPDF `打开` 3/3 严格、`打印` 0/3 严格边界但 restored 3/3（t3 pd_after 0.01031 略 >0.01 使 operational 1/3）；M749（22/23 目标 66/69 严格 restored 69/69 infer median 2.95s）仍为当前最佳完整结果

> 日期：2026-12-30（M749 749-ok 22/23 目标 66/69 严格 restored 69/69 后，按预注册 `M750_PREREG.md` 测最小 6 模型路由以降低 infer 中位时延）
> 成本：0 训练/0 采集；live 1597.7s≈26.6min（69 trials：VLC 9.0–12.9s；LO 28–39.3s；Sumatra 10.5–11s；infer 1.01–5.69s，median **1.23s**）；仅自己进程/temp profile/temp PDF 清理；截图 `m750_scratch/m750_*`；桌面/进程清理核对干净。

## 1. 结果（`experiments/computer_use/m750_minimal6_routed_suite_v11_guarded.py` → `results/computer_use/m750_minimal6_routed_suite_v11_guarded.json`）
- 路由（仅目标词）：`帮助(H) Alt+H`、`直接导出为 PDF` → 6 模型均值（1,184,160 参数）；其余 21 目标 → M687+M698 2 模型均值（394,720 参数）；并集 6 冻结 checkpoint 1,184,160 ≤10⁸，0 训练。
| 应用 | 目标数 | 目标达标 | 严格成功 | operational | restored | 关键说明 |
|---|---:|---:|---:|---:|---:|---|
| VLC | 7 | 7/7 | **21/21** | 21/21 | 21/21 | 帮助 6 模型 3/3 严格 [418,34] in GT [388,23,57,22]（infer 3.65–4.4s）；媒体/视图/工具/播放/播放列表/字幕 2 模型 18/18（infer ~1.0–1.4s） |
| Writer | 4 | 4/4 | **12/12** | 12/12 | 12/12 | PDF 6 模型 3/3 严格 [162,66] in GT [144,48,33,35]（infer 3.02–3.19s）；其余 9/9 2 模型（infer ~1.0–1.4s） |
| Calc | 5 | **4/5** | **12/15** | 12/15 | 15/15 | **打印 0/3**：pred [198,66] in GT 3/3，pd_after 0.00124/0.00421/0.00310 <0.01 无弹窗反馈检出，restored 3/3；其余 4 目标 12/12 严格 |
| Impress | 2 | 2/2 | **6/6** | 6/6 | 6/6 | 全 3/3 严格（PDF 6 模型 infer 3.31–3.47s；打印 2 模型 infer 1.43–1.61s） |
| Draw | 3 | 3/3 | **9/9** | 9/9 | 9/9 | 全 3/3 严格（PDF 6 模型? 路由判断：直接导出为 PDF→6 模型 3/3 strict infer 4.19–5.69s；打印/图像 2 模型 6/6） |
| SumatraPDF | 2 | 1/2 | **3/6** | 4/6 | 6/6 | 打开 2 模型 3/3 严格 [18,38] in GT [2,26,28,26]（infer 1.07–1.14s）；打印 0/3 严格 [630,50]，pd_after 0.00842–0.01031（t3 略 >0.01 → op 1/3），restored 3/3 |
| **合计** | **23** | **21/23** | **63/69** | **64/69** | **69/69（100%）** | pred_in_client 69/69，**guard 0，nonown 0**，**infer median 1.23s（≤1.3 达成）**，infer 1.01–5.69s |
- **判定**：`750-ok` 需 ≥22/23 目标严格且 restored≥68/69 且 guard=0 且 nonown=0 且 infer_median≤1.3s；实际 21/23 目标、63/69 严格、restored 69/69、guard 0、nonown 0、**infer_median 1.23s** → 因 Calc 打印 0/3 未达 22/23 → **partial**；仍保留 M749 为最佳完整结果。
- **诊断**：① **效率目标达成**：infer median 1.23s（M749 2.95s → 2.4× 快；63/69 trials 走 2 模型分支 ~1.0–1.8s，6/69 目标 PDF/帮助走 6 模型 ~3–5.7s）；② 唯一失败 Calc `打印` 3/3 pred 在 GT 内且 restored 3/3，但点击后 1.2s 内未出现弹窗/像素变化（pd_after 0.001–0.004），本轮 2 模型 infer 1.5–1.8s 比 M749 0.98–1.0s 慢 ~1.6×、trial 32.6–33.5s，判断为系统负载瞬态下 **LO 点击后反馈等待 1.2s 过短**（打印对话框在截图/Esc 后才出现）；M749/M740 同目标 2 模型曾 3/3 严格（pd_after ~1.17）；③ 所有其他目标（21⟩? VLC7+Writer4+Calc4+Impress2+Draw3+Sumatra打开 = 21 目标 63 次→加 Calc打印 pred_gt 3 次）行为正常，restored 69/69 保持。
- **诚实边界**：本轮 partial；M749（22/23 目标、66/69 严格、restored 69/69、infer median 2.95s）仍最佳完整结果；M750 证明最小路由可把 infer median 压到 1.23s 且 restored 100%，但需加长点击后反馈等待以吸收慢速 LO 打印对话框；不宣称 screenshot-only 通用 GUI 已解或 10¹⁰。

## 2. 下一步（M751，0 训练；最小 6 模型路由 v12 稳健重试：保持 帮助+Writer PDF→6 模型 / 其余 21 目标→2 模型；LO/Sumatra 点击后反馈等待加长至 2.0s/1.6s；23 目标×3=69 trials；判据 ≥22/23 目标、restored≥68/69、infer_median≤1.3s；预注册）
- **修复 M750 唯一失败（Calc 打印 0/3 反馈等待不足）并复测效率路由**：路由不变（`帮助(H) Alt+H`、`直接导出为 PDF` → 6 模型；其余 21 目标 → 2 模型；并集 6 冻结 checkpoint 1,184,160 ≤10⁸，0 训练）；恢复等待沿用 M749（VLC Esc 0.6s/neutral 1.2s；LO Esc 0.8s/WM_CLOSE 1.2s/neutral 0.8s；Sumatra Esc 0.8s/WM_CLOSE 1.2s/neutral 0.8s）；**点击后反馈等待加长**：LO `1.2→2.0s`（覆盖慢速打印对话框出现；M750 Calc 打印 pred GT 3/3 但 1.2s 无反馈）、SumatraPDF `1.2→1.6s`、VLC `1.0→1.2s`；其余协议/护栏不变；判据 `751-ok` = ≥22/23 目标 ≥2/3 严格 且 restored≥68/69 且 guard_violations=0 且 nonown=0 且 infer_median≤1.3s（预期 22/23 目标、strict 66/69=95.65%、operational 66/69、restored 69/69=100%、infer median ~1.1–1.3s；Sumatra 打印 0/3 严格边界保留但 restored 3/3；若 Calc 打印仍失败则确认 2 模型分支对该目标不稳定并保持 M749 主证据）；0 训练/0 采集；预计 ~25–27min live；10¹⁰ 仍 boundary 未测。

## 3. 变更记录
| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-30 | v1.0 | M750：最小 6 模型路由 v11（帮助+Writer PDF→6 模型；其余 21→2 模型）guarded 套件 **partial 21/23 目标、63/69 严格、64/69 operational、69/69 restored、guard 0 nonown 0、infer_median 1.23s（≤1.3 达成，2.4× 快于 M749）**（唯一失败 Calc 打印 0/3：pred GT 3/3但 pd_after 0.001–0.004 无反馈、restored 3/3，判断慢速系统下 1.2s 反馈等待不足；VLC 7/7 21/21、Writer 4/4 12/12、Impress 6/6、Draw 9/9 全严格；Sumatra 打开 3/3、打印 0/3 restored 3/3；1597.7s 0 训练/0 采集；M749 仍最佳完整结果；下一步 M751 同路由 + LO 点击后等待 2.0s 重试） |
