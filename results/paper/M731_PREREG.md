# M731 预注册（第四应用 LibreOffice Impress live screenshot-only 闭环：主窗 UIA 关闭模板模态 + `直接导出为 PDF`、`打印`、`拼写` 各 3 trials；冻结 M687 197k 全屏滑窗 + 通用窗口/float32 像素反馈 + Esc/WM_CLOSE；0 训练）

> 日期：2026-12-29（M730 三应用 14 目标 42/42 严格；本步准备第四应用 LibreOffice Impress；本轮防抖动窗口 <20min 仅写预注册+脚本，执行留待下轮）
> - `experiments/computer_use/m731_live_screenshot_impress_suite.py`（0 训练/0 采集；桌面探测失败 abort；冻结 M687 197k 全屏滑窗 raw_max stride 128×96；决策不用 UIA；仅自己 soffice 进程/temp profile 清理；保存截图）：
>   1. 目标 = **`直接导出为 PDF`**（[144,48,33,35]）、**`打印`**（[177,48,33,35]）、**`拼写`**（[506,48,33,35]）（M696 Impress main 旧 vocab80 Button），各 3 trials（9 trials）。
>   2. 每 trial：临时 UserInstallation `soffice --impress --norestore --nologo`→等 SALFRAME 35s→等 4.0s→**捕获主窗 UIA 检测模板模态**（若候选文本含 `模板`/`Template`，找 `关闭(C)/关闭/Close/取消/Cancel` Button 并点击其 rect 关闭模板对话框，等 1.5s，再捕获确认 marker 消失，记录 template_dialog）→聚焦/最大化→等 2s→鼠标中性→真实截图→UIA GT（角色 {Button,MenuItem} 离线）→冻结 M687 滑窗预测→点击→等 1.2s→通用反馈：soffice pid 新可见窗（非主窗非 tooltip）或 float32 pd_after>0.01→Esc→等 0.5s→残留自己 soffice 新窗 WM_CLOSE→等 0.8s→鼠标中性→等 0.5s→无新窗且 float32 pd_restore<0.05。
>   3. 严格成功 = pred_in_gt 且 opened 且 restored；另报 operational；输出 `m731_impress_live_screenshot_suite.json` + MD；判据 `731-ok` = 3/3 目标 ≥2/3 严格成功（若模板关闭失败则 partial 记录诊断）；0 训练/0 采集；不宣称 10¹⁰。

## 1. 边界
- 仅 live 评估（0 训练/0 采集）；仅自己 soffice 进程/temp profile；仅关闭自己新窗；不触碰 explorer/GIMP/QGIS。

## 2. 判定
- **731-ok**：3/3 目标 ≥2/3 严格成功 + JSON/MD + check_status_numbers；**partial**：不足/桌面不可用。
