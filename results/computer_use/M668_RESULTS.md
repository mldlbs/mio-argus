# M668 结果：混合域紧凑翻转等变 FFT 互相关对准网络 **668-ok（验收失败，停止该路线）**——98,785 参数、30 epochs/5521 对（合成 base 2000 + base_extra 3000 + 训练域 521，无 GIMP）、训练 21.35 分钟；合成 base **1.457 px**、holdout all 79.95 px、holdout realistic 315 **1.081 px**、GIMP seed60/61/62 **0.744/0.787/0.663 px（avg 0.731）、≤1 键 0.15/0.15/0.10（avg 0.133）**；coarse-only GIMP 0.301/0.234/0.184 px（细化头过度校正/增益偏差）；验收未过（holdout realistic 1.081>0.25、GIMP 0.731>0.15、≤1 键 0.133<0.70）→ 停止混合域对准网络路线；0 采集

> 日期：2026-12-28（用户指示：只有达成目标才停；工作日训练预算 600 分钟；本步 1 次训练 21.35 分钟、0 采集；GIMP 仅离线 eval-only 零调参）　预注册：`M668_PREREG.md`（668-ok = 训练完成 + 评估 + JSON/MD + check_status_numbers 通过）
> 成本：**1 次训练（train 1280.8s = 21.35 分钟；eval 12.5s；总墙钟 1348.9s = 22.48 分钟）**、0 采集；98,785 参数（<1M）；checkpoint `artifacts/computer_use/m5v/phase1_screenshot_target_v1/policy_mixed_align_m668.pt`（gitignored）。

## 1. 结果（`experiments/computer_use/m668_mixed_align_net.py` → `results/computer_use/m668_mixed_align_net.json`）

- 设置：Siamese conv stride2（3→24→32→48，特征 196×124×48）→ 沿 x 零填充 FFT 全局互相关（K=24 特征格 = ±48 px，softmax 期望 coarse_px）→ `grid_sample` 对齐 → 细化头（[cur, tgt_al, cur−tgt_al] 144→48→32→GAP→1 残差 px）；输入 392×248；在线水平翻转 p=0.5 + 评估 flip TTA；Adam lr1e-3、MSE(px)、30 epochs、batch 32、seed0；训练 5521 对（硬断言无 gimp）。

| 数据集（n） | 视觉 MAE px | 视觉 max px | 键当量 MAE | ≤1 键率 | clamp MAE | coarse-only px |
|---|---:|---:|---:|---:|---:|---:|
| synthetic base 2000 | 1.457 | 29.530 | 4.994 | 0.3005 | 1.17 | 1.541 |
| synthetic holdout 600（all） | 79.949 | 304.280 | 275.843 | 0.2233 | 7.012 | 79.913 |
| synthetic holdout realistic（315, \|d_px\|≤40） | 1.081 | 22.253 | 3.427 | 0.4222 | 0.689 | 1.126 |
| GIMP seed60（20） | 0.744 | 1.710 | 3.557 | 0.15 | 2.95 | 0.301 |
| GIMP seed61（20） | 0.787 | 1.688 | 3.864 | 0.15 | 2.15 | 0.234 |
| GIMP seed62（20） | 0.663 | 1.374 | 3.054 | 0.10 | 1.60 | 0.184 |

- 训练曲线：MSE px 35.679(ep1)→6.156(5)→4.148(10)→3.420(15)→3.569(20)→1.691(25)→**20.941(30)**；末段发震（无 LR 衰减不稳定），最终 checkpoint 非最佳。合成 base 1.457 px 反而不如 M659 纯合成 60ep 的 0.534 px（混入 521 真实训练域样本在无加权 MSE 下拉低精度），holdout realistic 1.081 px 远未达 ≤0.25 px；GIMP 视觉 0.663–0.787 px、≤1 键 0.10–0.15，远差于 M658 template_match 0.191/0.191/0.209 px 与 five_12345 0.280/0.263/0.374 px。
- 诊断：GIMP 样本上完整模型预测≈**1.2–1.5× 真值**（系统增益偏差；细化头残差过校正），coarse-only 0.301/0.234/0.184 px 明显更好，但仍未达 0.15 px 且 holdout realistic coarse-only 1.126 px 未达 0.25 px（coarse 本身也失败）。
- 验收（沿用 M659/M663/M664 判据）：holdout realistic 1.081>0.25；GIMP 平均 0.731>0.15；GIMP 平均 ≤1 键 0.133<0.70 → **未通过**；按预注册停止混合域对准网络路线（不后验调参、不挑 epoch）。0 采集；GIMP 零训练/零调参；不宣称 H' 已解。

## 2. 下一步方向（M669，预注册后执行）
- 新假设：视觉定位与闭环控制可分。M660 非学习 template_match + 在线 LS 系统辨识闭环 live **19/20=0.95**；学习最佳 five_12345 TTA 两轮纯学习 live 37/60=0.617。将**冻结学习视觉预测器 five_12345 TTA（68.5M <10⁸，训练域混合、GIMP 零训练）**接入 **M660 通用在线 LS 系统辨识闭环**（探测 k=5/10、LS 增益更新、最多 3 轮），在 GIMP seed60 fresh XCF 20 任务上 eval-only 验证：若 live ≤1 键 ≥18/20（≥0.90，超 M565 手工 18/20）则达成“10⁸ 学习策略 + 环境反馈”的可测试目标 C1；否则记录负边界。0 训练/0 采集。

## 3. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-28 | v1.0 | M668：混合域 98,785 参数 FFT 互相关对准网络 **668-ok（验收失败停止）**（5521 对无 GIMP、30ep 21.35min；base 1.457 px/holdout realistic 1.081 px；GIMP 0.744/0.787/0.663 px、≤1 键 0.15/0.15/0.10；coarse-only 0.301/0.234/0.184 px 也失败；→ 停止该路线；下一步 M669 冻结学习视觉 five_12345 TTA + M660 在线 LS 闭环 live；0 采集） |
