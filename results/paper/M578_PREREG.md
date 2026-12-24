# M578 预注册（H' Phase-2 空间坐标感知架构 `Phase1SpatialNet`：孪生卷积主干 + 坐标通道 + 空间 soft-argmax 回归帧内红对象中心差 `d_c_norm`；387 样本同协议训练，GIMP 留出 20 任务离线评估；1 次训练 ~12 分钟、0 采集）

> 日期：2026-12-25（今日训练 4 次/37.44 分钟，上限 600；采集 6、cap null；本步 **1 次训练（预计 ~12 分钟 GPU）、0 采集**；墙钟 ≤30 分钟）
> 背景：M576 混合 live 无净增益（学习先验精度不足）；M578 针对架构缺陷：原 `Phase1DualFrameNet`（13.7M）把当前帧+目标模板拼成 6 通道后经卷积并用**全局平均池化**输出标量，丢失空间坐标且无法区分帧内位置；本步改为坐标感知空间架构（仍在 10⁷–10⁸ 参数）：
> - **`Phase1SpatialNet`**：输入仍 `[B,6,248,392]`（current RGB + target_template RGB）；显式拆成两帧 `3×248×392`，**共享孪生卷积主干**（同 Phase1DualFrameNet 卷积层：64→128→128→256→256→512→512→768→768，stride 2×4 到 **768×8×13**），每帧保留全部空间特征（不全局平均池化）：**坐标保持头** flatten `768×8×13=79,872` → FC 256 + ReLU → FC 1 → sigmoid 得归一化 x 坐标 `x_cur, x_tgt ∈ [0,1]`（两帧共享头）；输出 `(x_tgt − x_cur)×100`（即 d_c_norm×100，尺度不变目标中心位移）；参数预计 ~34M（`1e7 ≤ params ≤ 1e8` 断言）；
> - 数据/协议同 M574：合并 seed60+61+62 共 **387** 样本（Scribus 132/Inkscape 135/Blender 120；GIMP 留出不参与训练，硬断言无 gimp）；seed0/Batch16/LR3e-4/400 epochs/MSE；
> - 评估 GIMP 留出 20 任务（eval-only 不调参，px_per_key 用 M565 稳健逐任务探测）：视觉位移 MAE/max px、键当量 MAE、≤1 键率、key MAE 未 clamp、clamp ±15 exact/hit±1/MAE + 训练应用合并口径；对比 M574（1.01 px / 4.77 键 / ≤1 键 0.20 / clamp MAE 3.55）、M571、M568 与 M565 手工 18/20；
> - 训练前闸门：`nightly_audit --fast` crop_fit + label_health PASS + 本预注册 + 无并发训练；
> - 判定 **578-train-ok = 训练（400ep）完成 + checkpoint `policy_phase1_spatial_m578.pt` + GIMP 留出 20 任务评估完整 + JSON/MD 写入**；同 387 样本协议不做超参搜索；输出 `results/computer_use/m578_phase1_spatial_coord_policy.json` + `M578_RESULTS.md`；GOAL v2.96；changelog v3.23；0 采集。
> `moves:` H' Phase-2 架构改进：坐标感知孪生+空间 soft-argmax 策略（15M 级）在 387 样本训练并 GIMP 留出评估（0 采集）。
> `expected_delta:` m578 JSON + M578_RESULTS.md：Phase1SpatialNet GIMP 留出视觉 MAE px/键当量/≤1 键率/clamp 指标 vs M574（1.01 px/4.77 键/0.20/3.55）与 M565 18/20；GOAL v2.96；changelog v3.23；判定 578-train-ok；1 训练 ~12min 0 采集。
> `stop_rule:` 总墙钟 ≤30 分钟；1 次 GPU 训练 ≤90 分钟；0 采集、不启动应用；训练前必须 nightly_audit --fast crop_fit+label_health PASS + 预注册 + 无并发训练；GIMP 留出仅评估不参与训练/不调参；样本硬断言无 gimp；参数量断言 10⁷–10⁸；同 387 样本协议不做额外超参搜索。

## 1. 判定（锁定）
- **578-train-ok**：训练完成、checkpoint 保存、GIMP 留出 20 任务评估完整、JSON/MD 写入、check_status_numbers 通过；
- **partial**：缺项；**fail**：训练/评估无法完成。

## 2. 边界
- GIMP 留出零训练/零调参；单模板 Task A/高饱和对象；15M 级学习策略非 10⁸/10¹⁰；10¹⁰ 未测；不宣称 H' 或任意界面已解。
