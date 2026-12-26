# M643 预注册（锁定）：次日训练额度——`|y|` 加权 MSE 损失 seed6 翻转等变像素位移策略训练（387 样本；1 次训练 ~12 分钟；GIMP seed60/61/62 留出离线评估；0 采集）

> 日期：执行日（须本地日期跨日且训练额度未满：non-workday 当日 runs <3 且单次 ≤90 分钟；若当日为工作日则 train_minutes_today + ~12min ≤600）；今日 2026-12-26 额度 3/3 已满，M642 只做准备不训练。
> 背景：M640 诊断 five_12345 系统性幅度收缩 9%（幅度比 0.910、斜率 0.964），大位移 >12 键更难；M643 检验 `|y|` 加权 MSE 损失是否缓解收缩并提升 GIMP 留出指标（三套独立留出 seed60/61/62 平行报告；GIMP 仅评估不调参/不选模型）。
> - `experiments/computer_use/m643_weighted_loss_seed6_train.py`：开训前检查预算闸门（日期/当日 runs/分钟/无并发同脚本进程；否则 `blocked_by_budget` 退出）、运行 `nightly_audit.py --fast` 需 crop_fit/label_health PASS；387 样本、`Phase1DualFrameNet` 13.7M、在线水平翻转等变增强 p=0.5 标签取负、seed6、Batch16、LR3e-4、400ep、MSE 改为 `mean( w * (pred−y)^2 )`，`w = |y|/mean(|y|)`（全局归一化，唯一预注册变体）；硬断言训练样本无 gimp；checkpoint `policy_phase1_pixelshift_flip_m643_seed6_weighted.pt`（gitignored artifacts）；参数量 6×13.7M=82.2M <1e8 断言；
> - GIMP seed60/61/62 离线集（各 20 任务，数据构造同 M624/M633/M636：pre+target_template frozen M550 generic_center d_true；px_per_key：seed60 用 M565、seed61/62 用采集估计）平行评估：seed6_tta、five_12345_tta（复现）、five_12346_tta、five_23456_tta、six_012345_tta（复现）、six_123456_tta；视觉 px MAE/max、键当量 MAE、≤1 键率、key MAE 未 clamp、clamp ±15 exact/hit±1/MAE；
> - 对照 M640 基线（five_12345 三套视觉 0.280/0.263/0.374 px、≤1 键 0.50/0.50/0.30、clamp MAE 0.70/0.50/0.80）；**判定 643-ok = seed6 训练完成 + checkpoint + 三套离线评估完整 + JSON/MD + check_status_numbers 通过**；1 训练 0 采集；墙钟 ≤30 分钟；不宣称 H' 已解；不据 GIMP 选模型/调参。

## 1. 判定（锁定）
- **643-ok**：训练完成 + checkpoint + 三套离线评估 + JSON/MD + check_status_numbers 通过；
- **partial**：缺项；**fail**：被预算闸门阻塞或训练失败（如实记录）。

## 2. 边界
- 单次预注册损失变体、无超参搜索；GIMP 留出零训练/零调参；82.2M 10⁷–10⁸ 内；10¹⁰ 未测。
