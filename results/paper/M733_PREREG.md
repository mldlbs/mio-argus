# M733 预注册（第五应用 LibreOffice Draw live screenshot-only 闭环：M687 训练集未见应用；`直接导出为 PDF`/`打印`/`图像` 各 3 trials；冻结 M687 197k 全屏滑窗 + 通用窗口/float32 像素反馈 + Esc/WM_CLOSE；0 训练）

> 日期：2026-12-29（M730 三应用 14 目标 42/42 严格；M731 Impress PDF/打印 3/3 严格、拼写 side-effect 边界按 §5 放弃；M687 训练集 m679/m683/m685/m686 无 LibreOffice Draw 屏幕，Draw 仅出现在 M696 留出评测 → 真正未见过应用；工具栏 x 偏移 PDF [177]、打印 [210] 与 Writer/Calc/Impress [144]/[177] 不同）
> - `experiments/computer_use/m733_live_screenshot_draw_suite.py`（0 训练/0 采集；桌面探测失败 abort；冻结 M687 197k 全屏滑窗 raw_max stride 128×96；决策不用 UIA；仅自己 soffice 进程/temp profile 清理；保存截图）：
>   1. 目标 = **`直接导出为 PDF`**（M696 Draw 主窗 Button [177,48,33,35]）、**`打印`**（[210,48,33,35]）、**`图像`**（[646,48,33,35]，UIA 原文 `图像…` 归一化 `图像`），各 3 trials（9 trials）。
>   2. 每 trial：临时 UserInstallation `soffice --draw --norestore --nologo`→等 SALFRAME 35s→等 4.0s→主窗 UIA 捕获，若候选含 `模板`/`Template` 标记则找 `关闭(C)/关闭/Close/取消/Cancel` Button 点击其 rect 关闭模板模态（等 1.5s 再捕获确认 marker 消失，记录 template_dialog；无标记则 None）→聚焦/最大化→等 2s→鼠标中性 (1280,720)→真实 2560×1440 截图→UIA GT（角色 {Button,MenuItem} 仅离线分析）→冻结 M687 滑窗预测→点击→等 1.2s→通用反馈：soffice pid 新可见窗（非主窗非 tooltip）或 float32 pd_after>0.01→Esc→等 0.5s→残留自己 soffice 新窗 WM_CLOSE→等 0.8s→鼠标中性→等 0.5s→抓 restore 截图→无新窗且 float32 pd_restore<0.05。
>   3. 严格成功 = pred_in_gt 且 opened_feedback 且 restored；另报 operational_complete；输出 `m733_draw_live_screenshot_suite.json` + MD；判据 `733-ok` = 3/3 目标 ≥2/3 严格成功（若 `图像` 文件对话框恢复失败记录边界）；0 训练/0 采集；不宣称 screenshot-only 通用 GUI 已解或 10¹⁰。

## 1. 边界
- 仅 live 评估（0 训练/0 采集）；仅自己 soffice 进程/temp profile；仅关闭自己新窗；不触碰 explorer/GIMP/QGIS。

## 2. 判定
- **733-ok**：3/3 目标 ≥2/3 严格成功 + JSON/MD + check_status_numbers；**partial**：不足/桌面不可用（记录逐目标诊断）。
