# M725 结果：LibreOffice Writer live screenshot-only round 2 **partial（1/2 目标达标，3/6 严格，141.5s，0 训练/0 采集）**——**`打印` 3/3 严格成功**（pred [198,66] vs GT [177,48,33,35]，SALSUBFRAME `打印` 3/3，pd_after 2.178，Esc 后 pd_restore 0.0009、无新窗）；**`拼写` pred_in_gt 3/3**（pred [554,70] vs GT [539,48,33,35]）且打开 SALSUBFRAME `拼写` 对话框 3/3，但 Esc 未关闭该对话框（wins_after=1，pd_restore 1.462）→ restored/严格 0/3（关闭方式问题）

> 日期：2026-12-29（M724 Writer `查找与替换` 3/3、`直接导出为 PDF` 0/3 后 round 2；预注册 `M725_PREREG.md`；冻结 M687 197k 全屏滑窗 raw_max stride 128×96；无 UIA 决策；截图保存 `m725_scratch/m725_*`；仅自己 soffice 进程/temp profile 清理）
> 成本：0 训练/0 采集；live 141.5s；桌面 OK。

## 1. 结果（`experiments/computer_use/m725_live_screenshot_writer_round2.py` → `results/computer_use/m725_live_screenshot_writer_round2.json`）
| 目标（Writer 主窗） | GT 矩形/角色 | 预测 xy | pred_in_gt | pd_after / 新窗口 | Esc 后 | pd_restore | 严格成功 | infer |
|---|---|---|---:|---|---|---|---:|---:|---:|
| **`打印`** | [177,48,33,35] Button | [198,66] | **3/3** | 2.1770–2.1787；SALSUBFRAME `打印` 3/3 | wins_after=0 3/3 | 0.00114/0.00057/0.00086 | **3/3** | 0.46s |
| `拼写` | [539,48,33,35] Button | [554,70] | **3/3** | 0.3912–0.3923；SALSUBFRAME `拼写` 3/3 | **wins_after=1 3/3**（Esc 未关） | 1.4622/1.4635/1.4630 | 0/3 | 0.46–0.68s |
| **合计** | — | — | **6/6** | opened 6/6 | — | — | **3/6（1/2 目标）** | — |
- 结论：① Writer live screenshot-only 定位能力继续成立：`打印` 3/3 严格成功，`拼写` 预测也 3/3 落入目标（累计 Writer 4 目标中 `查找与替换`/`打印`/`拼写` 三个预测定位 3/3，`直接导出为 PDF` 0/3）；② `拼写` 失败纯为恢复方式：SALSUBFRAME `拼写` 对话框不响应 Esc（wins_after=1、页面被对话框遮挡 pd_r 1.46）→ 需通用窗口关闭（对 soffice pid 新窗口 PostMessage WM_CLOSE 或点对话框关闭/Cancel 按钮）后再验证恢复。
- 诚实边界：partial 1/2；不宣称 screenshot-only 通用 GUI 已解或 10¹⁰。

## 2. 下一步（M726，0 训练；live 3 trials；预注册）
- **Writer `拼写` 恢复修正重跑（0 训练 live）**：同 M725 流程，但 Esc 后若仍有 soffice pid 新可见窗口（SALSUBFRAME），用通用窗口反馈对该新窗口 `win32gui.PostMessage(h, WM_CLOSE, 0, 0)` 关闭（等待 0.8s；若仍存在按 Esc/点击关闭按钮），再鼠标中性→抓 restore 截图→验证无新窗且 float32 pd_restore<0.05；目标 `拼写` 3 trials；判据 `726-ok` = ≥2/3 严格成功（pred_in_gt 且 opened 且 restored）；若确认则 Writer live screenshot-only 3 个目标（查找与替换/打印/拼写）各 3/3 严格；0 训练/0 采集；仅自己 soffice 进程/temp profile 清理。

## 3. 变更记录
| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-29 | v1.0 | M725：Writer live screenshot-only round2 **partial 1/2**（`打印` 3/3 严格 pred [198,66] SALSUBFRAME pd_restore 0.0006–0.0011；`拼写` pred_in_gt 3/3 pred [554,70] 打开 SALSUBFRAME 但 Esc 未关闭 wins_after=1 pd_r 1.46 → 0/3；141.5s 0 训练/0 采集；下一步 M726 WM_CLOSE 修复拼写恢复） |
