# M657 结果：预训练骨干路线——Florence-2-base 冻结特征 + 读数器 **657-ok（离线负结果）**——冻结 Florence-2-base（0.23B，含 90.4M DaViT 视觉塔）特征 + MLP/岭回归读数器在 GIMP 三套离线留出表现差（MLP 视觉 29.0–33.5 px、≤1 键 0；ridge 5.5–6.7 px、≤1 键 0）；远差于 five_12345 基线 0.263–0.374 px；0 采集/0 正式训练

> 日期：2026-12-27（用户已授权预训练骨干路线；允许 >1e8 参数；离线缓存 Florence-2-base；RTX 3060 12GB）　预注册：`M657_PREREG.md`（657-ok = 特征提取 + 两读数器训练 + GIMP 三套评估 + JSON/MD + check_status_numbers）
> 成本：**0 采集，0 H' 正式训练**；GPU 推理/读数器训练 ~63.9s（Florence 特征提取 878 图 51.8s；MLP 9.45s；ridge 1.29s；GPU 内存 0.57GB）；参数量：Florence 总 231,414,016（视觉塔 90,368,000）+ MLP 读数器 2,360,321 = 233,774,337（>1e8 边界，已授权）。

## 1. 结果（`experiments/computer_use/m657_florence2_features_readout.py` → `results/computer_use/m657_florence2_features_readout.json`）

- 实现：audit_env（system Python 3.12 / torch 2.11 cu128 / transformers 4.51.3）；本地缓存 remote-code Florence-2-base（模型权重全部正确加载；`from timm.layers import DropPath, trunc_normal_` 用轻量 shim 提供，已提交至 `experiments/computer_use/timm_stub/`，离线无 timm 安装）；图像 768×768 CLIP 归一化；冻结 `model._encode_image` 得 [B,577,768] token 特征 → 空间 token mean+std 池化 1536 维/图；pair=[cur,tgt,cur−tgt] 4608 维；训练域 `expanded_seed63_manifest.json` 521 样本（硬断言无 gimp）；GIMP seed60/61/62 离线留出（各 20 任务，eval-only 不调参）。
- 读数器：主 MLP 4608→512 ReLU→1（Adam lr1e-3 wd1e-4 batch32 300ep MSE seed0；训练末 loss 1.5e-5，明显过拟合）；副 ridge λ=1.0 闭式解。

| 读数器（GIMP 离线，n=20/套） | 视觉 MAE px（seed60/61/62） | 键当量 MAE | ≤1 键率 | clamp hit±1 / MAE |
|---|---:|---:|---:|---:|
| Florence-MLP（主） | **30.62 / 33.49 / 28.98** | 145.7 / 158.7 / 132.6 | 0.00 / 0.00 / 0.00 | 0.20/13.90 · 0.25/15.50 · 0.45/11.60 |
| Florence-ridge | **5.51 / 6.51 / 6.67** | 26.6 / 30.8 / 30.8 | 0.00 / 0.00 / 0.00 | 0.20/13.90 · 0.25/14.85 · 0.45/11.25 |
| 对照 five_12345（68.5M 小模型 TTA） | **0.280 / 0.263 / 0.374** | 1.358 / 1.224 / 1.699 | 0.50 / 0.50 / 0.30 | 0.80/0.70 · 0.85/0.50 · 0.75/0.80 |

- **诚实结论**：
  1. **Florence-2-base 冻结全局池化特征 + 轻量读数器无法解决细粒度像素定位**：MLP 过拟合训练域（300ep loss 1.5e-5）后在 GIMP 崩溃（29–33 px）；ridge 稳定但也仅 5.5–6.7 px、≤1 键 0，远差于 68.5M 小模型 five_12345（0.263–0.374 px）；池化全局特征丢失了目标/当前帧的空间位置对比细节，或预训练表示与屏幕像素位移任务不对齐；
  2. 本步在授权下完成了预训练骨干第一路线（离线冻结特征零微调）；结果为负 → 记录；仍保留用户授权窗口（00:00–07:00 限制全开）用于下一步预训练骨干 v2（建议微调 Florence DaViT 视觉塔 90M + 空间卷积头/或 Qwen3-VL-8B 4-bit 特征，下一时间窗预注册执行）；GIMP 留出零训练/零调参；10¹⁰ 未测；不宣称 H' 或任意界面已解。

## 2. 下一步（`M658`：预训练骨干 v2（窗口门控 00:00–07:00 或用户再次授权）：微调 Florence-2-base 视觉塔/DaViT + 轻量空间头，或 Qwen3-VL-8B 4-bit 路线；0 采集）

- 预注册草案：M658 在 00:00–07:00 窗口（或用户授权时）执行：加载 Florence-2-base（正确权重；vision_tower 90M 可训练，freeze language_model）；输入 2×图像（cur/tgt）768×768；用 DaViT 特征图（24×24×1024）或 token 特征 + 轻量卷积/注意力头预测 d_norm；训练 521 训练域样本（在线水平翻转等变增强 p=0.5 标签取负 + flip TTA 评估；MSE；lr 1e-4、~100–200 epochs、batch 8、GIMP 留出零训练）；参数量 >1e8 允许（窗口授权）；GIMP seed60/61/62 离线评估；若优于 five_12345 或接近则 live 两轮验证；备选 Qwen3-VL-8B-Instruct 4-bit（system python bitsandbytes 0.50.2，12GB 可载）特征。

## 3. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-27 | v1.0 | M657：Florence-2-base 冻结特征 + 读数器 **657-ok（负结果）**（0.23B 预训练视觉骨干 90.4M 视觉塔 + 冻结特征 token mean+std 1536 维；MLP/ridge 读数器在 GIMP 三套 29.0–33.5 px 与 5.5–6.7 px、≤1 键 0，远差于 five_12345 0.263–0.374 px；0 采集 63.9s） |
