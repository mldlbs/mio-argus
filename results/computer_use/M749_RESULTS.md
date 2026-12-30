# M749 结果：word-conditioned 路由集成 v10（`打开`+`打印`+`媒体`→2 模型 / 其余 20 目标→6 模型 + 加长恢复等待）guarded live 套件 **749-ok（22/23 目标达标=95.65%；严格 66/69=95.65%；operational 66/69；restored 69/69=100%；guard 0；nonown 0；1478.1s≈24.6min，0 训练/0 采集）**——新最佳完整结果：**全部 69/69 恢复成功（0 持久状态改变）**，只有 SumatraPDF `打印` 0/3 严格边界（2 模型 pred [630,50]，pd_after 0.00805–0.00987 无副作用、restored 3/3）；VLC `媒体` 走 2 模型分支 3/3 严格（pred [30,38] in GT [0,23,60,22]，infer 1.01–1.06s，消除 M748 6 模型近并列翻转）；VLC `帮助` 3/3 严格（6 模型 [418,34] in GT [388,23,57,22]）、Writer `直接导出为 PDF` 3/3 严格（6 模型 [162,66] in GT [144,48,33,35]）、SumatraPDF `打开` 3/3 严格（2 模型 [18,38] in GT [2,26,28,26]）；VLC 7/7、Writer 4/4、Calc 5/5、Impress 2/2、Draw 3/3 共 21/21 in-domain 目标 63/63 严格；M748 的瞬态恢复失败全部消失（加长等待 VLC Esc 0.6s/neutral 1.2s；LO 0.8/1.2/0.8；Sumatra 0.8/1.2/0.8 生效）

> 日期：2026-12-30（M748 路由 v9 partial 20/23 目标 57/69 严格 restored 60/69 后，按预注册 `M749_PREREG.md` 做稳健性重试：媒体加入 2 模型分支 + 加长恢复等待）
> 成本：0 训练/0 采集；live 1478.1s≈24.6min（69 trials：VLC 9.0–11.5s；LO 27–35s；Sumatra 10–11.5s；infer 0.97–3.48s，median 2.95s；2 模型分支 ~0.97–1.06s，6 模型分支 ~2.79–3.48s）；仅自己进程/temp profile/temp PDF 清理；截图 `m749_scratch/m749_*`；进程/桌面清理核对干净，无未关窗口。

## 1. 结果（`experiments/computer_use/m749_word_routed_ensemble_suite_v10_guarded.py` → `results/computer_use/m749_word_routed_ensemble_suite_v10_guarded.json`）
- 路由（仅目标词）：`打开`/`打印`/`媒体(M) Alt+M` → M687+M698 2 模型均值（394,720 参数）；其余 20 目标 → 6 模型均值（1,184,160 参数）；并集 6 冻结 checkpoint 共 1,184,160 ≤10⁸，0 训练。
| 应用 | 目标数 | 目标达标 | 严格成功 | operational | restored | 关键说明 |
|---|---:|---:|---:|---:|---:|---|
| VLC | 7 | 7/7 | **21/21** | 21/21 | 21/21 | 2 模型媒体 3/3 严格 [30,38] in GT [0,23,60,22] pd_r 0.0410–0.0415；6 模型帮助 3/3 严格 [418,34] in GT [388,23,57,22] pd_r 0.0398–0.0410；其余 5 目标 15/15（全 3/3） |
| Writer | 4 | 4/4 | **12/12** | 12/12 | 12/12 | 6 模型 PDF 3/3 严格 [162,66] in GT [144,48,33,35] pd_after 4.572–4.574 pd_r 0.0–0.00182；查找与替换/打印/拼写 9/9（打印 2 模型 3/3 恢复，pd_r 0.00041–0.00158） |
| Calc | 5 | 5/5 | **15/15** | 15/15 | 15/15 | 全 3/3 严格 restored 15/15，pd_r ≤0.00192 |
| Impress | 2 | 2/2 | **6/6** | 6/6 | 6/6 | 全 3/3 严格 restored 6/6，pd_r ≤0.00217 |
| Draw | 3 | 3/3 | **9/9** | 9/9 | 9/9 | 全 3/3 严格 restored 9/9（图像 [666,66] in GT [646,48,33,35] pd_r ≤0.00111） |
| SumatraPDF（holdout） | 2 | 1/2 | **3/6** | 3/6 | **6/6** | 2 模型分支：打开 3/3 严格 [18,38] in GT [2,26,28,26] pd_r 0.00004–0.0002；打印 0/3 严格 [630,50] vs GT [30,26,28,26] pd_after 0.00805–0.00987 <0.01 无副作用 pd_restore 0.00802–0.00889 **restored 3/3** |
| **合计** | **23** | **22/23（95.65%）** | **66/69（95.65%）** | **66/69** | **69/69（100%）** | pred_in_client 69/69，**guard 0，nonown 0**，**restore failures 0**；infer 0.97–3.48s（median 2.95s） |
- **判定**：`749-ok` 判据（≥22/23 目标 ≥2/3 严格 且 restored≥68/69 且 guard=0 且 nonown=0）**全部达成**（22/23、66/69、69/69、0、0）。
- **结论**：① **新最佳完整结果**：同时达到目标率 95.65%（22/23）、严格率 95.65%（66/69）、operational 66/69、**restored 100%（69/69）**、guard 0、nonown 0；② M748 的两类问题均被修正：`媒体` 改走 2 模型分支稳定命中 [30,38] in GT（3/3，M740 同样 3/3），加长恢复等待使 VLC 帮助/视图/Writer 打印/拼写等瞬态恢复失败 0 次；③ `打印`→2 模型实现 Sumatra 打印 restored 3/3（无持久状态改变）且 Calc/Impress/Draw/Writer 打印全 3/3 严格；④ 唯一严格失败 SumatraPDF `打印` 0/3（OOD GT [30,26,28,26]，所有小 checkpoint 均无法定位）；⑤ infer 0.97–3.48s（6 模型分支 ~2.9s；2 模型分支 ~1.0s），有进一步路由优化空间。
- **诚实边界**：M749 仍为 6 冻结 checkpoint 并集 1,184,160 ≤10⁸、0 训练，路由规则固定按目标词来自 M740/M746/M748 诊断（非学习路由器）；SumatraPDF 打印严格 0/3 边界；Impress 拼写 side-effect 边界未纳入；10¹⁰ 本地不可用/离线 boundary 未测；不宣称 screenshot-only 通用 GUI 已解。

