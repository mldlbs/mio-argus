# M738 结果：M698 97 屏 197k 专用策略边界目标 guarded live 复测 **partial（indomain_met 1/3，未达 ≥2/3 判据；5 目标 15 trials：严格 6/15，operational 9/15，restored 12/15，guard_violations=0，nonown_new=0，223.1s，0 训练/0 采集）**——**`Draw 图像` 3/3 严格（M698 修复 in-domain 边界）**：pred [662,66] 落 GT [646,48,33,35]，raw [902,1410] 被 client 掩码掉，pd_after 4.4516–4.4532 打开图像文件对话框并 Esc 恢复 (pd_restore 0.00063–0.00186)；**`SumatraPDF 打开` 3/3 严格**（holdout 仍稳：pred [18,38] in GT [2,26,28,26]，raw [1238,1418] 掩码，pd_after 3.8656–3.8704，#32770 打开窗，pd_restore 0.00063–0.00119）；**`VLC 帮助` 0/3 严格**（pred [90,34] vs GT [388,23,57,22]，pd_after 0.4337–0.4351，restored 3/3 但错菜单，operational 3/3 掩盖语义错误）；**`Writer 直接导出为 PDF` 0/3 严格**（pred [942,66] vs GT [144,48,33,35]，pd_after 0.176–0.178，pd_restore 0.148–0.150 未恢复）；**`SumatraPDF 打印` 0/3 严格**（pred [406,50] vs GT [30,26,28,26]，pd_after 0.00022–0.0023 无反馈，restored 3/3）

> 日期：2026-12-30（M737 6 应用 guarded 套件 19/20 目标 57/60 严格后，按预注册 `M738_PREREG.md` 用 M698 97 屏 checkpoint 复测 5 个边界目标）
> 成本：0 训练/0 采集；live 223.1s（15 trials：VLC 7.6–7.8s，Writer/Draw 22.7–27.8s，Sumatra 8.5–8.6s）；infer 0.38–0.59s；仅自己进程/temp profile/temp PDF 清理；截图 `m738_scratch/m738_*`。

## 1. 结果（`experiments/computer_use/m738_m698_boundary_guarded.py` → `results/computer_use/m738_m698_boundary_guarded.json`）
| 目标 | 类别 | GT 矩形/角色 | raw 无掩码 xy | 掩码后 pred xy | pred_in_gt | pd_after | pd_restore | restored | 严格成功 | guard | infer |
|---|---|---|---|---|---:|---|---:|---:|---:|---:|---:|---:|
| **`Draw 图像`** | in-domain 边界 | [646,48,33,35] Button | [902,1410] ×3 | [662,66] ×3 | **3/3** | 4.4516–4.4532（文件对话框） | 0.00063–0.00186 | 3/3 | **3/3** | False | 0.39s |
| `VLC 帮助(H) Alt+H` | in-domain 边界 | [388,23,57,22] MenuItem | [90,34] ×3 | [90,34] ×3 | 0/3 | 0.4337–0.4351（错菜单） | 0.03955–0.04107 | 3/3 | **0/3** | False | 0.39–0.59s |
| `Writer 直接导出为 PDF` | in-domain 边界 | [144,48,33,35] Button | [942,66] ×3 | [942,66] ×3 | 0/3 | 0.1761–0.1784 | 0.14831–0.15033 | 0/3 | **0/3** | False | 0.39–0.40s |
| **`SumatraPDF 打开`** | holdout 非 LO | [2,26,28,26] Button | [1238,1418] ×3 | [18,38] ×3 | **3/3** | 3.8656–3.8704（#32770 打开） | 0.00063–0.00119 | 3/3 | **3/3** | False | 0.38–0.39s |
| `SumatraPDF 打印` | holdout 非 LO | [30,26,28,26] Button | [2366,1418] ×3 | [406,50] ×3 | 0/3 | 0.00022–0.00230（无反馈） | 0.00025–0.00222 | 3/3 | **0/3** | False | 0.38–0.39s |
| **合计** | — | — | — | — | **6/15** | opened 6/15 | 12/15 <0.05 | **12/15** | **6/15（indomain 1/3）** | **0 violations** | — |
- **判定**：`738-ok` 要求 3 个 in-domain 边界（Writer PDF / Draw 图像 / VLC 帮助）中 ≥2 个达到 ≥2/3 严格成功；实际仅 `Draw 图像` 3/3，`indomain_met=1/3` → **partial**；guard_violations=0、nonown_new_windows=0（15/15 pred_in_client True）。
- **结论**：① **97 屏（加入 M696）数据杠杆对 in-domain 边界只部分有效**：修复 `Draw 图像`（0/3→3/3，与 M698 train sanity Draw 95.83% 一致，主要得益于 client 掩码将 raw 底部 [902,1410] 纠正到 [662,66] 命中 GT），并保持 `SumatraPDF 打开` 3/3 严格；② **未修复** `Writer 直接导出为 PDF`（pred [942,66]，与 M687 [946,66] 同类误定位且 pd_restore 0.148–0.150 未恢复）与 `VLC 帮助`（pred [90,34] 错菜单，operational 3/3 但 strict 0/3）；③ `SumatraPDF 打印` 仍是 holdout OOD 边界（pred [406,50] 不在 GT，无反馈；M698 仍显式 holdout sumatrapdf）；④ 按预注册记录 **97 屏数据杠杆整体不足**（1/3 < 2/3），M687/M737（19/20 目标、57/60 严格、guard 0）仍为主 leave-one-app-out 证据；M698 可作为含 Draw 图像的 97 屏专用策略候选，但尚未证明在完整套件上不回归。
- 诚实边界：M698 训练含 M696 Impress/Draw 屏幕（in-domain，不是未见应用）；Sumatra 仍是显式 holdout；不宣称 screenshot-only 通用 GUI 已解或 10¹⁰。

