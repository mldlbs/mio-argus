# M638 预注册（离线聚合方式研究：成员翻转 TTA 预测 mean vs median vs trimmed-mean；6 checkpoint × seed60/61/62；0 训练/0 采集；~2 分钟）

> 日期：2026-12-26（今日训练 3/3 次周六非工作日额度已满、34.46 分钟；采集 2 cap null；本步 **0 训练、0 采集**，仅离线模型推理；墙钟 ≤10 分钟；距 last_run 29 分钟）
> 背景：M634 三套独立 live 合计 37/60=0.617，失败均 1–2 键边界残差；M636 平移 TTA 混合结果已停止；M638 检验**成员预测鲁棒聚合**（mean vs median vs trimmed-mean 去最高/最低）能否降低离群 seed/边界成员对 five_12345 集成的负面影响，零训练。
> - `experiments/computer_use/m638_aggregation_study.py`：加载 6 checkpoint（seed0..5）；三套 GIMP 离线集（seed60/61/62，各 20 任务，数据构造同 M624/M633/M636：pre_png+target_template frozen M550 generic_center d_true；px_per_key：seed60 用 M565，seed61/62 用采集 pre→final 中心位移/total_dose 估计）；每成员翻转 TTA 预测 `0.5*(f(x)−f(flip(x)))/SCALE`（shift0 仅翻转 TTA）；聚合：`mean`（基线）、`median`、`trimmed_mean`（去最高/最低后平均，5 成员平均中间 3、6 成员中间 4、4 成员中间 2、3 成员中间 1）；集成：five_12345（主）、six_012345、five_01234、triple_012；
> - 平行报告每集成 × 聚合 × 三套的视觉 px MAE/max、键当量 MAE、≤1 键率、clamp ±15 exact/hit±1/MAE 与相对 mean 基线差；**判定 638-ok = 三套评估完成 + JSON/MD + check_status_numbers 通过**；0 训练/0 采集；不调参/不选模型；若 median 或 trimmed_mean 在三套上视觉与 ≤1 键均不劣化且一致改善 → M639 live 验证；否则记录并停止。

## 1. 判定（锁定）
- **638-ok**：三套评估完成 + JSON/MD + check_status_numbers 通过；
- **partial**：缺项；**fail**：无法评估。

## 2. 边界
- 仅推理时聚合方式研究（0 训练/0 采集）；GIMP 留出不调参；68.5M（5-seed）在 10⁷–10⁸ 内；10¹⁰ 未测；不宣称 H' 已解。
