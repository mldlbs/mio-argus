# M726 结果：LibreOffice Writer live screenshot-only `拼写` 恢复修正 **726-ok（3/3 严格成功，76.2s，0 训练/0 采集）**——pred [554,70] 落入 GT [539,48,33,35] 3/3；点击后打开 SALSUBFRAME `拼写` 3/3（pd_after 0.393）；Esc 后窗口仍在（wins_esc=1 3/3）→ `WM_CLOSE` 关闭自己 soffice 新窗 3/3（closed=1、wins_close=0）→ **pd_restore 0.00176/0.00169/0.00045 <0.05**

> 日期：2026-12-29（M725 `拼写` 定位/打开 3/3 但 Esc 未关对话框；本步加通用窗口关闭反馈 WM_CLOSE；预注册 `M726_PREREG.md`；冻结 M687 197k 全屏滑窗 raw_max stride 128×96；决策不用 UIA；截图保存 `m726_scratch/m726_*`；仅自己 soffice 进程/temp profile 清理）
> 成本：0 训练/0 采集；live 76.2s；桌面 OK。

## 1. 结果（`experiments/computer_use/m726_live_screenshot_writer_spelling_fix.py` → `results/computer_use/m726_live_screenshot_writer_spelling_fix.json`）
| Trial | pred xy / GT | pred_in_gt | pd_after / 新窗 | Esc 后窗口 | WM_CLOSE 关闭 | 关闭后窗口 | pd_restore | 严格成功 | infer |
|---|---|---|---:|---|---:|---:|---:|---:|---:|
| 1 | [554,70] / [539,48,33,35] | True | 0.39277 / 1 | 1 | 1 | 0 | 0.00176 | True | 0.65s |
| 2 | [554,70] / [539,48,33,35] | True | 0.39356 / 1 | 1 | 1 | 0 | 0.00169 | True | 0.43s |
| 3 | [554,70] / [539,48,33,35] | True | 0.39213 / 1 | 1 | 1 | 0 | 0.00045 | True | 0.41s |
- 汇总：**3/3 成功**（errors 全 None；operational 3/3；pred_in_gt 3/3；restored 3/3）。
- 结论：① `拼写` 恢复失败纯为 SALSUBFRAME 对话框不响应 Esc；用通用窗口反馈对**自己启动 soffice 的新窗口** `PostMessage WM_CLOSE` 后关闭成功 3/3、pd_restore ≤0.0018 → 严格恢复成立；② **LibreOffice Writer 跨应用 screenshot-only live 闭环累计 3/4 目标各 3/3 严格成功**（`查找与替换` M724 3/3、`打印` M725 3/3、`拼写` M726 3/3 = 9/9；`直接导出为 PDF` 0/3 模型误定位边界）；连同 VLC 套件 6/7 目标 18/21 严格，冻结 197k screenshot-only 全屏模型 + 通用反馈 live 闭环已跨两个真实应用（VLC + LibreOffice Writer）成立。
- 诚实边界：静态主窗目标点击+恢复；Writer 仍仅 4 目标；不宣称 screenshot-only 通用 GUI 已解或 10¹⁰。

## 2. 下一步（M727，0 训练；live Writer 统一套件 v1，3 目标×3 trials；预注册）
- **LibreOffice Writer live screenshot-only 闭环套件 v1（统一 scorecard）**：3 个重启/关闭均可复现目标 `查找与替换`（[506,48,33,35]）、`打印`（[177,48,33,35]）、`拼写`（[539,48,33,35]）各 3 trials（共 9 trials）：同 M724–M726 流程（临时 profile --writer→截图→冻结 M687 滑窗预测→点击→新窗/float32 像素反馈→Esc + 对残留自己 soffice 新窗 WM_CLOSE→无新窗且 pd_restore<0.05）；GT 角色 {Button,MenuItem}；严格成功 = pred_in_gt 且 opened 且 restored；输出统一 scorecard `m727_writer_live_suite_v1.json` + MD；判据 `727-ok` = 3/3 目标 ≥2/3 严格成功（预期 9/9）；0 训练/0 采集；仅自己 soffice 进程/temp profile 清理。

## 3. 变更记录
| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-29 | v1.0 | M726：Writer live screenshot-only `拼写` 恢复修正 **726-ok 3/3 严格**（pred [554,70] in GT [539,48,33,35]，SALSUBFRAME 开 3/3，Esc 后 wins_esc=1，WM_CLOSE 关闭 3/3→wins_close=0，pd_restore 0.0018/0.0017/0.00045；infer 0.41–0.65s；76.2s 0 训练/0 采集；Writer 累计 3/4 目标 9/9 严格；下一步 M727 Writer 三目标统一套件） |
