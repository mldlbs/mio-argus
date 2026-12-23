# M500 预注册（同任务大 VLM 显式标定基线——Qwen3-VL-8B 4-bit，同 M488 16 对 + 每类显式像素→原生单位线性标定公式；blocking-instrument；0 训练/0 采集）

> 日期：2026-12-23（今日训练 2.1/600 分钟；采集 2、cap null；本步 **0 训练、0 采集**，blocking-instrument 离线推理；墙钟 ≤25 分钟）
> 背景：M488 零样本 / M490 few-shot 均未给显式像素→原生单位标定（模型大量输出 ±max_keys 端点，dose exact 1/16、MAE 13.0/14.56 键）；本步在同一 16 对 M5-V 留出对（task%5==0）上，从**非留出训练任务**（task%5!=0）的 PNG 检测对象中心像素 p 与记录的原生 x 拟合每类别线性标定 `x ≈ a*p + b`（记录 R²/MAE/样本数），将该**显式标定公式**写入 prompt（不做权重更新、不泄漏留出任务 x），其余解析/截断/指标同 M488。
> `moves:` 主命题 P0 加强：显式像素→原生单位标定 prompt 的 Qwen3-VL-8B 同任务 16 对基线，对照零样本 M488 / few-shot M490（0 采集）。
> `expected_delta:` 写出 `results/computer_use/m500_vlm_explicit_calibration.json` + `M500_RESULTS.md`：每类别标定拟合（a,b,R²,MAE,n）+16 行预测 + 每类别/总 exact/hit±1/MAE/无效数 + 与 M488（0.0625/0.125/13.0）和 M490（0.0625/0.125/14.56）对照 + 耗时；**判定 500-measurement-ok = 16 对全部推理并保存 JSON**；0 训练/0 采集；本地离线模型、不联网。
> `stop_rule:` ≤25 分钟；0 训练/0 采集；仅本地 `Qwen/Qwen3-VL-8B-Instruct`（`TRANSFORMERS_OFFLINE=1`，系统 Python transformers 5.15.1）；每行写增量 JSON；不启动应用；不重训 Florence。

## 1. 判定（锁定）
- **500-measurement-ok**：16 对全部推理并保存 JSON（含失败/无效记录）；
- **partial**：部分完成；**fail**：无法完成/无法加载模型。

## 2. 边界
- 标定系数来自非留出训练任务 PNG 颜色检测拟合（粗线性、类别级、非逐任务；颜色检测噪声如 Inkscape MAE ~2.5 units）；prompt 仍要求模型从像素视觉读取对象位置；8B 级（4-bit）非 10¹⁰；16 对小样本；未权重微调。
