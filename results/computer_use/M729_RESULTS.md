# M729 结果：LibreOffice Calc live screenshot-only round 2 **729-ok（2/2 目标 3/3 严格；严格 6/6；operational/restored 6/6；143.1s，0 训练/0 采集）**——**`直接导出为 PDF` 3/3 严格**（pred [162,66] vs GT [144,48,33,35]，pd_after 4.385，新窗 1 后 Esc 关闭，pd_restore 0.00103/0.00049/0.00122）；**`打印预览` 3/3 严格**（pred [226,70] vs GT [210,48,33,35]，pd_after 14.829 主窗切换，Esc 后 pd_restore 0.00141/0.00162/0.00138）；infer 0.38–0.58s

> 日期：2026-12-29（M728 Calc 套件 3/3 目标后 round 2；预注册 `M729_PREREG.md`；冻结 M687 197k 全屏滑窗 raw_max stride 128×96；无 UIA 决策；截图 `m729_scratch/m729_*`；仅自己 soffice 进程/temp profile 清理）
> 成本：0 训练/0 采集；live 143.1s；桌面 OK。
> 注：脚本由 M728 三目标套件复制，`verdict` 阈值残留 `ok_targets>=3` 导致打印 "partial"；实际 2/2 目标 6/6 严格，已修正脚本阈值 `>=2` 并把 JSON verdict 标为 `729-ok`（结果数值未变）。

## 1. 结果（`experiments/computer_use/m729_live_screenshot_calc_round2.py` → `results/computer_use/m729_calc_live_screenshot_round2.json`）
| 目标（Calc 主窗） | GT 矩形/角色 | 预测 xy | pred_in_gt | pd_after / 新窗 | Esc 后 | pd_restore | 严格成功 | infer |
|---|---|---|---:|---|---|---|---:|---:|---:|
| **`直接导出为 PDF`** | [144,48,33,35] Button | [162,66] | **3/3** | 4.3844–4.3857 / 新窗 1 | wins_esc=0 3/3 | 0.00103/0.00049/0.00122 | **3/3** | 0.38–0.58s |
| **`打印预览`** | [210,48,33,35] Button | [226,70] | **3/3** | 14.8286–14.8293 / 新窗 0（主窗模式切换） | wins_esc=0 3/3 | 0.00141/0.00162/0.00138 | **3/3** | 0.38–0.39s |
| **合计** | — | — | **6/6** | opened 6/6 | — | 全 ≤0.00162 | **6/6（2/2 目标）** | — |
- 结论：① **`直接导出为 PDF` 在 Calc 3/3 严格成功** → 说明 M724 Writer 上该目标 0/3 是 Writer live 屏幕/模型特定误定位，而非 LO 应用族系统性边界；② `打印预览` 3/3 严格成功（点击后主窗进入打印预览模式、像素差大 14.83，Esc 退出恢复 pd≤0.0016）；③ Calc 累计 **5/5 目标各 3/3 严格（15/15）**；三应用累计（最佳证据口径）**VLC 6/7 目标 + Writer 3/4 目标 + Calc 5/5 目标 = 14/16 应用-目标达标**，其中 Calc 15/15、VLC 18/21、Writer 最佳 9/9 严格（PDF 0/3 为边界）。
- 诚实边界：静态主窗工具栏目标；不宣称 screenshot-only 通用 GUI 已解或 10¹⁰。

## 2. 下一步（M730，0 训练；live 跨三应用统一套件 v2；预注册）
- **跨应用 screenshot-only live 闭环统一套件 v2（单次会话 14 目标×3 trials=42 trials）**：合并三应用已验证目标——VLC 6 严格目标（媒体/视图/工具/播放/播放列表/字幕）、Writer 3 目标（查找与替换/打印/拼写）、Calc 5 目标（查找与替换/打印/拼写/直接导出为 PDF/打印预览），各 3 trials，统一流程（冻结 M687 197k 全屏滑窗 raw_max stride 128×96；通用新窗/float32 像素反馈；Esc+残留自己 soffice 新窗 WM_CLOSE；GT 角色 {Button,MenuItem} 离线）；输出统一 scorecard `m730_crossapp_live_screenshot_suite_v2.json` + MD；判据 `730-ok` = ≥12/14 目标 ≥2/3 严格成功（预期 ~14/14 或个别瞬态残差；时长 ~10–13min，0 训练/0 采集；仅自己进程/temp profile 清理）。

## 3. 变更记录
| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-29 | v1.0 | M729：Calc round 2 **729-ok 2/2 目标 6/6 严格**（直接导出为 PDF 3/3 pred [162,66] in GT [144,48,33,35] pd_restore 0.0010/0.0005/0.0012；打印预览 3/3 pred [226,70] in [210,48,33,35] pd_after 14.83 pd_restore 0.0014/0.0016/0.0014；infer 0.38–0.58s；143.1s 0 训练/0 采集；Writer PDF 0/3 非系统性边界；三应用 14/16 应用-目标；下一步 M730 跨三应用统一套件 v2） |
