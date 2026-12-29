# M737 结果：跨六应用统一 guarded live screenshot-only 闭环套件 v4 **737-ok（19/20 目标达标；严格 57/60；operational 57/60；restored 60/60；guard_violations=0；nonown_new_windows=0；1057.3s≈17.6min，0 训练/0 采集）**——单次会话 6 应用 20 目标×3=60 trials，全部应用统一 **client-area 掩码安全护栏**（GetClientRect+ClientToScreen 内缩 2px 后掩码 M687 heat grid，仅 client 内点击）：
- **VLC 6 目标 18/18、Writer 3 目标 9/9、Calc 5 目标 15/15、Impress 2 目标 6/6（主窗 UIA 关模板模态）、Draw 2 目标 6/6**（M687 未见 LO 应用）全部 3/3 严格，raw/masked 预测一致；
- **SumatraPDF（M687 显式 holdout 非 LO C++ 应用）`打开` 3/3 严格**（raw 底部 [1234,1410] → 掩码 [18,38] 命中 GT [2,26,28,26]，#32770 `打开` 对话框 Esc 关闭，pd_restore 0.00087–0.00211）；**`打印` 0/3 严格**（raw [2362,1422] → 掩码 [90,34] 不在 GT [30,26,28,26]，pd_after 0.00024–0.00091 无反馈，restored 3/3）→ 唯一未达标目标，OOD grounding 边界。

> 日期：2026-12-30（M734 五应用 18 目标 54/54 + M736 SumatraPDF 护栏复测 `打开` 3/3、`打印` 0/3 后，按预注册 `M737_PREREG.md` 单次会话统一 6 应用 scorecard）
> 成本：0 训练/0 采集；live 1057.3s（60 trials：VLC 7.16–8.6s；LO 25–28s；Sumatra 8.5–8.7s）；infer 0.38–0.61s；仅自己进程/temp profile/temp PDF 清理；截图 `m737_scratch/m737_*`。

## 1. 统一 scorecard（`experiments/computer_use/m737_crossapp_live_screenshot_suite_v4_guarded.py` → `results/computer_use/m737_crossapp_live_screenshot_suite_v4.json`）
| 应用 | 目标数 | 目标达标 | 严格成功 | operational | restored | pred_in_client | pd_restore 范围 | infer 范围 | 备注 |
|---|---:|---:|---:|---:|---:|---:|---|---|---|
| **VLC** | 6 | 6/6 | **18/18** | 18/18 | 18/18 | 18/18 | 0.03296–0.04124 | 0.38–0.61s | 媒体/视图/工具/播放/播放列表/字幕，pred0 例：媒体 [38,38] GT [0,23,60,22]；播放列表 [30,62] GT [0,49,62,22] |
| **Writer** | 3 | 3/3 | **9/9** | 9/9 | 9/9 | 9/9 | 0.00028–0.00328 | 0.38–0.45s | 查找与替换 [526,66] GT [506,48,33,35]；打印 [198,66] GT [177,48,33,35]；拼写 [554,70] GT [539,48,33,35] |
| **Calc** | 5 | 5/5 | **15/15** | 15/15 | 15/15 | 15/15 | 0.00055–0.00267 | 0.38–0.40s | 查找与替换/打印/拼写/直接导出为 PDF [162,66] GT [144,48,33,35]/打印预览 [226,70] GT [210,48,33,35] |
| **Impress**（M687 未见） | 2 | 2/2 | **6/6** | 6/6 | 6/6 | 6/6 | 0.00076–0.00162 | 0.38–0.40s | 直接导出为 PDF [162,66]、打印 [198,66]；模板模态主窗 UIA `关闭` 6/6 |
| **Draw**（M687 未见） | 2 | 2/2 | **6/6** | 6/6 | 6/6 | 6/6 | 0.00058–0.00207 | 0.38–0.39s | 直接导出为 PDF [198,66] GT [177,48,33,35]、打印 [230,66] GT [210,48,33,35]；无模板模态 6/6 |
| **SumatraPDF**（holdout，非 LO） | 2 | 1/2 | **3/6** | 3/6 | 6/6 | 6/6 | 0.00034–0.00211 | 0.38–0.39s | **打开 3/3 严格**（raw [1234,1410]→掩码 [18,38] in GT [2,26,28,26]，#32770 打开窗，pd_restore ≤0.00211）；**打印 0/3**（raw [2362,1422]→掩码 [90,34] 不在 GT [30,26,28,26]，pd_after ≤0.00091 无反馈） |
| **合计** | **20** | **19/20** | **57/60** | **57/60** | **60/60** | **60/60** | 全 <0.05 | 0.38–0.61s | **guard_violations=0，nonown_new_windows=0** |
- 结论：① **单次会话 6 应用 20 目标 60 trials** 全部在统一 client-area 掩码安全护栏下执行，**60/60 点击在 client 内、0 client 外点击、0 非自己新窗/OS 窗口事件**（彻底消除 M735 任务栏/Windows 安全中心事件）；② 19/20 目标 ≥2/3 严格（实际 18 个 3/3 + Sumatra `打开` 3/3），严格 57/60、operational 57/60、restored 60/60；③ 唯一未达标 `SumatraPDF 打印` 0/3 仍是 M687 零样本 OOD 语义定位边界（client 掩码只能排除越界底部预测，不能把 GT 处低分 -7.61 提升）；④ M687 未见 LO 应用（Impress/Draw）6+6 全部严格，且 VLC+Writer+Calc 18 目标保持 54/54 严格不变；⑤ 通用护栏对已会目标 raw pred == masked pred（无副作用），只纠正越界预测。
- 已知边界（未纳入本 20 目标套件）：VLC `帮助` 0/3（邻近混淆）、Writer `直接导出为 PDF` 0/3（Calc/Impress/Draw 同目标 3/3）、Impress `拼写` side-effect 0/6（右侧属性/布局持久改变）、Draw `图像` print-confusion 0/3（operational 3/3 但 strict 0/3）；加本套件内 Sumatra `打印` 0/3。
- 诚实边界：任务为静态/菜单主窗旧 vocab80 标签点击+通用反馈+恢复；不宣称 screenshot-only 通用 GUI 已解或 10¹⁰；M687 在 Sumatra `打开` 的成功依赖通用 client-area 掩码，非纯模型能力。

