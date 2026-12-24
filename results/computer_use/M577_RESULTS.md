# M577 结果：M576 混合 live 结果收口 **577-ok**——报告 §6.3.9 + M486 §8 更新；只读文档，0 训练/0 采集

> 日期：2026-12-25（今日训练 4 次/37.44 分钟 cap 600；采集 6 cap null）　预注册：`M577_PREREG.md`（577-ok = 文档更新且 check_status_numbers 通过）

## 1. 完成内容
- `M5_REAL_GUI_REPORT.md` 新增 §6.3.9：M565（纯通用）vs M576（冻结 M574 像素位移学习先验 + M565 通用反馈）live 对照——GIMP 20 任务：≤1 键 18/20=0.90（两者相同；可执行 19 任务中 18/19）、≤0.5 键 16/20=0.80（M565 17/20）、审计可得 19/19 ≤1 px（M565 20/20）、学习初始键中位 2/总 166、轮数 28 vs 42（−33%）、总按键 360 vs 308（+17%）、耗时 587.2s vs 542.2s；task1 `detector_undecidable_initial`、task16 8 轮振荡；结论：M574 学习先验质量不足、混合无净成功率/效率增益、通用反馈闭环是能力主因；混合非纯学习策略；13.7M 非 10⁸/10¹⁰；GIMP 零训练/零调参；不宣称 H'。
- `M486_CLAIM_GAP_ANALYSIS.md` §8 追加 M576–M577 混合结论/下一步（停止同模板 seed 扩量；空间坐标感知架构或外观多样性采集）。
- `GOAL_MILESTONES.md` v2.95；报告 changelog v3.22；判定 **577-ok**：`check_status_numbers.py` 通过。

## 2. 边界
- 只读文档；未改既有结果 JSON；0 训练/0 采集/0 推理。

## 3. 下一步（`M578`：空间坐标感知架构——当前 Phase1DualFrameNet 全局平均池化丢空间坐标，改为保留空间特征/坐标通道/空间 soft-argmax 回归 d_c_norm；同 387 样本协议训练并在 GIMP 留出离线评估；1 次训练 ~12 分钟、0 采集）

- 预注册草案：实现 `experiments/computer_use/m578_phase1_spatial_coord_policy.py`：新模型 `Phase1SpatialNet`（10⁷–10⁸ 参数）——复用/扩展双帧卷积特征（当前+目标模板 6×248×392），取消全局平均池化丢坐标：方案如 conv trunk 到 256×8×13 后接坐标通道（x,y grid 归一化坐标 map）+ 3×3 conv 到 128×8×13 → 空间 soft-argmax 得目标中心偏移特征（或 flatten 8×13×128→FC 预测 `d_c_norm`）；输出尺度不变 `d_c_norm`（y=d_norm×100），MSE；数据=合并 seed60+61+62 387 样本（Scribus 132/Inkscape 135/Blender 120；GIMP 不留训练硬断言无 gimp）；同协议 seed0/Batch16/LR3e-4/400ep；1 次训练保存 `policy_phase1_spatial_m578.pt`；GIMP 留出 20 任务离线评估同 M574 指标（视觉 px MAE/max、键当量 MAE、≤1 键率、未 clamp key MAE、clamp ±15 exact/hit±1/MAE）+ 训练应用合并口径；对比 M574（1.01px/4.77 键/≤1 键 0.20/clamp MAE 3.55）与 M565 18/20；开训前 nightly_audit --fast PASS + 预注册 + 无并发；**判定 578-train-ok = 训练+checkpoint+GIMP 评估完整+JSON/MD 保存**；0 采集；总墙钟 ≤30 分钟。

## 4. 变更记录
| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-25 | v1.0 | M577：M576 收口 **577-ok**（报告 §6.3.9 + M486 §8 + GOAL v2.95 + changelog v3.22；只读；0 训练/0 采集） |
