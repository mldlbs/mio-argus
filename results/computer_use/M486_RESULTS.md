# M486 结果：主命题证据对照复核 **486-ok**——已达成（120/120、40/40、20/20、9/10、成本 4–5 万× 前向）与关键缺口（缺同任务 10¹⁰ 大模型基线、端到端成本、任务模板单一、~10⁵ 口径）；只读分析，0 训练/0 采集

> 日期：2026-12-23（今日训练 2.1/600 分钟；采集 2 cap null）　预注册：`M486_PREREG.md`（486-ok = 分析文档写出且 check_status_numbers 通过）

## 1. 完成内容
- 写出 `results/paper/M486_CLAIM_GAP_ANALYSIS.md`：
  - **已达成**：M5-V 四类别 v1 120/120 live strong（150 步）；best 检查点 40/40 live strong（61 步）；x+z 联合单策略 live 20/20 strong；旋转非对称 live 9/10 strong；独立折范围（Inkscape 0.53–1.92、Scribus 0.09–0.30、Blender 0.0003–0.0005、GIMP 0.07–0.24）；M460 前向成本 GPU 0.379–0.485ms/CPU 0.842–1.102ms vs 8B slow-arm 39,334–50,314× GPU / 17,328–22,684× CPU，参数 127,009=1/62,988；QGIS 8B 对照 51/175 vs 97.71%。
  - **缺口**：① 缺真实 10¹⁰ 通用模型同任务端到端基线（仅 QGIS 8B screenshot-only 对照）；② 任务族单一移动模板，旋转仍有差距且 5° 网格未改善；③ 实际策略 127,009（~10⁵）不是 10⁸ 口径；④ 成本仅模型前向，端到端未测，活跃步 1/100 不稳；⑤ 小样本 live/单机/CUDA 方差/折0 乐观；⑥ 跨类别零样本不成立、跨应用多模板未验证、KiCad/FreeCAD/QGIS 边界；⑦ 环境反馈两种形态需分开表述。
  - **优先级**：P0 同任务大模型基线（先只读检查本地 Qwen3-VL-8B 权重/服务可用性）；P1 端到端成本测量；P2 泛化扩样（新任务类型/扩大 live）；P3 论文口径收口。
- 结论：证据强支持 ~10⁵ 像素策略 + 外部校验在 4 应用 + 多任务模板 live 强通过且前向成本 4–5 万×；尚不能宣称“匹配 10¹⁰ 通用模型效果”或“端到端 1/100”。
- `results/paper/GOAL_MILESTONES.md` v2.03；报告 changelog v2.31；判定 **486-ok**：`check_status_numbers.py` 通过。

## 2. 边界
- 只读分析；未改既有结果 JSON；0 训练/0 采集。

## 3. 下一步（`M487`：同任务大模型基线可行性只读检查——本地 Qwen3-VL-8B 权重/服务/显存；0 训练/0 采集）
- 预注册草案：只读检查 `m226_teacher_server.py` / `m223_fanout_v2_8b.py` 的模型加载路径/配置、本地模型权重与缓存是否存在、GPU 显存余量、transformers/vllm 等依赖；判断是否可在本地离线运行 Qwen3-VL-8B（或可达的最大本地 VLM）对 M5-V 任务截图做 pred_x/dose 基线；输出 `results/computer_use/m487_vlm_baseline_feasibility.json` + `M487_RESULTS.md`；**判定 487-feasibility-ok = 明确 feasible/not 与命令计划**；0 训练/0 采集。

## 4. 变更记录
| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-23 | v1.0 | M486：主命题证据对照复核 **486-ok**（M486_CLAIM_GAP_ANALYSIS.md：已达成 vs 缺口 + P0 同任务大模型基线/P1 端到端成本/P2 泛化/P3 论文口径；只读；0 训练/0 采集） |