## 2. 下一步（M739，0 训练；M698 97 屏专用策略完整 guarded live 套件 v5：6 应用 21 目标×3=63 trials 单次会话；预注册）
- **M698 完整套件 v5（6 应用 21 目标 63 trials）**：在 M737 20 目标（VLC 6、Writer 3、Calc 5、Impress 2、Draw 2、SumatraPDF 2）+ **Draw `图像`**（M738 已 3/3 严格）=21 目标；使用冻结 M698 197k checkpoint + 统一 client-area 掩码护栏 + 非自己新窗快照 guard；剔除已确认边界（VLC 帮助 0/3、Writer PDF 0/3、Impress 拼写 side-effect、Sumatra 打印已含在 20 目标内如实计入）；判据 `739-ok` = ≥19/21 目标 ≥2/3 严格成功 且 guard_violations=0 且无非自己新窗；预期 20/21 目标达标（M737 19/20 + Draw 图像 =20/21，strict 60/63、operational 60/63、restored 63/63；若有 M698 回归则如实记录）；预计 ~18–20min live；0 训练/0 采集；仅自己进程/temp profile/temp PDF 清理；不宣称 10¹⁰。

## 3. 变更记录
| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-30 | v1.0 | M738：M698 97 屏专用策略边界 guarded 复测 **partial indomain 1/3**（5 目标 15 trials：Draw 图像 3/3 严格 pred [662,66] in GT [646,48,33,35] raw [902,1410] 掩码，pd_restore ≤0.00186；VLC 帮助 0/3 pred [90,34] 错菜单 restored 3/3；Writer PDF 0/3 pred [942,66] pd_restore 0.148–0.150；SumatraPDF 打开 3/3 严格 pred [18,38] in GT [2,26,28,26] raw [1238,1418] 掩码；SumatraPDF 打印 0/3 pred [406,50] 无反馈；总严格 6/15 operational 9/15 restored 12/15 guard 0 nonown 0；223.1s 0 训练/0 采集；判定 97 屏数据杠杆不足，M687/M737 仍主证据；下一步 M739 M698 完整 6 应用 21 目标套件 v5） |
