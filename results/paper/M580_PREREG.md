# M580 预注册（H' Phase-2 修正空间坐标架构 `Phase1SpatialNetV2`：6 通道联合输入 + 展平 LayerNorm + 线性标量输出无 sigmoid；387 样本同协议训练，GIMP 留出 20 任务离线评估；1 次训练 ~23 分钟、0 采集）

> 日期：2026-12-25（今日训练 5 次/60.38 分钟，上限 600；采集 6、cap null；本步 **1 次训练（预计 ~23 分钟 GPU）、0 采集**；墙钟 ≤45 分钟）
> 背景：M578 空间坐标架构 `Phase1SpatialNet` 训练塌缩（loss ep20 后停滞 5.95745）；M579 只读诊断根因：sigmoid 饱和至 0（logits −37~−146）、展平特征范数 74–84 未归一化、帧特征余弦 0.993–0.997（共享双头无法区分两帧）。本步实现修正版：
> - **`Phase1SpatialNetV2`**（10⁷–10⁸ 参数，约 34M）：输入 `[B,6,248,392]`（current+target 拼接 6 通道，**帧通道显式区分两帧**）；同卷积主干至 `768×8×13`（无全局平均池化保留空间特征）；flatten 79,872 → **LayerNorm(79,872)**（特征归一化防饱和）→ FC256 ReLU → FC1 **线性输出（无 sigmoid）** 直接预测 `d_norm×100`；
> - 数据/协议同 M574：合并 seed60+61+62 共 **387** 样本（Scribus 132/Inkscape 135/Blender 120；GIMP 留出不参与训练，硬断言无 gimp）；seed0/Batch16/LR3e-4/400 epochs/MSE；1 次训练保存 `policy_phase1_spatial_v2_m580.pt`；
> - 评估 GIMP 留出 20 任务（eval-only 不调参，px_per_key 用 M565 稳健逐任务探测）：视觉位移 MAE/max px、键当量 MAE、≤1 键率、key MAE 未 clamp、clamp ±15 exact/hit±1/MAE + 训练应用合并口径；对比 M574（1.015 px / 4.766 键 / ≤1 键 0.20 / clamp MAE 3.55）与 M578（塌缩）；
> - 训练前闸门：`nightly_audit --fast` crop_fit + label_health PASS + 本预注册 + 无并发训练；
> - 判定 **580-train-ok = 训练（400ep）完成 + checkpoint + GIMP 留出 20 任务评估完整 + JSON/MD 写入**；同 387 样本协议不做超参搜索；输出 `results/computer_use/m580_phase1_spatial_v2_policy.json` + `M580_RESULTS.md`；GOAL v2.98；changelog v3.25；0 采集。
> `moves:` H' Phase-2 架构修复：Phase1SpatialNetV2（线性输出+LayerNorm+6 通道联合输入）在 387 样本训练并 GIMP 留出评估（0 采集）。
> `expected_delta:` m580 JSON + M580_RESULTS.md：V2 GIMP 视觉 MAE px/键当量/≤1 键率/clamp 指标 vs M574（1.015px/4.766/0.20/3.55）与 M578 塌缩；GOAL v2.98；changelog v3.25；判定 580-train-ok；1 训练 ~23min 0 采集。
> `stop_rule:` 总墙钟 ≤45 分钟；1 次 GPU 训练 ≤90 分钟；0 采集、不启动应用；训练前必须 nightly_audit --fast crop_fit+label_health PASS + 预注册 + 无并发训练；GIMP 留出仅评估不参与训练/不调参；样本硬断言无 gimp；参数量断言 10⁷–10⁸；同 387 样本协议不做额外超参搜索。

## 1. 判定（锁定）
- **580-train-ok**：训练完成、checkpoint 保存、GIMP 留出 20 任务评估完整、JSON/MD 写入、check_status_numbers 通过；
- **partial**：缺项；**fail**：训练/评估无法完成。

## 2. 边界
- GIMP 留出零训练/零调参；单模板 Task A/高饱和对象；34M 学习策略非 10⁸/10¹⁰；10¹⁰ 未测；不宣称 H' 或任意界面已解。
