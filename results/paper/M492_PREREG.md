# M492 预注册（端到端 live 任务成本拆解——从已完成 live eval JSON 提取 task 墙钟，对照前向/8B；只读分析；0 训练/0 采集）

> 日期：2026-12-23（今日训练 2.1/600 分钟；采集 2、cap null；本步 **0 训练、0 采集**，只读成本分析（blocking-instrument cost synthesis）；墙钟 ≤10 分钟）
> 背景（M486 P1 缺口）：M460 只测了模型前向（0.38–0.49ms），端到端成本未系统化；本步**不重复 live 运行**，而是从已完成 best 检查点 live eval JSON（M454/455/456/457/458）与 v1 live JSON（M397–M399/M406–M408/M413–M414/M422–M424）提取 `meta.seconds` 与 `summary.n/total_steps`，计算每类别端到端每任务秒数、每步秒数、模型前向占比（用 M460 前向中位），并与既有 8B 基线（M5_LATENCY 12.5 s/task；M135 slow-arm 19,089 ms/call）对照；明确“前向 1/100”与“端到端非 1/100”的口径差异。
> `moves:` 主命题 P1 端到端成本：从既有 live eval JSON 拆解每任务墙钟与前向占比（只读；0 采集）。
> `expected_delta:` 写出 `results/computer_use/m492_end_to_end_cost.json` + `M492_RESULTS.md`：每类别 best 检查点端到端 per_task_s（Inkscape M458 18.25、Scribus M455 12.92、Blender M457 34.23、GIMP M454 41.85）、v1 范围、每任务步数、前向每任务估算 ms 与占比（~0.001–0.005%）、vs 12.5s/19.089s 8B 口径（端到端 1.0–3.3× 而非 1/100）；**判定 492-measurement-ok = 4 类别端到端/占比/vs 8B 表与证据完成且 JSON/MD 保存**；0 训练/0 采集。
> `stop_rule:` 只读分析（0 训练、0 采集、不启动应用、不加载模型）；不改既有结果 JSON；不重训 Florence；≤10 分钟。

## 1. 判定（锁定）
- **492-measurement-ok**：4 类别端到端 per-task 秒、前向占比、vs 8B 对照与边界写入 JSON/MD；
- **partial**：缺项；**fail**：无法完成。

## 2. 边界
- 端到端秒数取自既有 live eval JSON 的整轮 meta.seconds / n（含脚本开销、生成/启动/等待/校验/保存，非纯人工操作）；前向占比用 M460 中位；8B 基线为既有不同任务/配置，仅量级对照；不宣称端到端 1/100。
