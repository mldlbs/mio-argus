# M662 预注册（小模型学习型探测/机制自适应 + 冻结 template match 视觉联合闭环；训练仅合成动力学；GIMP live eval-only；0 采集）

> 日期：2026-12-27（M661 计划；小模型 <1M 参数、非像素端到端、非 80M、无 RL、0 采集；GIMP 仅评估不调参）
> - Part A `experiments/computer_use/m662_learned_probe_policy.py`（合成动力学，0 采集）：
>   - 训练数据：在 M658 动力学机制空间（base 线性 + holdout 非线性 p∈[0.7,1.5]、边界裁剪、延迟/残影、缩放增益）生成 4000 episodes；每 episode 用固定两探针协议（k=5、k=5 同向）采集观测特征 6 维：d0_px、δ1_obs、δ2_obs、d_after_obs=d0−δ1−δ2、(|δ1|<0.1)、(δ2/(δ1+1e-3))；（真实动力学响应+延迟置零；控制基准用解析中心，隔离系统辨识）；标签：log(g_true / g_ls)（g_ls=Σkδ/Σk²）、delay/nonlin/boundary 标志；
>   - 学习模型：小 MLP 6→32→32→4（<3k 参数；输出 log 增益修正 tanh 限幅 ±0.7、delay/nonlin/boundary logits）；损失 MSE(log corr)+0.2*BCE 辅助；Adam lr 1e-3，200 epochs，batch 64，seed0；
>   - 评估（1000 base + 1000 holdout 固定 episodes，配对比较）：固定探测（k=5/10 + 固定增益）、LS 在线辨识（M658/M660 同协议）、学习型策略（两探针→特征→MLP 修正增益+delay 重探→最多 3 轮闭环+LS 更新）；报 ≤1 键成功率、总键、增益误差；**合成 holdout 优于 fixed/LS 判据：成功率 ≥ max(fixed,LS)+0.02 或（成功率 ≥ 两者且总键均值 ≤ 两者−1）**；
> - Part B（仅当 Part A 合成 holdout 判据通过时执行）：`experiments/computer_use/m662_gimp_learned_probe_live.py`——冻结 template-match 视觉（M660 同：M550 bbox 模板匹配，分数<0.15 回退 phase）、冻结学习型探测/机制自适应小模型（仅权重文件，不改）；GIMP 留出 fresh XCF 20 任务 live eval-only（不调参），对照 M660 19/20=0.95 与 M565 18/20=0.90；目标 ≥19/20 不劣化；若 Part A 未过 → 记录负结果并停止学习型探测路线，不跑 GIMP live（保留 M660 非学习基线 19/20=0.95）；
> - **判定 662-ok = Part A 训练/评估完成 +（若通过则 Part B live 20 任务完成）并保存 JSON/MD + check_status_numbers 通过**；0 采集；GIMP 留出零训练/零调参；不宣称 H' 已解。

## 1. 判定（锁定）
- **662-ok**：Part A 完成 + 按判据决定是否 Part B + JSON/MD + check_status_numbers 通过；
- **partial**：缺项；**fail**：训练/评估失败。

## 2. 边界
- 小模型学习型探测策略（<1M 参数，非端到端像素回归）；训练仅合成动力学；GIMP 仅评估零训练/零调参；0 采集。
