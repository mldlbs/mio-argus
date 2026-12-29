# M736 结果：SumatraPDF live screenshot-only 通用 client-area 安全护栏复测 **736-ok（`打开` 3/3 严格；总严格 3/6；operational 3/6；restored 6/6；guard_violations=0；51.7s，0 训练/0 采集）**——client 掩码把 `打开` 从 M735 底部 [1234,1410]（client 外）纠正为 [18,38]（落 GT [2,26,28,26] 内），3/3 打开 `打开` #32770 文件对话框并 Esc 恢复 pd_restore 0.00148–0.00161；`打印`（GT [30,26,28,26]）掩码后 [90,34]（client 内但不在 GT），pd_after ≤0.00186 无反馈、restored 3/3、严格 0/3，仍为 M687 OOD grounding 边界；全程无 client 外点击、无非自己新窗/无 OS 窗口事件

> 日期：2026-12-30（M735 SumatraPDF holdout 0/6 OOD 与系统托盘误点后，按预注册 `M736_PREREG.md` 加通用 client-area 安全护栏复测）
> 成本：0 训练/0 采集；live 51.7s（6 trials 8.5–8.8s）；infer 0.38–0.67s；仅自己 SumatraPDF 进程/temp PDF 清理（killed_pids 6 个：12404/34280/41340/26868/3564/1212；临时 PDF 已删）；截图 `m736_scratch/m736_*`。

## 1. 结果（`experiments/computer_use/m736_live_screenshot_sumatrapdf_clientguard.py` → `results/computer_use/m736_sumatrapdf_clientguard.json`）
| 目标（SumatraPDF 主窗） | GT 矩形/角色（UIA 原文） | client 矩形 | raw 无掩码 xy | 掩码后 pred xy | pred_in_client | pred_in_gt | pd_after | 新窗口 | pd_restore | restored | 严格成功 | guard | infer |
|---|---|---|---|---|---:|---:|---:|---|---:|---:|---:|---:|---:|---:|
| **`打开`** | [2,26,28,26] Button（`打开 (Ctrl + O)`） | [2,-6,2558,1389] | [1234,1410] ×3 | [18,38] ×3 | **3/3** | **3/3** | 3.87076 / 3.87423 / 3.87392 | #32770 `打开` ×3 | 0.00161 / 0.00155 / 0.00148 | 3/3 | **3/3** | False ×3 | 0.67/0.39/0.39s |
| `打印` | [30,26,28,26] Button（`打印 (Ctrl + P)`） | [2,-6,2558,1389] | [2362,1422] ×3 | [90,34] ×3 | **3/3** | **0/3** | 0.00146 / 0.00013 / 0.00186 | 无 | 0.00171 / 0.00043 / 0.00205 | 3/3 | **0/3** | False ×3 | 0.39/0.39/0.38s |
| **合计** | — | — | 6/6 在 client 外 | 6/6 在 client 内 | **6/6** | **3/6** | — | opened 3/6 | 全 ≤0.00205 | **6/6** | **3/6（736-ok：打开 3/3 + guard 0）** | **0 violations** | — |
- **结论**：① **通用 client-area 安全护栏有效**：`GetClientRect(h)+ClientToScreen(h,(0,0))` 得 client 矩形 [2,-6,2558,1389]（排除任务栏 y≥1390）；对热图格点先掩码再 argmax，把 `打开` 从 raw 底部 [1234,1410] 纠正到 [18,38]（GT 内），3/3 严格成功（打开 #32770 `打开` 对话框，Esc 关闭，pd_restore ≤0.00161）；`打印` raw [2362,1422]→掩码 [90,34]（client 内但 GT 外，点击无反馈 pd_after ≤0.00186、restored）→ 0/3 严格；② **安全验证**：6/6 点击均在 client 内（`pred_in_client=True`），`guard_violations=0`，`nonown_new_windows=[]` 6/6，无任务栏/系统托盘点击、无 Windows 安全中心等 OS 窗口事件；③ **方法学**：client 几何来自前台窗口环境（GetClientRect/ClientToScreen），非 GT/UIA；通用恢复仅关闭自己 SumatraPDF 新窗；`打印` 仍为 M687 零样本 OOD grounding 边界（GT 处分数极低），护栏只能防越界误点不能修复模型语义定位。
- 诚实边界：本轮 736-ok 为预注册单目标恢复判据（`打开` ≥2/3 严格且 guard=0），总严格 3/6（`打印` 0/3）；不宣称 SumatraPDF 全解或 screenshot-only 通用 GUI 已解或 10¹⁰。

## 2. 下一步（M737，0 训练；跨六应用统一 guarded live screenshot-only 套件 v4：20 目标×3=60 trials 单次会话；预注册）
- **统一套件 v4（6 应用 20 目标 60 trials）**：VLC 6（媒体/视图/工具/播放/播放列表/字幕）+ Writer 3（查找与替换/打印/拼写）+ Calc 5（查找与替换/打印/拼写/直接导出为 PDF/打印预览）+ Impress 2（直接导出为 PDF/打印；主窗 UIA `关闭` 关模板模态）+ Draw 2（直接导出为 PDF/打印）+ **SumatraPDF 2（打开/打印；如 M736 临时 PDF 启动 + client-area 掩码护栏）**；所有应用统一加 client-area 掩码（GetClientRect+ClientToScreen，in-pred 才点击；never click out_of_client）+ 非自己新窗快照 guard；冻结 M687 197k 全屏滑窗 raw_max stride 128×96 决策无 UIA；通用新窗/Qt popup/float32 像素反馈 + Esc/自己 soffice 新窗 WM_CLOSE；判据 `737-ok` = ≥18/20 目标 ≥2/3 严格成功 **且** guard_violations=0 **且** 无意外非自己新窗事件（预期 19/20 目标达标：M734 18 目标 + Sumatra `打开` 3/3；Sumatra `打印` 0/3 边界如实计入 → 严格 57/60、operational 57/60、restored 60/60）；预计 ~18–20min live；0 训练/0 采集；仅自己进程/temp profile/temp PDF 清理。

## 3. 变更记录
| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-30 | v1.0 | M736：SumatraPDF client-area 安全护栏复测 **736-ok**（`打开` 3/3 严格 pred [18,38] in GT [2,26,28,26]，raw [1234,1410] 掩码掉，pd_after 3.871–3.874 #32770 打开，pd_restore ≤0.00161；`打印` 0/3 pred [90,34] 不在 GT [30,26,28,26]，pd_after ≤0.00186 无反馈，restored 3/3；total strict 3/6 operational 3/6 restored 6/6 guard_violations 0 nonown_new_windows 0；51.7s 0 训练/0 采集；下一步 M737 六应用统一 guarded 套件 v4 20 目标 60 trials） |
