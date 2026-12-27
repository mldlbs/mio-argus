# M664 预注册（用户“授权放开”：Florence-2-base DaViT 视觉塔微调 + 轻量池化差分流头；2521 训练样本；GIMP 三套离线 eval-only；0 采集）

> 日期：2026-12-27（用户“授权放开”；预训练视觉塔微调，总参数 <1e8：DaViT 90,368,000 + head ~3.4M ≈ 93.8M；0 采集；GIMP 仅离线评估不调参）
> - `experiments/computer_use/m664_florence_finetune_align.py`（audit_env + `experiments/computer_use/timm_stub`，离线 Florence-2-base remote-code 正确权重）：
>   - 数据：M658 合成 base 2000 对 + M650 扩增训练域 manifest 521 样本 = **2521 对**（硬断言无 gimp；合成 base 仅用 base 2000，未额外生成 5000）；图像 resize 256×192 RGB（宽度归一化位移 d_norm 对水平缩放不变）；
>   - 模型：Florence-2-base `vision_tower`（DaViT，90.4M，全部解冻微调；fp32 GPU）+ 轻量头：每图 token 特征 [B,48,1024] 做空间 mean+std 池化 → 2048 维；pair 特征 [f_cur, f_tgt, f_cur−f_tgt]（6144）→ MLP 6144→512 ReLU→1 输出 d_px（归一化 d_norm=d_px/256 等价 /392）；总参数 93.8M <10⁸；
>   - 训练：Batch 8、Adam lr 1e-5、MSE on pred_px vs true_px（true_px=d_norm×256）、在线水平翻转等变增强 p=0.5（两图同翻、标签取负）、6 epochs、seed0（无超参搜索）；记录耗时/内存；不生成额外合成数据；
>   - 评估（eval-only）：合成 base 2000、holdout 600（解析标签）与 GIMP seed60/61/62（各 20，d_true/pkk/true_keys 同 M657/M659 数据构造）；使用 flip TTA：0.5*(pred(cur,tgt) − pred(flip(cur,tgt)))/256；报视觉 px MAE/max（按 392 尺度）、键当量、≤1 键率、clamp ±15 exact/hit±1/MAE；
>   - **验收（延续 M659/663 判据）**：合成 holdout 视觉 MAE ≤0.25 px 且 GIMP 平均视觉 MAE ≤0.15 px 且平均 ≤1 键率 ≥0.70；若未达 → 记录负结果并停止预训练微调路线（保留 M660 传统 template_match+LS live 19/20=0.95 与 five_12345 学习 37/60=0.617）；若达标 → 记录并考虑 live 验证；
> - **判定 664-ok = 训练完成 + checkpoint + 合成 base/holdout 与 GIMP 三套评估 + JSON/MD + check_status_numbers 通过**；0 采集；GIMP 留出零训练/零调参；不宣称 H' 已解。

## 1. 判定（锁定）
- **664-ok**：训练 + 评估完成 + JSON/MD + check_status_numbers 通过；
- **partial**：缺项；**fail**：加载/训练失败。

## 2. 边界
- 用户授权放开；预训练视觉塔微调 <1e8；仅合成+训练域训练（无 GIMP）；GIMP 仅离线评估；0 采集。
