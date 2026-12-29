# M731 结果：第四应用 LibreOffice Impress live screenshot-only 闭环 **partial（2/3 目标达标，严格 6/9，290.8s，0 训练/0 采集）**——**模板模态修正成功**（主窗 UIA 检出 `模板` 标记并点击 `关闭` 按钮 [1664,373,34,30]，9/9 trial still_markers=False、foreground_ok=True）；**`直接导出为 PDF` 3/3 严格**（pred [162,66] vs GT [144,48,33,35]，#32770 `导出` 新窗后 Esc 关闭，pd_restore 0.00168/0.00019/0.00132）、**`打印` 3/3 严格**（pred [198,66] vs [177,48,33,35]，SALSUBFRAME `打印`，pd_restore 0.00066/0.00256/0.00137）；**`拼写` pred_in_gt 3/3 但 restored 0/3**（点击打开 `确认` SALSUBFRAME→Esc 后变 `拼写检查: [无]` SALSUBFRAME→WM_CLOSE 关闭后 wins_close=0，但主窗 pd_restore 0.551–0.552 大面积差异 bbox x1139–2540 y186–1434，疑似 Impress 拼写检查打开右侧拼写面板/侧栏未随对话框关闭）

> 日期：2026-12-29（M730 三应用 14 目标 42/42 后第四应用 Impress；预注册 `M731_PREREG.md`；冻结 M687 197k 全屏滑窗 raw_max stride 128×96；无 UIA 决策；截图 `m731_scratch/m731_*`；仅自己 soffice 进程/temp profile 清理）
> 成本：0 训练/0 采集；live 290.8s（9 trials ~30–33s 含 LO 启动）；infer 0.41–0.84s。

## 1. 结果（`experiments/computer_use/m731_live_screenshot_impress_suite.py` → `results/computer_use/m731_impress_live_screenshot_suite.json`）
| 目标（Impress 主窗） | GT 矩形/角色 | 预测 xy | pred_in_gt | pd_after / 新窗口 | 恢复处理 | pd_restore | 严格成功 | infer |
|---|---|---|---:|---|---|---:|---:|---:|
| **`直接导出为 PDF`** | [144,48,33,35] Button | [162,66] | **3/3** | 4.2936–4.2942；#32770 `导出` 3/3 | Esc→wins_esc=0 | 0.00168/0.00019/0.00132 | **3/3** | 0.53–0.84s |
| **`打印`** | [177,48,33,35] Button | [198,66] | **3/3** | 1.4945–2.8673；SALSUBFRAME `打印` 3/3 | Esc→wins_esc=0 | 0.00066/0.00256/0.00137 | **3/3** | 0.41–0.47s |
| `拼写` | [506,48,33,35] Button | [522,66] | **3/3** | 1.6342–1.6354；先 `确认` SALSUBFRAME，Esc 后 `拼写检查: [无]` SALSUBFRAME | Esc 后 wins_esc=1→WM_CLOSE closed=1→wins_close=0 | 0.55223/0.55113/0.55092 | 0/3 | 0.42–0.48s |
| **合计** | — | — | **9/9** | opened 9/9 | 模板模态 9/9 关闭 | 6/9 <0.05 | **6/9（2/3 目标）** | — |
- 结论：① **Impress 模板模态修正成功**：主窗 UIA 树检测 `模板` 标记并点击 `关闭` 按钮（rect [1664,373,34,30]）后 `still_markers=False` 9/9，foreground_ok 9/9，后续截图/预测/闭环正常；② 第四应用 Impress 上 `直接导出为 PDF`、`打印` 各 3/3 严格成功（pd_restore ≤0.0017）；③ `拼写` 定位/反馈 3/3（pred_in_gt 3/3、窗口打开/关闭），恢复失败：点击拼写后出现 `确认` 对话框，Esc 后变 `拼写检查: [无]` SALSUBFRAME，WM_CLOSE 关闭后无额外窗口，但主窗 pd_restore≈0.55（bbox x1139–2540,y186–1434）——疑似 Impress 拼写检查在右侧打开拼写面板/侧栏，关闭对话框后未退出该面板（需额外 Esc/关闭侧栏/再次点击按钮）。
- 诚实边界：partial 2/3；Impress 4th app 2 目标严格成立；不宣称 screenshot-only 通用 GUI 已解或 10¹⁰。

## 2. 下一步（M732，0 训练；live 3 trials；预注册）
- **Impress `拼写` 恢复修正尝试**：同 M731 流程，点击拼写并处理 `确认`/`拼写检查: [无]` 对话框（Esc / WM_CLOSE）后，再发 2 次 Esc（间隔 0.5s）+ 鼠标中性，验证额外 UI（侧栏/面板）是否退出；若 pd_restore 仍 >0.05，记录 UIA 差异（恢复后 vs base 候选文本差）并明确为 Impress 拼写面板边界，停止该目标；判据 `732-ok` = ≥2/3 严格成功（否则记录边界并结束 Impress 扩展）；0 训练/0 采集；仅自己 soffice 进程/temp profile 清理。

## 3. 变更记录
| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-29 | v1.0 | M731：第四应用 LibreOffice Impress **partial 2/3 目标**（模板模态主窗 UIA `关闭` 修正 9/9 成功；直接导出为 PDF 3/3 严格 pred [162,66] in GT [144,48,33,35]，打印 3/3 严格 pred [198,66] in [177,48,33,35]；拼写 pred_in_gt 3/3 但 WM_CLOSE 后主窗 pd_restore 0.55 疑拼写侧栏未关 → 0/3；290.8s 0 训练/0 采集；下一步 M732 拼写恢复修正） |
