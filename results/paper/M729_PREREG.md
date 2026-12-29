# M729 预注册（LibreOffice Calc live screenshot-only round 2：`直接导出为 PDF`、`打印预览` 各 3 trials；冻结 M687 197k 全屏滑窗 + 通用窗口/float32 像素反馈 + Esc/WM_CLOSE；0 训练）

> 日期：2026-12-29（M728 Calc 套件 3/3 目标 9/9 严格；Writer 上 `直接导出为 PDF` 0/3 误定位；本步在 Calc 测试同 PDF 目标 + `打印预览`，判断是否跨应用系统边界）
> - `experiments/computer_use/m729_live_screenshot_calc_round2.py`（0 训练/0 采集；桌面探测失败 abort；冻结 M687 197k 全屏滑窗 raw_max stride 128×96；决策不用 UIA；仅自己 soffice 进程/temp profile 清理；保存截图）：
>   1. 目标 = **`直接导出为 PDF`**（M679 Calc main Button [144,48,33,35]）与 **`打印预览`**（Button [210,48,33,35]），各 3 trials（6 trials）。
>   2. 每 trial 同 M728（`soffice --calc --norestore --nologo` 临时 profile→等 SALFRAME→关模板模态若有→聚焦/最大化→等 2s→鼠标中性→真实截图→冻结 M687 滑窗预测→点击→等 1.2s→通用反馈：soffice pid 新可见窗或 float32 pd_after>0.01→Esc→等 0.5s→残留自己 soffice 新窗 WM_CLOSE→等 0.8s→鼠标中性→等 0.5s→无新窗且 float32 pd_restore<0.05）。
>   3. 严格成功 = pred_in_gt 且 opened 且 restored；另报 operational；输出 `m729_calc_live_screenshot_round2.json` + MD；判据 `729-ok` = 2/2 目标 ≥2/3 严格成功（若 PDF 0/3 则记录跨应用模型对 PDF 导出按钮的边界）；0 训练/0 采集；不宣称 10¹⁰。

## 1. 边界
- 仅 live 评估（0 训练/0 采集）；仅自己 soffice 进程/temp profile；仅关闭自己新窗；不触碰 explorer/GIMP/QGIS。

## 2. 判定
- **729-ok**：2/2 目标 ≥2/3 严格成功 + JSON/MD + check_status_numbers；**partial**：不足/桌面不可用。
