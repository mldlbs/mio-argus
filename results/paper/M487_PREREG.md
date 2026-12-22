# M487 预注册（同任务大模型基线可行性只读检查——本地 Qwen3-VL-8B 4-bit 权重/缓存/显存/依赖；0 训练/0 采集）

> 日期：2026-12-23（今日训练 2.1/600 分钟；采集 2、cap null；本步 **0 训练、0 采集**，只读检查；墙钟 ≤10 分钟）
> 背景：M486 指出最大缺口是“同任务真实大模型基线”；本步只读检查本地离线大 VLM（m226/m223 使用的 Qwen3-VL-8B-Instruct 4-bit）是否具备运行条件（权重缓存、GPU 显存、依赖包、现有 teacher server 脚本/命令），判断能否对 M5-V 任务截图做同任务 pred_x/dose 基线，并给出下一步精确命令计划。
> `moves:` 主命题 P0：同任务大 VLM 基线可行性只读检查（0 采集）。
> `expected_delta:` 写出 `results/computer_use/m487_vlm_baseline_feasibility.json` + `M487_RESULTS.md`：模型 ID/加载方式、HF 缓存权重是否存在及大小、GPU 名称/总显存/空闲显存（仅 device query 不加载模型）、audit_env 依赖（transformers/torch/bitsandbytes 版本）、teacher server 脚本状态、feasible 结论 + 具体下一步命令/任务设计草案；**判定 487-feasibility-ok = 明确 feasible/not 与证据**；0 训练/0 采集。
> `stop_rule:` 只读（0 训练、0 采集；不加载模型/不做推理；不启动应用）；不改既有结果 JSON；不重训 Florence；≤10 分钟。

## 1. 判定（锁定）
- **487-feasibility-ok**：写出可行/不可行结论及权重/显存/依赖证据与下一步计划；
- **partial**：缺项；**fail**：无法检查。

## 2. 边界
- 只读可行性检查；0 训练/0 采集/不加载模型。
