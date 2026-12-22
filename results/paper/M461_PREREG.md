# M461 预注册（纠偏后最终综合——报告补 M437–M460 训练冲刺/折间范围/live 40 任务/最终成本/边界；只读文档；0 训练/0 采集）

> 日期：2026-12-22（今日训练 187.9/600 分钟；采集 0、cap null；本步 **0 训练、0 采集**，只读文档综合；墙钟 ≤10 分钟）
> 背景（纠偏收口）：M437–M460 完成了训练批消融、四类别 best 检查点 live 验证（40/40 strong）、独立折验证（折2 显示折0 偏乐观）与最终检查点成本复测（模型前向 only）；本步把这些证据与边界一次性写入 `M5_REAL_GUI_REPORT.md`，防止后续引用继续使用单一折0 极值或“10⁸ 参数”误口径。
> `moves:` 纠偏收口：报告正文新增 M5-V 训练冲刺与纠偏验证综合小节（折间范围、live 40/40、最终成本、边界口径）；只读文档。
> `expected_delta:` `results/paper/M5_REAL_GUI_REPORT.md` 新增 §6.2（折0/折2 范围：Inkscape 0.53–1.92、Scribus 0.09–0.30、Blender 0.0003–0.0005、GIMP 0.07–0.24；best 检查点 live 4×10=40/40 strong；成本 M460 GPU 0.38–0.49ms/CPU 0.84–1.10ms vs 8B 39k–50k×、参数 127,009=1/62,988；边界：单一 move-to-target 任务模板、Inkscape 方差、127,009(~10⁵) vs 10⁸ 口径、模型前向 only、折0 选择偏差）；更新 `GOAL_MILESTONES.md` v1.78；写 `results/computer_use/M461_RESULTS.md`；**判定 461-ok = 报告/里程碑/结果文档更新且 `check_status_numbers.py` 通过**；0 训练/0 采集。
> `stop_rule:` 只读文档（0 训练、0 采集、不启动应用）；不改既有结果 JSON；不重训 Florence；≤10 分钟。

## 1. 判定（锁定）
- **461-ok**：报告 §6.2 写入、GOAL_MILESTONES 更新、M461_RESULTS 写出、check_status_numbers 通过；
- **partial**：缺项；**fail**：无法完成。

## 2. 边界
- 只读文档综合；0 live/0 训练/0 采集。
