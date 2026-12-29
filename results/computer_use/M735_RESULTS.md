# M735 结果：第六应用 SumatraPDF（M687 显式 holdout、非 LO 家族 C++ 阅读器）live screenshot-only 闭环 **partial（0/2 目标达标，严格 0/6，operational 3/6，restored 3/6，52.7s，0 训练/0 采集）**——冻结 M687 对真正 held-out 非 LO 应用零样本 grounding 失败：`打开`（GT `打开 (Ctrl + O)` [2,26,28,26]）pred 3/3 落在底部 [1210,1410]/[1214,1414]/[1214,1414]（pred_in_gt 0/3，pd_after 0.883–0.960，无自己新窗，pd_restore 0.04271/0.01860/0.00915，restored 3/3 但语义错动作 → 严格 0/3）；`打印`（GT `打印 (Ctrl + P)` [30,26,28,26]）pred [2362,1426]/[1298,1430]/[2362,1426]（pred_in_gt 0/3，pd_after 2.794/7.513/4.469，restored 0/3，pd_restore 4.829/0.387/4.458 → 严格 0/3）；其中 [2362,1426] 两次误点任务栏系统托盘，意外打开 `Windows 安全中心` 系统窗口（非自己 SumatraPDF 窗口），运行后已手动安全关闭该窗口并核对桌面恢复

> 日期：2026-12-30（M734 五应用统一套件 18 目标 54/54 严格后，按预注册 `M735_PREREG.md` 测试 M687 显式 holdout 应用 SumatraPDF；M687 HOLDOUT_APPS={sumatrapdf, explorer, obsidian, freecad}，训练/词表构建排除）
> 成本：0 训练/0 采集；live 52.7s（6 trials 8.5–9.7s）；infer 0.39–0.59s；仅自己 SumatraPDF 进程/temp PDF 清理（killed_pids 6 个：37340/24028/36396/36816/25436/38700；临时 PDF 已删）；截图 `m735_scratch/m735_*`。

## 1. 结果（`experiments/computer_use/m735_live_screenshot_sumatrapdf_holdout.py` → `results/computer_use/m735_sumatrapdf_live_screenshot_holdout.json`）
| 目标（SumatraPDF 主窗） | GT 矩形/角色（UIA 原文） | 预测 xy ×3 | pred_in_gt | pd_after ×3 | 自己新窗/Esc | pd_restore ×3 | restored | 严格成功 | infer |
|---|---|---|---:|---|---|---:|---:|---:|---:|
| **`打开`** | [2,26,28,26] Button（`打开 (Ctrl + O)`） | [1210,1410] / [1214,1414] / [1214,1414] | **0/3** | 0.88348 / 0.95962 / 0.95942 | 0 新窗 / wins_esc=0 | 0.04271 / 0.01860 / 0.00915 | 3/3（<0.05） | **0/3** | 0.59/0.40/0.39s |
| `打印` | [30,26,28,26] Button（`打印 (Ctrl + P)`） | [2362,1426] / [1298,1430] / [2362,1426] | **0/3** | 2.79355 / 7.51304 / 4.46926 | 0 自窗 / wins_esc=0 | 4.82852 / 0.38696 / 4.45815 | 0/3（>0.05） | **0/3** | 0.39/0.39/0.40s |
| **合计** | — | — | **0/6** | — | — | 3/6 <0.05 | 3/6 | **0/6（0/2 目标）** | — |
- **零样本 OOD 失败诊断**：① M687 197k 全屏滑窗对真正 held-out 非 LO C++ 应用完全失效：两个旧 vocab80 标签均被定位到屏幕底部（y≈1410–1430），而非左上工具栏 [2,26]/[30,26]；与 M715 在 M696 Sumatra 新屏 full-screen sliding 0/6 一致（M714 crop-oracle 仍 44.44%，说明局部 crop 分类与全局 argmax 定位存在巨大 gap）；② 通用反馈的局限：`打开` 3/3 点击底部像素变化 >0.01 且恢复 <0.05，按 operational 定义算成功但实际未打开任何对话框（语义错动作，strict GT 0/3）；`打印` 点击任务栏/系统托盘，[2362,1426] 两次意外打开 `Windows 安全中心` 系统窗口（ApplicationFrameWindow，非自己进程窗口），我们的恢复逻辑只关闭自己 SumatraPDF 新窗，故 pd_restore 高、restored 0/3；③ **安全事件与清理**：运行后枚举可见窗口定位 `Windows 安全中心`（hwnd 170002838），仅对该窗口 PostMessage WM_CLOSE（未杀进程/未触碰 explorer），1.5s 后 still visible False，并保存桌面截图核对已恢复干净；所有自己 SumatraPDF 进程已 kill、临时 PDF 已删；未触碰 GIMP/QGIS/explorer。教训：OOD 模型可能把点击预测到 app client 区域外/任务栏，live runner 必须先做通用 client-area 掩码安全护栏再点击。
- **事后只读 heat 诊断（不改本轮结果，供 M736 预注册）**：对保存的 `m735_打开_r2_base.png` 重算 M687 滑窗分数：无约束 top peaks 为底部 [1214,1414] 1.702、[1478,1414] 1.556，GT 处 [18,38] 排第 3（分数 0.266）；若用通用 client-area 掩码排除任务栏条带（y≥1380），`打开` 的 top in-window peak 变为 [18,38]（**落在 GT [2,26,28,26] 内**）；`打印` 无约束/掩码后 top in-window 为 [90,34]（不在 GT [30,26,28,26]），GT 处分数 -7.610 极低 → `打印` 仍是 OOD grounding 边界。该诊断提示：加通用“只点击前台 app client 区域”护栏后 `打开` 可能恢复，但 `打印` 仍失败；留待 M736 预注册实测。
- 诚实边界：本轮是**负面/边界里程碑**：冻结 197k screenshot-only 模型在 VLC+4 个 LO 应用（含未见 LO 家族 Impress/Draw）5 应用 54/54 严格，但不能零样本泛化到 M687 显式 holdout 的非 LO 应用 SumatraPDF（0/6）；不宣称 screenshot-only 通用 GUI 已解或 10¹⁰。

