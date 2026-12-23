# M495 预注册（P3 主命题诚实口径摘要——报告 §1 顶部插入“当前诚实口径摘要”；只读文档；0 训练/0 采集）

> 日期：2026-12-23（今日训练 2.1/600 分钟；采集 2、cap null；本步 **0 训练、0 采集**，只读文档更新；墙钟 ≤10 分钟）
> 背景：P0（M488/M490 同任务大 VLM 基线）与 P1（M492 端到端成本）收口后出现多项关键口径更正（实际参数 127,009≈10⁵ 非 10⁸；端到端 12.92–41.85s/task 与 8B 同量级、非 1/100，仅模型前向 39k–50k×；VLM 零/few-shot 1/16 exact 且无像素标定/8B 非 10¹⁰）；需在报告 §1 顶部加诚实口径摘要，防止误读。
> `moves:` 主命题 P3 口径收口：在 `M5_REAL_GUI_REPORT.md` §1 顶部插入“2026-12-23 诚实口径摘要”块（参数/成功数/折间范围/成本分开/VLM 基线/边界）；只读文档。
> `expected_delta:` `M5_REAL_GUI_REPORT.md` §1 顶部新增摘要块（127,009 参数≈10⁵、1/62,988 of 8B；M5-V v1 120/120 + best 40/40 + joint x+z 20/20 + 旋转非对称 9/10；折间范围 Inkscape 0.53–1.92、Scribus 0.09–0.30、Blender 0.0003–0.0005、GIMP 0.07–0.24；前向 GPU 0.379–0.485ms 39,334–50,314× vs 端到端 12.92–41.85s/task 同量级非 1/100；同任务 Qwen3-VL-8B 4-bit 零/few-shot 1/16 exact，16 对，无像素标定、8B 非 10¹⁰；边界：单模板、旋转残余/5° null、无跨类零样本、KiCad/FreeCAD/QGIS 边界、小样本 live、折0 偏乐观）；changelog v2.40；`GOAL_MILESTONES.md` v2.12；`results/computer_use/M495_RESULTS.md`；**判定 495-ok = 报告摘要块写入且 check_status_numbers 通过**；0 训练/0 采集。
> `stop_rule:` 只读文档（0 训练、0 采集、不推理、不启动应用）；不改既有结果 JSON；≤10 分钟。

## 1. 判定（锁定）
- **495-ok**：摘要块写入、changelog v2.40、GOAL v2.12、M495_RESULTS 写出、check_status_numbers 通过；
- **partial**：缺项；**fail**：无法完成。

## 2. 边界
- 只读文档收口；0 训练/0 采集/0 推理。
