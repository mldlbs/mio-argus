# M725 预注册（LibreOffice Writer 跨应用 live screenshot-only round 2：`拼写`、`打印` 各 3 trials；冻结 M687 全屏滑窗 + 通用窗口/float32 像素反馈；0 训练）

> 日期：2026-12-29（M724：Writer `查找与替换` 3/3 严格成功、`直接导出为 PDF` 0/3；本步测试 Writer `拼写`/`打印` 两目标，判断跨应用成功是否目标相关）
> - `experiments/computer_use/m725_live_screenshot_writer_round2.py`（0 训练/0 采集；桌面探测失败 abort；冻结 M687 197k 全屏滑窗 raw_max stride 128×96；决策不用 UIA；仅自己 soffice 进程/temp profile 清理）：
>   1. 目标 = **`拼写`**（M679 Writer main Button [572,48,33,35]）与 **`打印`**（Button [177,48,33,35]），各 3 trials。
>   2. 同 M724：临时 UserInstallation `soffice --writer --norestore --nologo`→等 SALFRAME→关模板模态（若有）→聚焦/最大化→等 2s→鼠标 (1280,720)→真实截图保存→UIA GT（角色 {Button,MenuItem}，仅离线）→冻结 M687 滑窗预测→点击→等 1.2s→通用反馈：新可见 soffice 窗口（非主窗、标题非空、非 tooltip）或 float32 pd_after>0.01→Esc→鼠标中性→等 0.8s→无新窗且 float32 pd_restore<0.05。
>   3. 严格成功 = pred_in_gt 且 opened 且 restored；另报 operational；输出 JSON/MD；判据 `725-ok` = 2/2 目标 ≥2/3 严格成功；否则 partial 并记录 Writer 目标相关边界；0 训练/0 采集；不宣称 10¹⁰。

## 1. 边界
- 仅 live 评估（0 训练/0 采集）；仅自己 soffice 进程/temp profile；不触碰 explorer/GIMP/QGIS。

## 2. 判定
- **725-ok**：2/2 目标 ≥2/3 严格成功 + JSON/MD + check_status_numbers；**partial**：不足/桌面不可用。
