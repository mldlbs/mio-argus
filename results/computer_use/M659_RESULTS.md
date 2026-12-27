# M659 结果：合成预训练紧凑可微对准网络 vs 传统基线 **659-ok（验收失败，网络路线停止）**——98,785 参数（Siamese stride2 卷积 + 可微全局互相关 soft-argmax + grid_sample 粗对齐 + 卷积细化残差）在合成 base 2000 训练 30.05 分钟后：合成 base 0.534 px/≤1 键 0.557，但 **synthetic holdout 80.61 px 崩溃**（边界机制位移 302 px 超出 ±32 px 相关窗，且机制留出域偏移），GIMP 三套 0.836/0.831/1.176 px、≤1 键 0.15/0.20/0.15——远差于 M658 template_match（0.19–0.21 px/≤1 键 0.55–0.65）与 five_12345（0.263–0.374 px）；验收未过（holdout 80.61>0.25、GIMP 均值 0.948>0.15、≤1 键 0.167<0.70）→ 按预注册停止该网络路线，优先传统 template match + 机制辨识组合

> 日期：2026-12-27（用户授权 M659，覆盖窗口与今日训练额度；按修改后计划：先验证可微对准网络是否值得，不直接训 80M/不做 RL/蒸馏）　预注册：`M659_PREREG.md`（659-ok = 训练完成 + 评估完成 + JSON/MD + check_status_numbers）
> 成本：**1 次合成训练（1802.9s = 30.05 分钟；参数量 98,785）**、0 采集；GPU RTX 3060 12GB（脚本实际 GPU 加速受限，CPU/conv 相关循环耗时 ~30s/epoch）；checkpoint `artifacts/computer_use/m5v/phase1_screenshot_target_v1/policy_synth_align_m659.pt`（gitignored）；今日预算 3/3 → 4/3（用户明确授权覆盖）77.53 分钟。

## 1. 结果（`experiments/computer_use/m659_synth_align_net.py` → `results/computer_use/m659_synth_align_net.json`）

- 架构：共享 Siamese 编码器（conv 3→24 s2 k5 → 24→32 → 32→48，特征 196×124×48，stride 2 原始 px）→ 沿 x 可微全局互相关 33 位移（±32 px）softmax 期望得 coarse dx → grid_sample 对齐 F_tgt → 细化头（144→48→32→GAP→1）输出 residual px；总参数 98,785（远小于 10⁸；未训 80M）。
- 训练：合成 base 2000 对，seed0、Batch32、Adam 1e-3、MSE on px、在线水平翻转等变增强 p=0.5、60 epochs；mse_px 59.0 → 0.76–1.0（损失震荡）；GIMP 绝不参与训练。

| 数据集（n） | 视觉 MAE px | 视觉 max px | ≤1 键率 | clamp hit±1 / MAE | coarse-only px |
|---|---:|---:|---:|---:|---:|
| synthetic base 2000 | 0.534 | 19.31 | 0.557 | 0.899 / 0.504 | 0.606 |
| synthetic holdout 600 | **80.611** | 301.59 | 0.293 | 0.537 / 6.743 | 80.670 |
| GIMP seed60（20） | 0.836 | 2.332 | 0.15 | 0.50 / 1.90 | 1.395 |
| GIMP seed61（20） | 0.831 | 2.640 | 0.20 | 0.30 / 2.30 | 1.393 |
| GIMP seed62（20） | 1.176 | 2.350 | 0.15 | 0.30 / 2.35 | 1.764 |

- 对照：M658 template_match GIMP 0.191/0.191/0.209 px、≤1 键 0.55/0.65/0.55；five_12345 0.280/0.263/0.374 px、≤1 键 0.50/0.50/0.30；phase correlation 2.59–3.29 px。
- **验收（M660 门槛）**：合成 holdout ≤0.25 px（实际 80.61）、GIMP 平均 ≤0.15 px（实际 0.948）、平均 ≤1 键 ≥0.70（实际 0.167）→ **未通过**。
- 失败机制：
  1. **相关窗 ±32 px 与 holdout 边界大位移不匹配**：holdout 边界裁剪机制把目标推到画布边缘，位移中位 35.6 px、max 301.9 px，超出相关窗 ±32 px → 预测饱和，holdout 80.6 px 崩溃；coarse 80.67 ≈ total 80.61（细化头救不了越界）；
  2. **合成到 GIMP 域偏移**：即使 base 内 0.534 px，GIMP 仍 0.83–1.18 px、≤1 键 0.15–0.20，差于无学习 template_match；合成训练未覆盖 GIMP 外观/工具栏/高饱和对象统计；
  3. 网络仅 98k 参数 + 特征 stride 2 + GAP 细化头，表达能力/局部细节有限；但按用户要求不直接放大到 80M——**先验证小网络是否值得，结论是不值得继续此网络方向**。
- 按预注册与用户修改计划：**停止该网络路线（不扩大到 80M/RL/蒸馏）**，优先走 **传统 template match + 在线系统辨识** 组合；0 采集；GIMP 留出零训练/零调参；不宣称 H' 已解。

## 2. 下一步（`M660`：传统 template match + 在线系统辨识闭环基线——synthetic base/holdout + GIMP 离线/dynamics；0 训练/0 采集）

- 预注册草案：M660 用**固定传统视觉**（template match，必要时回退 phase）作为视觉测量 + 固定探测/最小二乘/自适应机制在线辨识（按 M658 合成动力学环境，含非线性/边界/延迟/遮挡）组成闭环控制器；先在 synthetic base/holdout 评估，再把**冻结控制器**在 GIMP seed60/61/62 任务规格上做离线/near-live 或 live 两轮验证（GIMP eval-only，不调参）；验收：live GIMP ≤1 键 ≥18/20=0.90（超过/达到 M565 手工）才进入 M661；若达不到则记录并仅保留边界；不训练网络、不做 RL/蒸馏、不用 seed60/61/62 选模型；0 采集。

## 3. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-27 | v1.0 | M659：合成预训练紧凑可微对准网络 **659-ok（验收失败停止）**（98,785 参数、60ep、30.05min；synth base 0.534px/le1 0.557、holdout 80.61px 越界崩溃、GIMP 0.836/0.831/1.176px le1 0.15/0.20/0.15；验收未过→停止网络路线，转传统 template match + 系统辨识；0 采集） |
