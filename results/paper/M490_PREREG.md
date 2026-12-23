# M490 预注册（同任务大 VLM 校准/few-shot 基线——Qwen3-VL-8B 4-bit，同 M488 16 对 + 每类 2 个 worked examples；blocking-instrument；0 训练/0 采集）

> 日期：2026-12-23（今日训练 2.1/600 分钟；采集 2、cap null；本步 **0 训练、0 采集**，blocking-instrument 离线推理；墙钟 ≤25 分钟）
> 背景：M488 零样本 Qwen3-VL-8B（16 对 M5-V 留出对）仅 exact 0.0625、hit±1 0.125、MAE 13.0 键，但 prompt **无校准/few-shot 示例**；本步在同一 16 对上给**每类别 2 个 worked examples**（来自非留出任务 task%5!=0：截图 + 明确说明该例 current x / target / step / 正确整数 dose 与计算规则），再问同一 query，检验差距是否来自提示/校准而非模型能力；其余同 M488（同一模型/同一 16 对/同零样本解析与截断）。
> `moves:` 主命题 P0 加强：校准/few-shot Qwen3-VL-8B 同任务 16 对基线与零样本对照（0 采集）。
> `expected_delta:` 写出 `results/computer_use/m490_vlm_calibrated_baseline.json` + `M490_RESULTS.md`：16 行预测（同 M488）+ 每类别/总 exact/hit±1/MAE/无效数 + 与 M488 零样本对照（0.0625/0.125/13.0）及耗时；**判定 490-measurement-ok = 16 对全部推理并保存 JSON**；0 训练/0 采集；本地离线模型、不联网。
> `stop_rule:` ≤25 分钟；0 训练/0 采集；仅本地 `Qwen/Qwen3-VL-8B-Instruct`（`TRANSFORMERS_OFFLINE=1`，系统 Python transformers 5.15.1）；每行写增量 JSON；不启动应用；不重训 Florence。

## 1. 判定（锁定）
- **490-measurement-ok**：16 对全部推理并保存 JSON（含失败/无效记录）；
- **partial**：部分完成；**fail**：无法完成/无法加载模型。

## 2. 边界
- few-shot（每类 2 例）而非权重更新；examples 来自同应用非留出任务；样本仍为 16 对；8B 级非 10¹⁰；模型前向条件。
