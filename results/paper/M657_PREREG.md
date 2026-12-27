# M657 预注册（预训练骨干路线：Florence-2-base 冻结视觉编码器特征 + 轻量读数器预测像素位移；训练域 521 样本 / GIMP seed60/61/62 离线评估；0 采集；用户已授权）

> 日期：2026-12-27（用户已授权：本地 00:00–07:00 免授权/限制全开 + 本次明确“授权”；本步执行预训练骨干路线，允许 >1e8 参数量与离线缓存预训练权重）
> 背景：小模型路线（five_12345 68.5M live 37/60=0.617；训练/推理改造路线全关闭）已到边界；剩余选项需预训练骨干。环境探测：离线无网络（下载 torchvision 权重失败 DNS），本地 HF 缓存有 **microsoft/Florence-2-base**（0.23B，vision tower DaViT 24×24×1024 raw features；system python transformers 5.15.1 原生 Florence2 加载成功，tf32/fp16 on RTX 3060 12GB）与 Qwen3-VL-8B-Instruct（8B，12GB 仅可 4-bit，较慢）；本步先用 Florence-2-base 冻结特征检验预训练视觉表征能否突破小模型边界。
> - `experiments/computer_use/m657_florence2_features_readout.py`（system python，离线 HF_HUB_OFFLINE=1）：
>   1. 加载本地 Florence-2-base 缓存（`Florence2ForConditionalGeneration` fp16 cuda eval；冻结全部权重；仅用 `model.model.vision_tower`/`get_image_features` 的 `last_hidden_state` [B,1024,24,24] DaViT raw 特征）；每图像特征 = 空间 mean + std 池化 → 2048 维；
>   2. 训练域：`expanded_seed63_manifest.json` 521 样本（硬断言 n=521、无 gimp、帧存在；GIMP 绝不参与训练）；每样本 pair 特征 = [f_cur, f_tgt, f_cur−f_tgt]（6144 维），目标 `d_norm`（归一化位移，1/392 宽）；在线不做翻转（plain）；
>   3. 读数器（两个预注册变体，均只训练读数器）：**主：MLP 6144→512 ReLU→1**（Adam lr1e-3、weight_decay 1e-4、batch 32、300 epochs、MSE，seed0 固定）；**副：闭式岭回归**（特征标准化后 λ=1.0 固定，无 CV）；不调参/不做超参搜索；
>   4. GIMP seed60/61/62 三套离线留出（各 20 任务，eval-only 不调参；d_true 与 px_per_key 数据构造同 M624/M633/M636）：用冻结 Florence 特征 + 训练好的读数器预测 d_pred（plain），报告视觉 px MAE/max、键当量 MAE、≤1 键率、key MAE 未 clamp、clamp ±15 exact/hit±1/MAE；
>   5. 记录：Florence vision_tower 参数量、总参数量（明确可能 >1e8，用户授权开放）、特征提取耗时、读数器训练耗时、GPU 内存；输出 `results/computer_use/m657_florence2_features_readout.json`；
> - **判定 657-ok = Florence 特征提取 + 两读数器训练 + GIMP 三套评估 + JSON/MD + check_status_numbers 通过**；0 采集；GIMP 留出零训练/零调参；若 Florence 冻结特征 + 读数器在三套离线集上优于 five_12345（视觉与 ≤1 键）则后续预注册 live 验证/融合；若不及则记录预训练骨干（Florence-2-base 零微调冻结特征）负结果并记录剩余为 Qwen3-VL-8B 4-bit 或新任务族/边界；不宣称 H' 已解。

## 1. 判定（锁定）
- **657-ok**：特征提取 + 两读数器训练 + GIMP 三套评估完成 + JSON/MD + check_status_numbers 通过；
- **partial**：缺项；**fail**：加载/特征/训练失败。

## 2. 边界
- 用户已授权预训练骨干（>1e8 允许）；GIMP 留出仅评估零训练/零调参；68.5M 小模型记录保留；10¹⁰ 未测；不宣称 H' 或任意界面已解。