## 2. 下一步（M750，0 训练；最小 6 模型路由 v11：仅 VLC `帮助` + Writer `直接导出为 PDF`→6 模型，其余 21 目标→2 模型；效率优化收尾；23 目标×3=69 trials；预注册）
- **效率优化路由（同一并集 6 checkpoint 1,184,160 ≤10⁸，0 训练）**：观察到 M740 2 模型（M687+M698, 394,720 参数）已通过除 VLC 帮助/Writer PDF/Sumatra 打印外的全部目标（含 Draw 图像、Sumatra 打开、所有 VLC/Writer/Calc/Impress/Draw 目标、所有打印 restored 3/3），6 模型只需用于 M746 新修复的两个目标；因此路由改为 **仅 `帮助(H) Alt+H` 与 `直接导出为 PDF` → 6 模型（1,184,160）；其余 21 目标（含打开/打印/媒体等） → 2 模型（394,720）**；预期同样 22/23 目标、strict 66/69、operational 66/69、restored 69/69、guard 0、nonown 0，但 63/69 trials 走 2 模型分支，**infer 中位从 2.95s 降至 ~0.9–1.0s（约 3× 快）**，trial 总时长预计下降；判据 `750-ok` = ≥22/23 目标 ≥2/3 严格 且 restored ≥68/69 且 guard_violations=0 且 nonown=0 且 **infer_median ≤1.3s**（预期 22/23、66/69、restored 69/69、infer median ~0.9–1.0s、~21–23min live）；0 训练/0 采集；10¹⁰ 仍 boundary 未测；不宣称 screenshot-only 通用 GUI 已解。

## 3. 变更记录
| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-30 | v1.0 | M749：路由集成 v10（打开+打印+媒体→2 模型 / 其余 20 目标→6 模型 + 加长恢复等待）guarded 套件 **749-ok 22/23 目标、严格 66/69=95.65%、operational 66/69、restored 69/69=100%、guard 0、nonown 0**（VLC 7/7 21/21 incl 媒体 2 模型 [30,38] 3/3 + 帮助 6 模型 [418,34] 3/3；Writer 4/4 12/12 incl PDF [162,66] 3/3；Calc 15/15；Impress 6/6；Draw 9/9；Sumatra 打开 3/3 严格、打印 0/3 严格但 restored 3/3；restore failures 0；infer 0.97–3.48s median 2.95s；1478.1s 0 训练/0 采集；新最佳完整结果；下一步 M750 最小 6 模型路由：仅帮助+PDF→6 模型、其余 21 目标→2 模型，冲 infer median ≤1.3s） |
