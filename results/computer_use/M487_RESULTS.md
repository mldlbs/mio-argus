# M487 结果：同任务大 VLM 基线可行性只读检查 **487-feasibility-ok**——本地 Qwen3-VL-8B-Instruct 4-bit 权重 17.55GB 在缓存、RTX 3060 12.88GB（空闲 11.79GB）、transformers 4.51.3/bitsandbytes 0.50.2/accelerate 1.15.0 可用；feasible

> 日期：2026-12-23（今日训练 2.1/600 分钟；采集 2 cap null）　预注册：`M487_PREREG.md`（487-feasibility-ok = 明确 feasible/not 与证据）
> 成本：**0 训练、0 采集**（只读检查，不加载模型）。

---

## 1. 结果（只读：扫描 HF 缓存、torch.cuda device query、nvidia-smi、包版本、脚本存在性、磁盘）

| 检查项 | 结果 |
|---|---|
| 模型 | `Qwen/Qwen3-VL-8B-Instruct`（m226/m223 同款，4-bit nf4 bitsandbytes 加载，`TRANSFORMERS_OFFLINE=1`） |
| 本地权重缓存 | **存在**：`C:\Users\gf191\.cache\huggingface\hub\models--Qwen--Qwen3-VL-8B-Instruct`（**17.55 GB**） |
| GPU | NVIDIA GeForce RTX 3060，总显存 12.88GB，**空闲 11.79GB**（nvidia-smi 10016 MiB free） |
| 依赖（audit_env） | torch 2.11.0+cu128、transformers **4.51.3**、bitsandbytes **0.50.2**、accelerate 1.15.0、Pillow 12.3.0；vllm 未装（用 transformers 路径） |
| 现有脚本 | `m226_teacher_server.py`、`m223_fanout_v2_8b.py`、`m226_8b_semantic_teacher.py` 均存在 |
| **feasible_now** | **true**；issues []；verdict **487-feasibility-ok** |
- 结果 JSON：`results/computer_use/m487_vlm_baseline_feasibility.json`。

## 2. 边界

- 只读可行性检查；未加载模型/未推理；证明“可以跑”，但未测实际单图延迟/显存峰值。

## 3. 下一步（`M488`：同任务大 VLM 零样本基线（Qwen3-VL-8B 4-bit）——M5-V 四类别固定留出/live 截图 4 对/类=16 对；blocking-instrument；0 训练/0 采集）

- 预注册草案：模型 `Qwen/Qwen3-VL-8B-Instruct` 4-bit（transformers/bitsandbytes，`TRANSFORMERS_OFFLINE=1`，加载一次），对 M5-V 四类别（Inkscape/Scribus/Blender/GIMP）各取 **4 个留出/live 配对**（来自各自 manifest 的 task%5==0 步或 live 步：PNG + target 原生单位 + step/key 信息）；prompt 给应用/任务说明与目标值（如“single object; each arrow key/dose changes position by step units; target is T; reply with only the integer number of keys (can be negative) needed to reach target”）；解析输出整数为 dose；报告每类别/合计的与真实 dose 的 exact/hit±1、平均绝对误差（键）与无效输出数，对照 127k 策略（离线 exact/near 等）；**判定 488-measurement-ok = 4 类别 × 4 对全部推理并保存 JSON**；`results/computer_use/m488_vlm_same_task_baseline.json` + `M488_RESULTS.md`；0 训练/0 采集；stop_rule ≤25 分钟、仅本地离线模型、不联网。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-23 | v1.0 | M487：同任务大 VLM 基线可行性只读检查 **487-feasibility-ok**（Qwen3-VL-8B-Instruct 4-bit 权重 17.55GB 在缓存、RTX 3060 空闲 11.79GB、transformers 4.51.3/bitsandbytes 0.50.2/accelerate 1.15.0 可用；不加载模型；0 训练/0 采集）；下一步 M488 16 对同任务零样本基线 |
