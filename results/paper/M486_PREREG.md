# M486 预注册（主命题证据对照复核——只读分析；0 训练/0 采集）

> 日期：2026-12-23（今日训练 2.1/600 分钟；采集 2、cap null；本步 **0 训练、0 采集**，只读分析；墙钟 ≤15 分钟）
> 背景：训练冲刺（M437–M453）、live best 检查点（M454–M458）、独立折（M459）、成本（M460）、任务类型扩展（M463–M484）收口后，重新对照原始 MioArgus 主命题，列出已达成证据、缺口与下一步优先级，避免继续无方向扩展。
> `moves:` 主命题对齐：原始目标 vs 现有证据差距分析（只读；0 采集）。
> `expected_delta:` 写出 `results/paper/M486_CLAIM_GAP_ANALYSIS.md` + `results/computer_use/M486_RESULTS.md`：已达成项（4 类别 v1 120/120 live strong；best 检查点 40/40 live strong；x+z 联合单策略 live 20/20；旋转非对称 live 9/10；成本 GPU 0.38–0.49ms/CPU 0.84–1.10ms vs 8B 39,334–50,314×/17,328–22,684× 前向 only；参数 127,009=1/62,988；QGIS 8B 对照 51/175 vs 97.71% 等）与缺口（真实 10¹⁰ 通用模型同任务端到端基线缺失、任务模板单一且旋转有剩余差距、实际 127k 非 10⁸ 口径、成本仅前向且端到端未测、跨应用多模板未验证、小 n/单机/seed 方差/折0 乐观、KiCad/FreeCAD/QGIS 边界）；**判定 486-ok = 分析文档写出且 check_status_numbers 通过**；0 训练/0 采集。
> `stop_rule:` 只读分析/文档（0 训练、0 采集、不启动应用）；不改既有结果 JSON；不重训 Florence；≤15 分钟。

## 1. 判定（锁定）
- **486-ok**：`M486_CLAIM_GAP_ANALYSIS.md` 与 `M486_RESULTS.md` 写出，`check_status_numbers.py` 通过；
- **partial**：缺项；**fail**：无法完成。

## 2. 边界
- 只读分析；0 live/0 训练/0 采集。
