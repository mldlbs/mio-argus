# M664 结果：Florence-2-base DaViT 视觉塔微调 + 池化差分流头 **664-ok（验收失败，停止预训练微调路线）**——93.5M 参数（DaViT 90.4M + head ~3.1M，<1e8）、6 epochs/2521 对（合成 2000 + 训练域 521，无 GIMP）、18.2 分钟；训练 MSE 几乎不降（59.97→59.80，≈预测 0 常量）；合成 base 10.18 px、holdout 88.46 px、GIMP seed60/61/62 **2.85/3.07/3.47 px、≤1 键 0/0/0**；验收未过（holdout 88.46>0.25、GIMP 均值 3.129>0.15、≤1 键 0<0.70）→ 停止预训练微调路线；保留 M660 非学习 template_match+LS live 19/20=0.95 与学习 five_12345 37/60=0.617；0 采集

> 日期：2026-12-27（用户“授权放开”执行 M664；0 采集；GIMP 仅离线评估不调参）　预注册：`M664_PREREG.md`（664-ok = 训练 + 评估完成 + JSON/MD + check_status_numbers）
> 成本：**1 次训练（1093.7s = 18.23 分钟；总墙钟 1248.7s = 20.8 分钟）**、0 采集；总参数 93,514,753 <10⁸（视觉塔 90,368,000 + 池化差分流头 3,146,753）；GPU 1.54GB；checkpoint `artifacts/computer_use/m5v/phase1_screenshot_target_v1/policy_florence_finetuned_m664.pt`（gitignored）。

## 1. 结果（`experiments/computer_use/m664_florence_finetune_align.py` → `results/computer_use/m664_florence_finetune_align.json`）

- 设置：离线 Florence-2-base remote-code（`experiments/computer_use/timm_stub`）；`vision_tower` DaViT 90.4M 全解冻（fp32）+ 轻量头（token 空间 mean+std 池化 2048/图 → [cur,tgt,cur−tgt] 6144 → MLP 512 →1 输出 d_px）；输入 resize 256×192（宽度归一化位移不变）；训练 2521 对（M658 合成 base 2000 + M650 扩增训练域 521；硬断言无 gimp）；Batch8、Adam lr 1e-5、MSE、在线水平翻转 p=0.5、6 epochs；评估 flip TTA；仅合成+训练域训练，GIMP 三套离线 eval-only。

| 数据集（n） | 视觉 MAE px | 视觉 max px | 键当量 MAE | ≤1 键率 | clamp MAE |
|---|---:|---:|---:|---:|---:|
| synthetic base 2000 | 10.176 | 32.413 | 29.131 | 0.00 | 13.82 |
| synthetic holdout 600 | 88.457 | 301.918 | 297.433 | 0.00 | 14.43 |
| GIMP seed60（20） | 2.849 | 5.243 | 13.544 | 0.00 | 11.40 |
| GIMP seed61（20） | 3.070 | 5.483 | 14.212 | 0.00 | 12.70 |
| GIMP seed62（20） | 3.468 | 5.325 | 15.906 | 0.00 | 13.00 |

- 训练曲线：MSE px 59.974 → 59.935 → 59.923 → 59.912 → 59.863 → 59.802（6 epochs 几乎不下降，约等于预测 d_px≈0 的常量方差）→ 全解冻 DaViT + 全局池化 6144 特征在 lr 1e-5/6ep/2521 样本下**未学到空间定位**；全局 token 池化丢失亚像素几何信息，且合成 base 2000（原计划 5000）训练规模不足。
- 验收：holdout 88.46>0.25；GIMP 均值 3.129>0.15；≤1 键 0<0.70 → **未通过**；按预注册停止预训练微调路线（不再扩大/调 lr/加数据，未做额外调参）；0 采集；GIMP 留出零训练/零调参；不宣称 H' 已解。

## 2. 当前边界与剩余方向
- **学习策略最佳**：five_12345 翻转等变 TTA 集成（68.5M）两轮纯学习 live 三套独立任务规格 37/60=0.617；离线 0.263–0.374 px/平均 ≤1 键 0.433。
- **非学习最佳**：M660 传统 template_match 视觉 + k=5/10 探测 + LS 在线系统辨识闭环 GIMP live **19/20=0.95**（≤0.5 键 19/20、审计中位 1/max 7 px、总键 304、484.8s）。
- **已关闭学习路线**：M643/M652 加权损失、M653 扩增数据无加权、M636 平移 TTA、M638 鲁棒聚合、M644 训练域增益校正、M657 Florence 冻结特征、M659 合成紧凑可微对准网络、M662 学习型探测 MLP、M664 Florence 视觉塔微调（全部负结果/验收失败）。
- **剩余方向（需新设计/资源）**：大模型教师（本地 Qwen3-VL-8B-Instruct 4-bit 特征/蒸馏，未测该任务）、新任务族/外观多样性重构、或如实记录边界（10⁸ 专用策略+反馈未能超过传统 19/20；10¹⁰ 未测）。

## 3. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-27 | v1.0 | M664：Florence DaViT 视觉塔微调+池化差分流头 **664-ok（验收失败停止）**（93.5M 参数、6ep 18.2min；MSE 59.97→59.80 几乎不降；synth base 10.18 px/holdout 88.46 px；GIMP 2.85/3.07/3.47 px、≤1 键 0；验收未过→停止预训练微调路线；保留 M660 19/20=0.95 与 five_12345 0.617；0 采集） |
