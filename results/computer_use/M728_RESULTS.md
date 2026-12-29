# M728 结果：第三应用 LibreOffice Calc live screenshot-only 闭环套件 **728-ok（3/3 目标 3/3 严格；严格 9/9；operational/restored 9/9；209.5s，0 训练/0 采集）**——`查找与替换` **3/3**（pred [558,70] vs GT [539,48,33,35]，pd_restore 0.00099/0.00185/0.00182）、`打印` **3/3**（pred [198,66] vs GT [177,48,33,35]，pd_restore 0.00165/0.00112/0.00126）、`拼写` **3/3**（pred [586,66] vs GT [572,48,33,35]，Esc 后 wins_esc=1→WM_CLOSE 3/3，pd_restore 0.00041/0.00122/0.00162）；infer 0.38–0.57s

> 日期：2026-12-29（M727 Writer 套件后扩展第三应用 Calc；预注册 `M728_PREREG.md`；冻结 M687 197k 全屏滑窗 raw_max stride 128×96；无 UIA 决策；截图 `m728_scratch/m728_*`；仅自己 soffice 进程/temp profile 清理）
> 成本：0 训练/0 采集；live 209.5s；桌面 OK。
> 注：脚本由 M727 复制，`verdict` 标签/`meta.note` 文字残留 "727" 字样，已修正脚本并同步 JSON 标签为 728-ok（数值未改动）。

## 1. 统一 scorecard（`experiments/computer_use/m728_live_screenshot_calc_suite.py` → `results/computer_use/m728_calc_live_screenshot_suite_v1.json`）
| 目标（Calc 主窗） | GT 矩形/角色 | 预测 xy | pred_in_gt | pd_after / 新窗 | Esc/WM_CLOSE | pd_restore | 严格成功 | infer |
|---|---|---|---:|---|---|---:|---:|---:|
| **`查找与替换`** | [539,48,33,35] Button | [558,70] | **3/3** | 1.5699–1.5712 / 1 | wins_esc=0 3/3 | 0.00099/0.00185/0.00182 | **3/3** | 0.57/0.38/0.39s |
| **`打印`** | [177,48,33,35] Button | [198,66] | **3/3** | 1.1773/2.3817/2.3829 / 1 | wins_esc=0 3/3 | 0.00165/0.00112/0.00126 | **3/3** | 0.38s |
| **`拼写`** | [572,48,33,35] Button | [586,66] | **3/3** | 0.5241–0.5256 / 1 | wins_esc=1→closed 1→wins_close=0 3/3 | 0.00041/0.00122/0.00162 | **3/3** | 0.38–0.39s |
| **合计** | — | — | **9/9** | opened 9/9 | — | 全 ≤0.00185 | **9/9（3/3 目标）** | — |
- 结论：① 第三应用 LibreOffice Calc live screenshot-only 套件单次会话 **9/9 严格成功、operational/restored 9/9**（三目标各 3/3；pred_in_gt 全部 3/3；`拼写` WM_CLOSE 关闭自己新窗 3/3；pd_restore ≤0.0019）；② 三应用累计：**VLC 6/7 目标 18/21 严格（operational/restored 21/21）+ Writer 3/3 目标 8/9 严格（8/9）+ Calc 3/3 目标 9/9 严格（9/9）= 12/13 应用-目标达标、严格 35/39、operational/restored 38/39**；冻结 197k screenshot-only 全屏模型 + 通用窗口/像素反馈 live 闭环已跨 **3 个真实应用**（VLC、LibreOffice Writer、LibreOffice Calc）；infer 0.38–0.57s。
- 诚实边界：静态主窗工具栏目标点击；每应用 3–7 目标；不宣称 screenshot-only 通用 GUI 已解或 10¹⁰。

## 2. 下一步（M729，0 训练；live Calc round 2，2 目标×3 trials；预注册）
- **LibreOffice Calc round 2：`直接导出为 PDF` + `打印预览`**（各 3 trials；同 M728 流程）：测试 Calc 上 `直接导出为 PDF`（[144,48,33,35]，Writer 上 0/3 误定位）与 `打印预览`（[210,48,33,35]）；判断 PDF 导出误定位是 Writer 屏幕特例还是 LO 系列系统边界；判据 `729-ok` = 2/2 目标 ≥2/3 严格成功（若 PDF 仍 0/3 则记录模型对长标签/图标按钮的跨应用边界）；0 训练/0 采集；仅自己 soffice 进程/temp profile 清理。

## 3. 变更记录
| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-29 | v1.0 | M728：LibreOffice Calc live screenshot-only 套件 **728-ok 3/3 目标 9/9 严格**（查找与替换 3/3、打印 3/3、拼写 3/3 WM_CLOSE；pd_restore ≤0.0019；infer 0.38–0.57s；209.5s 0 训练/0 采集；三应用累计 12/13 应用-目标 35/39 严格；下一步 M729 Calc 直接导出为 PDF/打印预览） |
