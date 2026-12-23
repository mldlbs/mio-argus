# M489 结果：同任务 VLM 基线收口 **489-ok**——报告新增 §6.2.9，M486 缺口分析更新 P0 第一步完成；只读文档，0 训练/0 采集

> 日期：2026-12-23（今日训练 2.1/600 分钟；采集 2 cap null）　预注册：`M489_PREREG.md`（489-ok = 文档更新且 check_status_numbers 通过）

## 1. 完成内容
- `results/paper/M5_REAL_GUI_REPORT.md` 新增 **§6.2.9 同任务大 VLM 零样本基线（M488）**：Qwen3-VL-8B-Instruct 4-bit，16 对 M5-V 留出对；总体 dose exact 0.0625（1/16）、hit±1 0.125（2/16）、MAE 13.0 键；分类 MAE Inkscape 18.5 / Scribus 15.5 / Blender 3.75 / GIMP 14.25；总 37.2s（加载 19.1s，alloc 6.4GB）；对照 127k 像素策略（exact 0.70–1.0）；边界：零样本无像素→单位标定、8B 级非 10¹⁰、16 对小样本、常输出 ±max_keys 端点；附 audit_env 4.51.3 不支持 Qwen3VL、使用系统 Python 5.15.1 注记。
- `results/paper/M486_CLAIM_GAP_ANALYSIS.md` 追加 §5 更新：P0 第一步完成（同任务 8B 零样本基线已量化），明确残余边界（10¹⁰ 级/标定 few-shot/更大样本）；P1/P2/P3 仍未做。
- `GOAL_MILESTONES.md` v2.06；报告 changelog v2.34；判定 **489-ok**：`check_status_numbers.py` 通过。

## 2. 边界
- 只读文档；未改既有结果 JSON；0 训练/0 采集/0 推理。

## 3. 下一步候选
- P1 端到端成本测量（四类别各选 1–3 个 live 任务记录 task_seconds 含启动/截图/前向/按键/校验/保存；需 live 评测，0 采集）；
- 或 P0 加强：给标定提示/few-shot 的 Qwen3-VL-8B 基线与零样本对比（blocking-instrument 离线，~1 分钟/16 对）；10¹⁰ 级本地不可得则记录边界；
- 或维护健康检查。

## 4. 变更记录
| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-23 | v1.0 | M489：同任务 VLM 基线收口 **489-ok**（报告 §6.2.9 + M486 §5 更新 + GOAL v2.06 + changelog v2.34；只读；0 训练/0 采集） |
