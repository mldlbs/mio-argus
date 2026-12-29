# M726 预注册（LibreOffice Writer live screenshot-only `拼写` 恢复修正：Esc 后 WM_CLOSE 关闭自己创建的 SALSUBFRAME 对话框；0 训练；3 trials）

> 日期：2026-12-29（M725：`拼写` pred_in_gt 3/3 且打开 SALSUBFRAME `拼写` 3/3，但 Esc 未关闭对话框 wins_after=1、pd_r 1.46；本步加通用窗口关闭反馈）
> - `experiments/computer_use/m726_live_screenshot_writer_spelling_fix.py`（0 训练/0 采集；桌面探测失败 abort；冻结 M687 197k 全屏滑窗 raw_max stride 128×96；决策不用 UIA；仅自己 soffice 进程/temp profile 清理）：
>   1. 目标 **`拼写`**（M679 Writer main Button [539,48,33,35]）3 trials；启动临时 profile `soffice --writer --norestore --nologo`→等 SALFRAME→关模板模态（若有）→聚焦/最大化→等 2s→鼠标中性→真实截图→冻结 M687 滑窗预测→点击→等 1.2s→通用反馈：soffice pid 新可见窗口（SALSUBFRAME 等）或 float32 pd_after>0.01。
>   2. 恢复：Esc→等 0.5s→若仍有 soffice pid 新可见窗口，记录并用 `win32gui.PostMessage(h, WM_CLOSE, 0, 0)` 关闭（仅关闭本次自己启动 soffice 的新窗口；等待 0.8s）→鼠标 (1280,720)→等 0.5s→抓 restore 截图→验证无新窗且 float32 pd_restore<0.05 → restored。
>   3. 严格成功 = pred_in_gt_rect 且 opened_feedback 且 restored；另报 operational_complete；输出 JSON/MD；判据 `726-ok` = ≥2/3 严格成功；否则记录边界；0 训练/0 采集；不宣称 10¹⁰。

## 1. 边界
- 仅 live 评估（0 训练/0 采集）；仅自己 soffice 进程/temp profile；仅关闭自己启动 soffice 的新窗口；不触碰 explorer/GIMP/QGIS。

## 2. 判定
- **726-ok**：≥2/3 严格成功 + JSON/MD + check_status_numbers；**partial**：不足/桌面不可用。
