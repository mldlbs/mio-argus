# M732 预注册（LibreOffice Impress live screenshot-only `拼写` 恢复修正：关闭对话框后追加 2 次 Esc + UIA 差异诊断；0 训练；3 trials）

> 日期：2026-12-29（M731：Impress 模板模态修正 9/9，PDF/打印 3/3 严格，拼写 pred_in_gt 3/3 但 WM_CLOSE 后主窗 pd_restore 0.551–0.552 疑拼写侧栏未退出；本步追加 Esc 并记录 UIA 差异）
> - `experiments/computer_use/m732_impress_spelling_restore_fix.py`（0 训练/0 采集；桌面探测失败 abort；冻结 M687 197k 全屏滑窗 raw_max stride 128×96；无 UIA 决策；仅自己 soffice 进程/temp profile 清理；保存截图）：
>   1. 目标 `拼写`（[506,48,33,35]）3 trials；同 M731 流程（`--impress` 临时 profile→主窗 UIA 关闭模板模态→聚焦/最大化→等 2s→截图→冻结 M687 滑窗→点击→等 1.2s→检测新窗口/像素反馈→Esc→WM_CLOSE 残留自己 soffice 新窗→等 0.8s）。
>   2. **修复尝试**：关闭窗口后再发 2 次 Esc（间隔 0.5s）→鼠标 (1280,720)→等 1.0s→抓 restore 截图→float32 pd_restore<0.05 且无新窗；并记录恢复后与基线 UIA 文本差样本（added/removed）用于诊断。
>   3. 严格成功 = pred_in_gt 且 opened 且 restored；输出 `m732_impress_spelling_restore.json` + MD；判据 `732-ok` = ≥2/3 严格成功；若仍失败记录 Impress 拼写面板边界；0 训练/0 采集；不宣称 10¹⁰。

## 1. 边界
- 仅 live 评估（0 训练/0 采集）；仅自己 soffice 进程/temp profile；仅关闭自己新窗；不触碰 explorer/GIMP/QGIS。

## 2. 判定
- **732-ok**：≥2/3 严格成功 + JSON/MD + check_status_numbers；**partial**：不足/桌面不可用（记录边界）。
