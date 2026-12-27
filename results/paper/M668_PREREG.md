# M668 预注册（混合域紧凑翻转等变相关对准网络：合成 5000 + 训练域 521 = 5521 对；FFT 互相关+细化头+flip TTA；GIMP seed60/61/62 离线 eval-only；0 采集）

> 日期：2026-12-28（用户指示：只有达成目标才停；工作日训练预算 0/600 分钟；本步 1 次合成+训练域训练 ~15-25 分钟；0 采集；GIMP 仅评估不调参）
> 背景：M659 紧凑对准网络（98k 参数）仅合成 base 2000 训练，合成 base 0.53 px 但 GIMP 0.83–1.18 px、holdout 因 ±32px 窗+boundary 大位移崩溃；M664 Florence 微调失败。M668 尝试**混合域训练**（合成 5000 + 训练域 521）+ FFT 高效互相关：检验补足真实训练域外观桥接是否能让小型 (<1M) 对准网络在 GIMP 离线达验收（≤0.15px、≤1 键 ≥0.70），这是达到“学习策略超过传统 19/20”的前置。
> - `experiments/computer_use/m668_mixed_align_net.py`（audit_env GPU）：
>   - 数据：合成 M658 base 2000 + base_extra 3000（已生成 `synth/m658/base_extra_manifest.json`，seed 20261227+77）+ M650 扩增训练域 521 = **5521 对**（硬断言无 gimp）；input 392×248 RGB；在线水平翻转等变增强 p=0.5（两图同翻、标签取负）；batch 32；
>   - 网络（<1M 参数）：共享 Siamese conv 编码器（3→24 s2 k5 → 24→32 k3 → 32→48 k3；特征 stride2 196×124×48）→ 沿 x FFT 全局互相关（shift s ∈ [-24..24] 特征格 = ±48 原始 px，logits 取自 IFFT(Fc·conj(Ft))[(-s) mod Wf]）→ softmax 期望 coarse_px → grid_sample 对齐 F_tgt → 细化头 concat [Fc,Ft_aligned,Fc−Ft_aligned]（144 通道）conv 144→48→32→GAP→Linear→residual_px；总 pred_px=coarse+residual；d_norm=pred_px/392；
>   - 训练：Adam lr1e-3，MSE on px，30 epochs，seed0；记录耗时/参数量；不超参搜索；
>   - 评估（flip TTA：0.5*(pred(x)−pred(flip(x)))/392）：合成 base 2000、holdout 600（含 all 与 realistic 子集 |d_true_px|≤40 两组）、GIMP seed60/61/62（各 20 离线 eval-only，d_true/pkk/true_keys 同 M659）；报视觉 px MAE/max、键当量、≤1 键率、clamp ±15 exact/hit±1/MAE；
>   - **验收（承接 M659/663/664 判据）**：合成 holdout realistic 视觉 MAE ≤0.25 px 且 GIMP 三套平均视觉 MAE ≤0.15 px 且平均 ≤1 键率 ≥0.70；若未达 → 记录负结果并停止该混合域网络路线（不再调参/加数据）；若达标 → 下一步 live 两轮闭环验证（对照 M660 19/20=0.95）。
> - **判定 668-ok = 训练完成 + checkpoint + 合成 base/holdout 与 GIMP 三套评估 + JSON/MD + check_status_numbers 通过**；0 采集；GIMP 留出零训练/零调参；不宣称 H' 已解。

## 1. 判定（锁定）
- **668-ok**：训练 + 评估完成 + JSON/MD + check_status_numbers 通过；
- **partial**：缺项；**fail**：训练/评估失败。

## 2. 边界
- 混合域训练（仅合成+训练域，无 GIMP）；GIMP 仅离线评估；0 采集；模型 <1M 参数（未训练 80M）。
