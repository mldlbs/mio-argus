# M615 预注册（路线 A：扩大翻转等变集成——新训 seed3/4 + 既有 seed0/1/2 = 5×13.7M=68.5M 集成+翻转 TTA，GIMP 留出 20 任务离线评估；2 次训练 ~35 分钟、0 采集）

> 日期：2026-12-26（新预算日，周六非工作日：训练 ≤3 次/天、单次 ≤90 分钟；本步 **2 次训练（第 1–2/3 次，预计 ~35 分钟）、0 采集**；墙钟 ≤45 分钟）
> 背景：M609/M610 三 seed 集成+翻转 TTA 在 GIMP 留出视觉 0.556 px/键当量 2.686/≤1 键 0.40/clamp MAE 1.90（最佳学习）；M611 live 纯前馈 5/20=0.25（审计中位 3 px，取整/开环瓶颈）；M613 混合 live 18/20 同 M565 无净增益；M614 决策优先 A：扩等变集成验证精度是否随成员数继续改善（5×13.7M=68.5M 仍 10^7–10^8）。
> - `experiments/computer_use/m615_five_seed_flip_ensemble_policy.py`：数据/协议同 M609（387 样本 = seed60+61+62；GIMP 留出不参与训练硬断言无 gimp；`Phase1DualFrameNet` 13.7M 像素位移 d_c_norm×100；在线水平翻转等变增强 p=0.5、current+target 同步翻转且标签取负；seed0/Batch16/LR3e-4/400ep/MSE）；新训 seed3、seed4 → `policy_phase1_pixelshift_flip_m615_seed{3,4}.pt`；
> - 离线评估 GIMP 留出 20 任务（eval-only 不调参；M565 逐任务 px_per_key；TTA=0.5*(f(x)−f(flip(x)))）：新种子 plain/TTA、4-seed 组合 TTA（0123/0124/1234）、**5-seed TTA（01234 主配置）**；报告视觉 px MAE/max、键当量 MAE、≤1 键率、key MAE 未 clamp、clamp ±15 exact/hit±1/MAE；对比 triple TTA（0.556 px/2.686 键/≤1 键 0.40/clamp MAE 1.90）与 pair 1+2（0.572 px/2.705/≤1 键 0.20/clamp MAE 1.70）；参数量 5×13.7M=68.5M <1e8 断言；
> - 训练前闸门：`nightly_audit --fast` crop_fit+label_health PASS + 本预注册 + 无并发训练；
> - 判定 **615-ok = 两次训练完成 + checkpoint + GIMP 留出全评估 + JSON/MD 保存**；0 采集；不宣称 H' 已解；同协议不做额外超参搜索。
> `moves:` H' 学习策略推进（路线 A）：扩翻转等变集成到 5 seed（68.5M 10⁷–10⁸ 内），GIMP 留出评估精度趋势（0 采集）。
> `expected_delta:` m615 JSON + M615_RESULTS.md：5-seed TTA 及 4-seed/新种子变体 GIMP 留出指标 vs triple TTA 0.556 px/2.686 键/≤1 键 0.40/clamp MAE 1.90；GOAL v3.33；changelog v3.60；判定 615-ok；2 训练 ~35min 0 采集。
> `stop_rule:` 总墙钟 ≤45 分钟；每次训练 ≤90 分钟；非工作日训练 ≤3 次（本步 2 次）；0 采集；不启动应用；训练前 nightly_audit --fast PASS + 预注册 + 无并发；GIMP 留出仅评估不调参；硬断言样本无 gimp；同协议不做超参搜索。

## 1. 判定（锁定）
- **615-ok**：seed3/4 训练完成、checkpoint 保存、GIMP 留出所有变体评估完整、JSON/MD 写入、check_status_numbers 通过；
- **partial**：缺项；**fail**：训练/评估无法完成。

## 2. 边界
- GIMP 留出零训练/零调参；单模板 Task A/高饱和对象；68.5M 仍 10⁷–10⁸ 内；10¹⁰ 未测；不宣称 H' 或任意界面已解。
