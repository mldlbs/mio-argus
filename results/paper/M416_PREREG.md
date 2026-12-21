# M416 预注册（三类别 127k 像素策略本地推理成本/latency blocking-instrument 测量；0 训练/0 采集）

> 日期：2026-12-21（今日训练 1.9/600 分钟；采集 3、cap null；本步 **0 训练、0 采集**）；离线 ≤10 分钟
> 背景：M5-V 已有三个非地图类别 live 各 30/30（Inkscape 30/30 + Scribus 30/30 + Blender 30/30 = 90/90，113 步），策略均为 127,009 参数 single-head 像素策略。研究声明涉及 ~1/100 成本；本步为 blocking-instrument（成本格 G5 / 声明可追溯性）：在固定真实 392×248 截图上测三策略**单步模型前向推理延迟**（GPU 与 CPU），与既有 8B 基线（M135 同会话 Qwen3-VL-8B 4-bit slow-arm median 19,089 ms；M5_LATENCY 12.5 s/task）及参数量比对照。
> `moves:` 研究声明可追溯性：测量三类别 127k 像素策略本地推理成本/latency，对照 8B 通用模型成本（成本格 blocking-instrument）。
> `expected_delta:` 加载三个检查点（Inkscape `policy_single_head_v7_m396.pt` x_norm400；Scribus `policy_scribus_v1_m405.pt` x_norm400；Blender `policy_blender_v1_m412.pt` x_norm20）与各自 manifest 前 8 个有效 PNG（392×248）；每策略在 GPU（若可用）与 CPU 上：batch=1 单步前向 warmup 20 次 + 计时 200 次（GPU 每步 torch.cuda.synchronize，time.perf_counter），报告 median/p95/mean ms；另测 batch=8 吞吐（warmup 10 + 计时 50，报告每样本 ms）；记录参数量、device、torch 版本、CUDA 可用性；计算与 8B 基线比值（19,089 ms、12.5 s/task；仅模型前向，不含截图/动作/校验，条件说明）及参数量比（127,009 vs ~8e9）；保存 `results/computer_use/m416_inference_cost.json` + `M416_RESULTS.md`；**仅测量报告（blocking-instrument，无阈值判定）**；0 训练/0 采集；不联网。
> `stop_rule:` 一次离线测量 ≤10 分钟，0 训练/0 采集；仅使用既有检查点/manifest/PNG；不启动 GUI/live、不联网、不修改数据；保存结果；不重训 Florence。

## 1. 判定（锁定）
- **measurement-ok**：三策略 GPU/CPU batch1 median/p95/mean 与 batch8 吞吐全部产出 + 比值与参数量比记录；
- **fail**：任一检查点/数据缺失或测量异常。

## 2. 边界
- 仅模型前向推理延迟（不含截图/预处理/键鼠动作/外部校验/应用启动）；离线测量；不宣称端到端总成本；不重训 Florence。
