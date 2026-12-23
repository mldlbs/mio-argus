# M491 结果：VLM few-shot 零结果收口 **491-ok**——报告 §6.2.9 追加 M490 对照，M486 更新；只读文档，0 训练/0 采集

> 日期：2026-12-23（今日训练 2.1/600 分钟；采集 2 cap null）　预注册：`M491_PREREG.md`（491-ok = 文档更新且 check_status_numbers 通过）

## 1. 完成内容
- `results/paper/M5_REAL_GUI_REPORT.md` §6.2.9 追加 **M490 few-shot 对照**：同 16 对 M5-V 留出对，每类 2 worked examples；总体 exact 0.0625、hit±1 0.125、MAE 14.5625 键（零样本 M488 13.0 → 未改善）；分类 MAE Inkscape 20.0 / Scribus 15.5 / Blender 6.25 / GIMP 16.5；总 43.2s（加载 16.8s）；模型仍输出 −15 端点；结论“差距非简单缺示例”，但未给显式像素→单位标定且 8B 非 10¹⁰、16 对小样本。
- `results/paper/M486_CLAIM_GAP_ANALYSIS.md` §5 追加 M490 更新，保持 P0 残余边界准确。
- `GOAL_MILESTONES.md` v2.08；报告 changelog v2.36；判定 **491-ok**：`check_status_numbers.py` 通过。

## 2. 边界
- 只读文档；未改既有结果 JSON；0 训练/0 采集/0 推理。

## 3. 下一步候选
- P1 端到端成本测量（live 任务 task_seconds 含启动/截图/前向/按键/校验/保存；需 live 评测，0 采集）；或维护健康检查；或转论文口径收口（P3）。

## 4. 变更记录
| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-23 | v1.0 | M491：VLM few-shot 零结果收口 **491-ok**（报告 §6.2.9 追加 M490 + M486 §5 更新 + GOAL v2.08 + changelog v2.36；只读；0 训练/0 采集） |
