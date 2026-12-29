# M724 结果：跨应用 LibreOffice Writer live screenshot-only 闭环 **partial（1/2 目标达标，3/6 严格，145.1s，0 训练/0 采集）**——**`查找与替换` 3/3 严格成功**（pred [526,66] vs GT [506,48,33,35]，新窗口 SALSUBFRAME 标题 `查找与替换` 3/3，pd_after 1.44，Esc 后 pd_restore 0.0014–0.0042、无新窗）；`直接导出为 PDF` 0/3（pred [946,66] vs GT [144,48,33,35] 定位错误；pd_after 0.177、无新窗、pd_restore 0.149 恢复失败）

> 日期：2026-12-29（M723 VLC 套件后跨应用扩展至第二应用 LibreOffice Writer；预注册 `M724_PREREG.md`；冻结 M687 197k 全屏滑窗 raw_max stride 128×96；决策不用 UIA；截图保存 `m724_scratch/m724_*`；仅自己 soffice 进程树/temp profile 清理）
> 成本：0 训练/0 采集；live 145.1s；桌面 OK。

## 1. 结果（`experiments/computer_use/m724_live_screenshot_writer_crossover.py` → `results/computer_use/m724_live_screenshot_writer_crossover.json`）
| 目标（Writer 主窗） | GT 矩形/角色 | 预测 xy | pred_in_gt | pd_after / 新窗口 | pd_restore | 严格成功 | infer |
|---|---|---|---:|---|---:|---:|---:|
| `直接导出为 PDF` | [144,48,33,35] Button | [946,66] | 0/3 | 0.1772–0.1775；new_wins=[] | 0.1495–0.1517 | 0/3 | 0.46–0.74s |
| **`查找与替换`** | [506,48,33,35] Button | [526,66] | **3/3** | 1.4406–1.4418；新窗口 SALSUBFRAME 标题 `查找与替换` 3/3 | 0.00419/0.00139/0.00306 | **3/3** | 0.45–0.47s |
| **合计** | — | — | 3/6 | operational 3/6 | — | **3/6（1/2 目标）** | — |
- 结论：① **跨应用成立（部分）**：冻结 197k screenshot-only 全屏模型在 LibreOffice Writer（第二应用）主窗对 `查找与替换` 按钮 **3/3 严格成功**——预测 [526,66] 落入 GT [506,48,33,35]（y 66 ∈ 48..83、x 526 ∈ 506..539），点击打开 `查找与替换` 窗口（SALSUBFRAME），通用窗口/像素反馈检测 pd_after 1.44，Esc 关闭后 pd_restore ≤0.0042、无新窗口；② `直接导出为 PDF` 定位 0/3（预测 [946,66] 远离目标 [144,48,33,35]；模型在 Writer live 界面上对该长标签/图标按钮混淆，且点击误命中区域后 Esc 未恢复 pd_r≈0.15）——模型 UI 状态/图标混淆边界，M687 仍冻结未重训；③ operational 仅 3/6 因 `直接导出为 PDF` 误点击未打开预期窗口且未恢复。
- 诚实边界：1/2 目标达标（partial）；Writer 单应用仅 6 trials；不宣称 screenshot-only 通用 GUI 已解或 10¹⁰。

## 2. 下一步（M725，0 训练；live Writer 2 新目标×3 trials；预注册）
- **LibreOffice Writer 跨应用扩展 round 2**：测试另外两个旧 vocab80 工具栏按钮目标 **`拼写`**（[572,48,33,35]）与 **`打印`**（[177,48,33,35]）各 3 trials（同 M724 流程：临时 profile --writer→真实截图→冻结 M687 滑窗预测→点击→通用反馈：新窗口/float32 pd_after>0.01→Esc→恢复无新窗+pd_restore<0.05；GT 角色 {Button,MenuItem}）；判据 `725-ok` = 2/2 目标 ≥2/3 严格成功（若 `打印` 弹窗/耗时异常只记录诊断；若 <2/2 则 Writer 跨应用边界 = 目标相关而非应用整体）；0 训练/0 采集；仅自己 soffice 进程/temp profile 清理。

## 3. 变更记录
| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-29 | v1.0 | M724：跨应用 LibreOffice Writer live screenshot-only **partial 1/2 目标**（`查找与替换` **3/3 严格** pred [526,66] in GT [506,48,33,35] 新窗 SALSUBFRAME pd_after 1.44 pd_restore 0.0014–0.0042；`直接导出为 PDF` 0/3 pred [946,66] 误定位 pd_r 0.15；145.1s 0 训练/0 采集；下一步 M725 Writer 拼写/打印2目标） |
