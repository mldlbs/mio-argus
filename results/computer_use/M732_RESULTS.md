# M732 结果：LibreOffice Impress `拼写` 恢复修正尝试 **partial（0/3 严格，95.9s，0 训练/0 采集）**——冻结 M687 预测 `pred_in_gt 3/3`（[522,66] vs GT [506,48,33,35]）且反馈/关闭链 3/3（`确认` SALSUBFRAME → Esc 后 `拼写检查: [无]` SALSUBFRAME → WM_CLOSE closed=1 → wins_close=0），但追加 2 次 Esc + 鼠标中性后主窗 `pd_restore` 仍为 0.55058/0.55134/0.55054（0/3 恢复）；截图诊断：非未关对话框，而是右侧属性/布局面板状态被持久改变（`格式(P): 16:9 屏幕` → `用户`，布局缩略图列表多一行，像素差 bbox x1139–2507 y186–1434，13,190 px >8）→ 记录为 Impress 拼写面板/属性 side-effect 边界，按 §5 放弃该目标

> 日期：2026-12-29（M731 Impress 套件 partial 2/3：PDF/打印 3/3 严格、拼写 pred_in_gt 3/3 但 pd_r 0.55；本轮按预注册 `M732_PREREG.md` 尝试追加 2×Esc + UIA 差异诊断）
> 成本：0 训练/0 采集；live 95.9s（3 trials）；infer 0.39–0.61s；仅自己 soffice 进程/temp profile 清理，截图 `m732_scratch/m732_*`。

## 1. 结果（`experiments/computer_use/m732_impress_spelling_restore_fix.py` → `results/computer_use/m732_impress_spelling_restore.json`）
| trial | GT 矩形/角色 | 预测 xy | pred_in_gt | pd_after | 新窗口/处理 | wins_close | 2×Esc 后 pd_restore | 严格成功 | infer |
|---|---|---|---|---:|---|---:|---:|---:|---:|
| 1 | [506,48,33,35] Button | [522,66] | **True** | 1.63419 | `确认` SALSUBFRAME→Esc `拼写检查: [无]`→WM_CLOSE closed=1 | 0 | 0.55058 | False | 0.61s |
| 2 | [506,48,33,35] Button | [522,66] | **True** | 1.63476 | 同上 | 0 | 0.55134 | False | 0.39s |
| 3 | [506,48,33,35] Button | [522,66] | **True** | 1.63466 | 同上 | 0 | 0.55054 | False | 0.40s |
| **合计** | — | — | **3/3** | opened 3/3 | dialogs closed 3/3 | 3/3 | 0/3 <0.05 | **0/3（partial）** | — |
- **恢复失败根因诊断（截图核对 base vs restore）**：主窗顶栏/幻灯片/工具栏一致；差异集中在右侧侧栏——`格式(P): 16:9 屏幕` 变为 `用户`，布局面板缩略图从 16 个变 17 个（多一行），bbox (1139,186)–(2507,1434)，>8 像素 13,190 个；基线/恢复 UIA 候选均为 111 个，差异样本为模板/布局名（因 rect 重排）——说明 Impress 拼写检查流程对当前幻灯片的格式/布局属性产生了持久副作用，Esc×2/WM_CLOSE 无法还原；不是未关闭的窗口（wins_close=0 3/3）。
- **边界结论**：Impress `拼写` 在 M731（0/3）与 M732（0/3）连续两次尝试均无法严格恢复（合并 0/6）；按 §5 换路，不再以 `拼写` 作为 Impress 目标；Impress 已验证目标保留 `直接导出为 PDF` 3/3、`打印` 3/3（M731）。
- 诚实边界：任务仍为静态主窗旧 vocab80 点击+反馈+恢复；不宣称 screenshot-only 通用 GUI 已解或 10¹⁰。

## 2. 下一步（M733，0 训练；第五应用 LibreOffice Draw live screenshot-only；预注册）
- **LibreOffice Draw（M687 训练集 m679/m683/m685/m686 无 Draw 屏幕，仅 M696 留出评测出现过 → 真正未见过应用）**：`soffice --draw --norestore --nologo` 临时 UserInstallation，等 SALFRAME 35s，等 4s，若主窗 UIA 有 `模板`/`Template` 标记则点击 `关闭` 按钮（同 M731 方案）；目标 = `直接导出为 PDF`（GT [177,48,33,35]）、`打印`（[210,48,33,35]）、`图像`（[646,48,33,35]，Draw 工具栏 `图像…` 归一化旧 vocab80）各 3 trials（9 trials）；冻结 M687 197k 全屏滑窗 raw_max stride 128×96，决策不用 UIA；通用新窗/float32 像素反馈 + Esc/WM_CLOSE 恢复；判据 `733-ok` = 3/3 目标 ≥2/3 严格成功（若 `图像` 对话框恢复失败记录边界）；0 训练/0 采集；仅自己 soffice 进程/temp profile 清理。

## 3. 变更记录
| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-29 | v1.0 | M732：Impress `拼写` 恢复修正尝试 **partial 0/3**（pred_in_gt 3/3，确认/拼写检查窗 WM_CLOSE closed 3/3，wins_close=0；2×Esc 后 pd_restore 0.5506/0.5513/0.5505；截图诊断右侧属性/布局面板持久改变：格式 16:9屏幕→用户、布局多一行 bbox x1139–2507 y186–1434 → 记录边界并放弃该目标；95.9s 0 训练/0 采集；下一步 M733 第五应用 Draw 三目标） |