## 2. 下一步（M736，0 训练；SumatraPDF 安全护栏复测：client-area 掩码 + 仅点击 app client 内；预注册）
- **通用 client-area 安全护栏**：启动 SumatraPDF 临时 PDF 同上；`GetClientRect(h)`+`ClientToScreen` 得前台 app 实际 client 矩形；对 M687 滑窗 heat grid 用 client 矩形（内缩 1px）掩码后再 argmax（决策仍只用截图+冻结模型，不用 GT/UIA；UIA 仅离线 GT 与 UIA 文本诊断）；点击前记录 `pred_in_client`，**若预测不在 client 内则不点击、记 error=out_of_client 并继续**（杜绝任务栏/系统托盘误点）；目标 `打开`/`打印` 各 3 trials（6 trials）；其余反馈/恢复/清理同 M735；判据 `736-ok` = `打开` ≥2/3 严格成功 **且** guard_violations=0（无 client 外点击、无意外系统窗口）；`打印` 仍按严格 pred_in_gt 报诚实结果（预期 OOD grounding 边界 0/3）；若 `打开` 也失败则确认 SumatraPDF 零样本边界并停止该路线（0 训练/0 采集；仅自己进程/temp PDF；不宣称 10¹⁰）。

## 3. 变更记录
| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-30 | v1.0 | M735：第六应用 SumatraPDF（M687 holdout，非 LO）live screenshot-only **partial 0/2 目标 0/6 严格，operational 3/6，restored 3/6**（打开 pred 底部 0/3 in GT，pd_after 0.88–0.96，restored 3/3 但语义错动作；打印 pred 底部 0/3，误点系统托盘两次意外打开 Windows 安全中心，已手动 WM_CLOSE 清理并核对桌面；pd_restore 4.83/0.39/4.46 未恢复；52.7s 0 训练/0 采集）；记录 M687 非 LO holdout OOD 边界 + client-area 安全护栏；事后 heat 诊断 打开 GT 处排第 3、掩码任务栏后 top-1 命中 GT；下一步 M736 安全护栏复测 |
