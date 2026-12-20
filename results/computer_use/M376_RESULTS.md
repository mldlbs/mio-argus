# M376 结果：Inkscape 像素策略 v2（392×248 输入，v4 数据）离线 **fail_no_signal**——held-out x MAE 9.86 SVG 单位；训练 loss 不稳（259→331）

> 日期：2026-12-20　预注册：`M376_PREREG.md`（learnable = held-out x MAE ≤1.0 单位 且 x 头 signed dose exact ≥0.80；partial = x MAE ≤2.0 单位 或 dose hit±1 ≥0.70；fail 其他）
> 成本：**0 采集、训练 1.0 分钟**（GPU 6.36s / 总 ~14s）；今日训练预算 **7.0/600 分钟**、采集 **6（无上限）**。

---

## 1. 结果（M375 v4 数据：train 21 tasks/28 steps，val 6 tasks/10 steps；配对目标 orig±16/±32 → 133 训练样本；`PixelPolicyInkscapeV2` 129,024 参数；392×248 RGB；epochs 120；batch 32；seed 0；无合成图像增广）

| 指标 | 值 |
|---|---:|
| 训练 loss（ep1 / 40 / 80 / 120） | 13597.5 → 720.2 → 259.3 → **331.4**（末段振荡/未收敛） |
| Held-out x MAE（全部配对样本，SVG 单位） | **9.8611**（v1 2.4835 更差） |
| Held-out x MAE（原目标子集） | **9.8633** |
| x 回归头 signed dose exact / hit±1 / MAE | 0.380 / 0.540 / **3.300** 键 |
| 分类头 signed dose exact / hit±1 / MAE | 0.260 / 0.260 / 14.740 键 |

- **预注册判定 fail_no_signal**：392×248 输入 + 133 训练样本下模型未拟合好（训练 loss 巨大且 120 epochs 仍在振荡，x RMSE ~18 单位）；可能原因：原始 SVG 单位 MSE 尺度过大（初值 loss 13,597）且固定 lr=1e-3、样本量小（133）导致优化不稳；分类头仍差。
- 保存 `artifacts/computer_use/m5v/sprint2_inkscape_arrow_v4/policy_inkscape_v2.pt` + `m376_inkscape_pixel_policy_v2.json`；0 采集；训练计数 today train 7.0/600、runs 7、capability runs=11。

## 2. 边界

- 离线单留出 task 划分；0 live；0 采集；不宣称 Inkscape live 成功；v4 数据仍保留供重训。

## 3. 下一步（`M377`：重训 v3——**归一化 x 目标 + 更密集目标配对 + 低 lr/余弦/梯度裁剪/更多 epochs**，同 392×248 数据，0 采集）

- 配方（一次离线训练，≤1.0 训练分钟，0 采集）：
  - 数据同上 M375 v4（train 21 tasks/28 steps，val 6 tasks/10 steps）；配对目标扩展为 orig 及 x_before±{8,16,24,32,48}（∈[6,214]；最多 9 个/步）→ 增加样本量（约 200+）；
  - 模型 `PixelPolicyInkscapeV2` 129,024 参数不变；**x 目标归一化为 x/400**（x_head 输出 x/400，评估乘回 400），loss = **1000·MSE(x_norm)** + CE(dose)（使 x 项量级与 CE 可比）；Adam lr=**3e-4** + CosineAnnealingLR(ηmin 1e-5)，epochs=**400**，batch 32，梯度裁剪 max_norm=5；seed 0；GPU；
  - 评测同 M376（held-out x MAE 单位、orig 子集、xhead/clshead signed dose exact/hit±1/MAE）；
  - 判据同 M376：**learnable = held-out x MAE ≤1.0 单位 且 x 头 signed dose exact ≥0.80；partial = x MAE ≤2.0 单位 或 dose hit±1 ≥0.70；fail 其他**；保存 `policy_inkscape_v3.pt` + JSON。
- 若仍 fail：检查 392×248 截图是否需裁剪/降采样或换更简单定位头（如直接回归红域坐标）；若 learnable/partial → M378 live 评测（392×248 输入、固定 `5` 视口）。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-20 | v1.0 | M376：Inkscape v2（392×248，133 样本，129,024 参数，120 epochs，GPU 6.36s）离线 fail_no_signal（x MAE 9.8611、xhead dose exact 0.38/hit1 0.54；loss 不稳 259→331）；0 采集；下一步 M377 归一化/低 lr/余弦/梯度裁剪/400 epochs + 更密配对重训 v3 |
