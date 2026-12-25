# M585 预注册（颜色多样性对 GIMP 留出影响检验：436 样本重训 M574 最佳像素位移策略（13.7M 全局池化），GIMP 留出 20 任务离线评估；1 次训练 ~13 分钟、0 采集）

> 日期：2026-12-25（今日训练 6 次/72.62 分钟，上限 600；采集 7、cap null；本步 **1 次训练（预计 ~13 分钟 GPU）、0 采集**；墙钟 ≤35 分钟）
> 背景：M584 采集 Inkscape seed63 颜色多样性试点 20 任务/5 色（49 新样本，累计 436）；M574 最佳学习策略（13.7M 全局池化像素位移 `d_c_norm`）在 seed60+61+62 387 样本上 GIMP 留出视觉 MAE 1.015 px、键当量 4.766、≤1 键 4/20=0.20、clamp MAE 3.55。本步测试在训练中加入 5 色外观多样性是否改善留出 GIMP 泛化：
> - 数据：M574 的 3 应用 seed60/61/62（387）+ Inkscape seed63 颜色多样性 49（`m583_inkscape_colordiverse_collection.json` valid 任务 pre+post）= **436**（期望 Scribus 132 / Inkscape 184 / Blender 120；GIMP 不参与训练硬断言无 gimp）；
> - 架构/协议同 M574 像素位移策略：`Phase1DualFrameNet` 13.7M、输入 6×248×392、输出 `d_c_norm×100`（冻结 M550 检测器标签），seed0/Batch16/LR3e-4/400 epochs/MSE；保存 `policy_phase1_pixelshift_colordiverse_m585.pt`；
> - 评估 GIMP 留出 20 任务（eval-only 不调参；px_per_key 用 M565 逐任务稳健探测）：视觉 px MAE/max、键当量 MAE、≤1 键率、key MAE 未 clamp、clamp ±15 exact/hit±1/MAE；对比 M574（1.015 px / 4.766 键 / ≤1 键 0.20 / clamp MAE 3.55）；训练应用评估另报告 Inkscape 颜色多样性数据按 5 色分组（red/blue/green/orange/purple 的视觉 px MAE / 键误差 / ≤1 键 / clamp MAE）与旧 Inkscape 红数据对比；
> - 训练前闸门：`nightly_audit --fast` crop_fit + label_health PASS + 本预注册 + 无并发训练；
> - 判定 **585-train-ok = 训练（400ep）完成 + checkpoint + GIMP 留出 20 任务评估完整 + JSON/MD 写入**；同协议不做超参搜索；输出 `results/computer_use/m585_color_diverse_retrain_pixel_policy.json` + `M585_RESULTS.md`；GOAL v3.03；changelog v3.30；0 采集。
> `moves:` H' 路线 B 外观多样性检验：436 样本（含 5 色 Inkscape）重训最佳像素位移策略并 GIMP 留出评估（0 采集）。
> `expected_delta:` m585 JSON + M585_RESULTS.md：GIMP 留出视觉 MAE/键当量/≤1 键/clamp 指标 vs M574（1.015px/4.766/0.20/3.55）；Inkscape 颜色多样性训练应用按 5 色指标；GOAL v3.03；changelog v3.30；判定 585-train-ok；1 训练 ~13min 0 采集。
> `stop_rule:` 总墙钟 ≤35 分钟；1 次 GPU 训练 ≤90 分钟；0 采集、不启动应用；训练前必须 nightly_audit --fast crop_fit+label_health PASS + 预注册 + 无并发训练；GIMP 留出仅评估不参与训练/不调参；样本硬断言无 gimp；同协议不做额外超参搜索。

## 1. 判定（锁定）
- **585-train-ok**：训练完成、checkpoint 保存、GIMP 留出 20 任务评估完整、JSON/MD 写入、check_status_numbers 通过；
- **partial**：缺项；**fail**：训练/评估无法完成。

## 2. 边界
- GIMP 留出零训练/零调参；单模板 Task A/高饱和对象（颜色扩展试点）；13.7M 学习策略非 10⁸/10¹⁰；10¹⁰ 未测；不宣称 H' 或任意界面已解。
