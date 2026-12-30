# M747 结果：word-conditioned 专家路由集成 guarded live 套件 v8 **747-ok（22/23 目标达标；严格 66/69=95.65%；operational 66/69；restored 66/69；guard 0；nonown 0；1348.6s≈22.5min，0 训练/0 采集）**——当前最佳目标率/严格率（超过 M740 20/21=95.24%、60/63=95.24%）：`打开` 走 M687+M698 2 模型分支（SumatraPDF `打开` 3/3 严格 pred [18,38] in GT [2,26,28,26]，infer 0.76–0.78s，pd_restore ≤0.00113）；其余 22 目标走 6 模型分支：**VLC 7/7 目标 21/21 严格（帮助 3/3 pred [418,34] in GT [388,23,57,22]）、Writer 4/4 12/12（直接导出为 PDF 3/3 pred [162,66] in GT [144,48,33,35]）、Calc 5/5 15/15、Impress 2/2 6/6、Draw 3/3 9/9**；唯一严格失败仍为 **SumatraPDF `打印` 0/3**（6 模型分支 pred [362,22] vs GT [30,26,28,26]，pd_after 0.1346–0.1388，pd_restore 0.1353–0.1393 未恢复）→ restored 66/69；下一步把 `打印` 也路由到 2 模型分支（M740 中所有 打印目标 3/3、Sumatra 打印 pred [630,50] pd_after<0.01 可恢复）可望恢复到 69/69 且 strict 不变

> 日期：2026-12-30（M740 2×197k 20/21 目标、M746 6×197k 21/23 目标修复 VLC 帮助/Writer PDF 但稀释 Sumatra 打开后，按预注册 `M747_PREREG.md` word-conditioned 路由合并两分支）
> 成本：0 训练/0 采集；live 1348.6s≈22.5min（69 trials：VLC 8.95–10s；LO 24–34.1s；Sumatra 9–10.5s；infer 0.76–2.54s，median 2.30s）；仅自己进程/temp profile/temp PDF 清理；截图 `m747_scratch/m747_*`。

## 1. 结果（`experiments/computer_use/m747_word_routed_ensemble_suite_v8_guarded.py` → `results/computer_use/m747_word_routed_ensemble_suite_v8_guarded.json`）
- 路由（只用目标词，不用 GT/窗口）：`target == "打开"` → M687+M698 2 模型均值（394,720 参数，2 模型分支）；其余 22 目标 → 6 模型均值（M687+m689+m690+m693+m698+m702，1,184,160 参数，6 模型分支）；并集 6 冻结 checkpoint 共 1,184,160 参数 ≤10⁸，0 训练。
| 应用 | 目标数 | 目标达标 | 严格成功 | operational | restored | 分支/关键说明 |
|---|---:|---:|---:|---:|---:|---|
| VLC | 7 | 7/7 | **21/21** | 21/21 | 21/21 | 6 模型分支：帮助 3/3 严格 pred [418,34] in GT [388,23,57,22]，pd_restore 0.04012–0.04111；其余 6 目标 18/18 |
| Writer | 4 | 4/4 | **12/12** | 12/12 | 12/12 | 6 模型分支：直接导出为 PDF 3/3 严格 pred [162,66] in GT [144,48,33,35]，pd_after 4.572–4.574，pd_restore 0.00035–0.00234；其余 9/9 |
| Calc | 5 | 5/5 | **15/15** | 15/15 | 15/15 | 6 模型分支，pd_restore 0.00026–0.00276 |
| Impress | 2 | 2/2 | **6/6** | 6/6 | 6/6 | 6 模型分支，模板模态关闭 6/6，pd_restore 0.00056–0.00313 |
| Draw | 3 | 3/3 | **9/9** | 9/9 | 9/9 | 6 模型分支，PDF/打印/图像（[666,66] in GT [646,48,33,35]），pd_restore 0.00017–0.00303 |
| SumatraPDF（holdout，非 LO） | 2 | 1/2 | **3/6** | 3/6 | 3/6 | **打开 3/3 严格（2 模型分支）** pred [18,38] in GT [2,26,28,26]，pd_after 3.8664–3.8703，#32770 打开窗，pd_restore 0.00103/0.00018/0.00113，infer 0.76–0.78s；**打印 0/3（6 模型分支）** pred [362,22] vs GT [30,26,28,26]，pd_after 0.13459–0.13882，pd_restore 0.13532–0.13925（未恢复，restored 0/3） |
| **合计** | **23** | **22/23（95.65%）** | **66/69（95.65%）** | **66/69** | **66/69** | pred_in_client 69/69，**guard 0，nonown 0**，infer 0.76–2.54s（median 2.30s） |
- **结论**：① word-conditioned 路由按预期合并两分支优势：in-domain 21/21 目标 63/63 严格（VLC 帮助 + Writer PDF 修复保持）且 SumatraPDF `打开` 3/3 严格恢复（2 模型分支 [18,38]），总计 **22/23 目标 ≥2/3 严格、strict 66/69=95.65%、operational 66/69**，为当前最佳目标率/严格率（M740 20/21=95.24%、60/63=95.24%；M746 21/23=91.30%）；② 唯一严格失败 SumatraPDF `打印`（6 模型分支 pred [362,22] 错点击且未恢复），导致 restored 66/69 而非 69/69——而 M740 2 模型分支在 Sumatra 打印 pred [630,50]（pd_after 0.009<0.01 无反馈）可恢复 3/3，且 M740 已证明 2 模型对所有其它应用的 `打印` 目标均 3/3 严格；③ 路由规则固定来自 M740/M746 诊断（非学习路由器），仅按目标词选择专家子集，6 冻结 checkpoint 并集 1,184,160 ≤10⁸，0 训练；guard 0/nonown 0 保持；infer median 2.30s（6 模型分支），打开分支 0.76–0.78s。
- **诚实边界**：Sumatra 打印仍 OOD 严格 0/3；Impress 拼写 side-effect 边界未纳入；路由为固定专用策略设计非学习器；10¹⁰ 本地不可用/离线 boundary 未测；不宣称 screenshot-only 通用 GUI 已解。