## 2. 下一步（M738，0 训练；M698 97 屏 197k 专用策略在边界目标上的 guarded live 复测；预注册）
- **M698 checkpoint（97 screens = M679–M686 77 屏 + M696 20 屏；old vocab80 不变；GuiGroundV5 197,360 params；训练 251.4s；HOLDOUT_APPS 仍含 sumatrapdf → 对 Sumatra 仍是显式 holdout；M698 train sanity crop：Draw 95.83%、Impress 100%、Writer 80.18%、Calc 69.79%）**：对 M737 未覆盖的模型 grounding 边界目标做 guarded live 边界套件——VLC `帮助`（GT [388,23,57,22]）、Writer `直接导出为 PDF`（[144,48,33,35]）、Draw `图像`（[646,48,33,35]）、SumatraPDF `打开`（[2,26,28,26]）与 `打印`（[30,26,28,26]），各 3 trials=15 trials；统一 client-area 掩码护栏 + 通用反馈 + Esc/WM_CLOSE 恢复；判据 `738-ok` = 3 个 in-domain 边界（Writer PDF / Draw 图像 / VLC 帮助）中 ≥2 个达到 ≥2/3 严格成功 且 guard_violations=0（Sumatra holdout 打开/打印如实报告，预期仍 OOD 基本盘）；0 训练/0 采集；预计 ~4–5min live；若 M698 修复 in-domain 边界，下一步可运行完整 6 应用 20+ 目标 M698 套件评估专用策略覆盖上限；若未修复，记录 97 屏数据杠杆仍不足并保持 M687/M737 为主证据。

## 3. 变更记录
| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-30 | v1.0 | M737：跨六应用统一 guarded live screenshot-only 套件 v4 **737-ok 19/20 目标、严格 57/60、operational 57/60、restored 60/60、guard_violations=0、nonown_new=0**（VLC 6 18/18 + Writer 3 9/9 + Calc 5 15/15 + Impress 2 6/6 + Draw 2 6/6 + SumatraPDF 打开 3/3 严格/打印 0/3 边界；60/60 点击在 client 内；1057.3s 0 训练/0 采集；下一步 M738 M698 97 屏专用策略边界 guarded 复测） |
