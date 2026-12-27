# M659 预注册（用户授权：合成预训练紧凑可微视觉对准网络 vs 传统基线；不训练 80M、不做 RL/蒸馏；0 采集）

> 日期：2026-12-27（用户明确授权 M659，覆盖窗口/今日训练额度限制；按修改后计划 M659：先验证可微对准网络是否值得，不直接训 80M）
> 背景：M658 传统视觉基线在 GIMP 离线 template_match 0.19–0.21 px/≤1 键 0.55–0.65，phase correlation 差；合成 base/holdout 已就绪（2000/600 解析标签，含机制留出）。M659 训练一个**紧凑相关+细化可微对准网络**（参数量很小 ~0.1M–1M，远小于 10⁸；预训练数据仅合成 base 2000，GIMP 绝不参与训练/调参）并对照传统基线；验证通过才进入更大模型/联合闭环。
> - `experiments/computer_use/m659_synth_align_net.py`（audit_env，RTX 3060 12GB）：
>   - 数据：合成 `synth/m658/base_manifest.json` 2000 对（训练；硬断言 base manifest 无 gimp 路径）；评估用 synthetic base 2000、holdout 600、GIMP seed60/61/62 各 20（d_true/pkk/true_keys 与图像取自既有 eval/collection JSON，eval-only 不调参）；输入图像 392×248 RGB；
>   - 网络（紧凑，参数量 <2M）：共享 Siamese conv 编码器（conv 3→24 s2 k5、conv 24→32 k3、conv 32→48 k3，特征 stride 2 原始像素，196×124×48）；沿 x 做可微全局互相关（shift s ∈ [-16..16] 特征格 = ±32 原始像素，共 33 位移，`corr_s = sum_{c,h,x} F_cur[x]·F_tgt[x+s]`），softmax 期望得 coarse dx_px；用 grid_sample 按 coarse 对齐 F_tgt 后，细化头 concat [F_cur, F_tgt_aligned, F_cur−F_tgt_aligned]（144 通道）→ conv 144→48 k3 → ReLU → conv 48→32 k3 → ReLU → 全局平均池化 → Linear 32→1 输出 residual dx_px；总 pred_px = coarse_px + residual_px；预测归一化 d = pred_px/392；
>   - 训练：合成 base 2000（seed0；Batch 32；Adam lr 1e-3；MSE on pred_px vs true_px；在线水平翻转等变增强 p=0.5：两图同时翻转、标签取负；60 epochs；无超参搜索）；训练/评估耗时记录；
>   - 评估：在 synthetic base/holdout 与 GIMP seed60/61/62 离线（eval-only）报视觉 px MAE/max、键当量 MAE、≤1 键率、key MAE 未 clamp、clamp ±15 exact/hit±1/MAE；对照 M658 传统基线（template_match/phase/centroid）与 five_12345（0.263–0.374 px/平均 ≤1 键 0.433）；
>   - **验收判据（进入 M660 联合闭环门槛）**：synthetic holdout 视觉 MAE ≤0.25 px **且** GIMP 三套平均视觉 MAE ≤0.15 px 且平均 ≤1 键率 ≥0.70；若不达标 → 记录并**停止该网络路线**，优先采用传统 template match + 机制辨识组合（不扩大到 80M/RL/蒸馏）；
> - **判定 659-ok = 训练完成 + checkpoint + synthetic base/holdout 与 GIMP 三套评估完成 + JSON/MD + check_status_numbers 通过**；0 采集；GIMP 留出零训练/零调参；仅合成训练；不宣称 H' 已解。

## 1. 判定（锁定）
- **659-ok**：紧凑对准网络训练完成 + 评估完成 + JSON/MD + check_status_numbers 通过；
- **partial**：缺项；**fail**：训练/评估失败。

## 2. 边界
- 仅合成数据训练（无 GIMP）；用户授权开放但本步不训 80M/不做 RL/蒸馏；GIMP 仅离线评估不调参；0 采集。