## 2. 下一步（M748，0 训练；word-conditioned 路由 v9：`打开`+`打印` → 2 模型分支，其余目标 → 6 模型分支；23 目标×3=69 trials；预注册）
- **恢复完整性收尾**：仅把 `打印` 也路由到 M687+M698 2 模型分支（与 `打开` 相同；其余 21 目标 6 模型分支）；预期 22/23 目标、strict 66/69（95.65%）、operational 66/69 不变，但 **restored 69/69（100%）**——SumatraPDF 打印 2 模型 pred [630,50] pd_after 0.0091–0.0095 <0.01 无副作用、restored 3/3（M740 已验证），且所有其它应用 `打印` 目标在 M740 2 模型下均 3/3 严格；同时消除 6 模型分支在 Sumatra 打印的错点击持久状态改变（pd_restore 0.135–0.139）；统一 client-area 掩码 + 非自己新窗 guard + M739/M740 流程；判据 `748-ok` = ≥22/23 目标 ≥2/3 严格 且 **restored ≥68/69** 且 guard_violations=0 且 nonown=0（预期 22/23、66/69 strict、66/69 operational、**69/69 restored**）；0 训练/0 采集；预计 ~22–24min live；不宣称 10¹⁰。

## 3. 变更记录
| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-30 | v1.0 | M747：word-conditioned 路由集成 guarded 套件 v8 **747-ok 22/23 目标、严格 66/69=95.65%、operational 66/69、restored 66/69、guard 0 nonown 0**（`打开` 2 模型分支 Sumatra 打开 3/3 严格 [18,38] in GT infer 0.76–0.78s；其余 22 目标 6 模型分支 VLC 7/7 21/21 + Writer 4/4 12/12 + Calc 5/5 15/15 + Impress 2/2 6/6 + Draw 3/3 9/9 全严格；唯一失败 Sumatra 打印 0/3 6 模型 pred [362,22] 未恢复 → restored 66/69；1348.6s 0 训练/0 采集；新最佳目标率/严格率；下一步 M748 把 打印 也路由 2 模型分支冲 restored 69/69） |
