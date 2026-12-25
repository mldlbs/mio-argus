# M621 预注册（路线 A 续：训练 seed5 扩 6-seed 翻转等变集成 = 6×13.7M=82.2M <1e8；GIMP 留出 20 任务离线评估；1 次训练 ~12 分钟、0 采集）

> 日期：2026-12-26（今日周六非工作日训练 2→3/3 次、22.99→~34.5 分钟；采集 0 cap null；本步 **1 次训练、0 采集**；墙钟 ≤30 分钟）
> 背景：M619 两轮纯学习闭环用 five-seed 集成 live 8/20=0.40；M615 five TTA 离线视觉 0.388 px/键当量 1.894/≤1 键 0.35/clamp hit±1 0.70/clamp MAE 1.35；今日非工作日训练额度余 1 次，M621 训练 seed5 检验 6-seed 集成是否继续降低误差/提升阈值（82.2M 仍 10⁷–10⁸ 内）。
> - `experiments/computer_use/m621_six_seed_flip_ensemble_policy.py`：同 M609/M615 协议（387 样本、seed0/Batch16/LR3e-4/400ep/MSE、在线水平翻转等变增强 p=0.5 标签取负；GIMP 留出零训练硬断言无 gimp）；新训 seed5 → `policy_phase1_pixelshift_flip_m621_seed5.pt`；加载既有 seed0..4 五个 checkpoint；
> - GIMP 留出 20 任务离线评估（eval-only 不调参；M565 per-task px_per_key；TTA=0.5*(f(x)−f(flip(x)))）：seed5 plain/TTA、five_01234 TTA（复现 0.388 px）、five_12345 TTA、six_012345 TTA（主配置）、quad 1234/12345/01235 TTA 等；报告视觉 px MAE/max、键当量、≤1 键率、key MAE 未 clamp、clamp ±15 exact/hit±1/MAE；参数量 6×13.7M=82.2M <1e8 断言；对比 five TTA 0.388 px/1.894 键/≤1 键 0.35/clamp hit1 0.70/MAE 1.35；
> - 训练前闸门：`nightly_audit --fast` crop_fit+label_health PASS + 预注册 + 无并发训练；**判定 621-ok = 训练 + checkpoint + GIMP 留出全评估 + JSON/MD 保存**；0 采集；不宣称 H' 已解；同协议不做超参搜索。
> `moves:` H' 学习策略推进（路线 A）：6-seed 翻转等变集成（82.2M 10⁷–10⁸ 内）GIMP 留出离线评估（0 采集）。
> `expected_delta:` m621 JSON + M621_RESULTS.md：six_012345 TTA 及各变体 GIMP 留出指标 vs five TTA 0.388 px/1.894 键/≤1 键 0.35/clamp MAE 1.35；GOAL v3.39；changelog v3.66；判定 621-ok；1 训练 ~12min 0 采集。
> `stop_rule:` 总墙钟 ≤30 分钟；单次训练 ≤90 分钟；非工作日训练 ≤3 次（本步为今日第 3/3 次）；0 采集；不启动应用；训练前 nightly_audit --fast PASS + 预注册 + 无并发；GIMP 留出仅评估不调参；硬断言样本无 gimp；同协议不做超参搜索。

## 1. 判定（锁定）
- **621-ok**：seed5 训练完成、checkpoint 保存、GIMP 留出全变体评估完整、JSON/MD 写入、check_status_numbers 通过；
- **partial**：缺项；**fail**：训练/评估无法完成。

## 2. 边界
- GIMP 留出零训练/零调参；单模板 Task A/高饱和对象；82.2M 仍 10⁷–10⁸ 内；10¹⁰ 未测；不宣称 H' 或任意界面已解。
