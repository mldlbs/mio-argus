# M552 结果：H' Phase-1 训练脚本准备 **552-prep-ok**——13,699,585 参数双帧跨应用策略（落 10⁷–10⁸）、三训练应用共 129 样本（pre+post 状态）、训练 manifest GIMP 引用 0、编译+dry-run 通过；0 训练/0 采集/0 推理/不启动应用

> 日期：2026-12-24（今日训练 0/600 分钟；采集 4、cap null）　预注册：`M552_PREREG.md`（552-prep-ok = 编译 + dry-run 通过 + 参数量 ∈[10⁷,10⁸] + 训练 manifest 无 GIMP 路径 + check_status_numbers）
> 成本：**0 训练、0 采集、0 推理、0 应用启动**（只读脚本 + dry-run 参数量/样本审计）。

---

## 1. 架构与数据 dry-run（`experiments/computer_use/m552_phase1_train_prep.py --dry-run`，产物 `results/computer_use/m552_train_prep_dry.json`）

| 项 | 结果 |
|---|---|
| 模型 | `Phase1DualFrameNet`（双帧拼接 6×248×392：current RGB + target-template RGB → CNN stem/blocks → global avg pool → MLP scalar） |
| **参数量** | **13,699,585**（1.37×10⁷；落在目标 **10⁷–10⁸** ✅） |
| 输出/动作 | 有符号按键 dose ∈[-15,15]（统一 left/right 单键分解；不输入应用 ID/单位/数值 x） |
| 训练数据（仅 3 训练应用） | Inkscape v7：20 pre + 24 post = **44**；Scribus v1：20+25=**45**；Blender v1：20+20=**40** → 合计 **129 样本**（dose 范围见 JSON） |
| 留出 GIMP | **不读取**；训练样本中 `gimp` 引用 **0**；`n_missing_pngs=0`、`n_bad_dirs=0` |
| 训练计划 | seed 0、epochs 80、batch 16、lr 3e-4；单次训练上限 ≤90 分钟（预计 ≤15 分钟 GPU；实际耗时在 M553 记录） |
| 同协议基线计划 | 本地 Qwen3-VL-8B-Instruct 4-bit 在 GIMP 留出 20 任务同 `(current screenshot, target template)` 输入协议下预测统一 dose；**8B 非 10¹⁰；10¹⁰ 本地不可得→明确边界**；仅评估、不调参 |
| dry-run 判定 | `prep_ok=true`；编译通过；`check_status_numbers.py` 通过 |

## 2. 边界

- 仅脚本/dry-run；0 训练/0 采集/0 推理/不启动应用；GIMP 留出目录零读取；样本量小（三应用合计 129 状态样本，20 任务/应用）是已知边界，Phase-1 结果须如实标注；单模板 Task A；10⁷–10⁸ 仅此 13.7M 单架构，不宣称覆盖整个规模区间。

## 3. 下一步（`M553`：Phase-1 正式训练（1 次训练 run，≤90min）——GIMP 留出不接触；0 采集）

- 预注册草案：写 `M553_PREREG.md` + `experiments/computer_use/m553_phase1_train.py`（复用 m552 模型/样本定义）：仅加载 3 训练应用 129 样本（pre+post 状态；GIMP 路径断言 0），seed 0、80 epochs、batch 16、lr 3e-4、MSE(dose/15)，GPU 本地训练（记录训练秒/最终 loss），保存 `artifacts/computer_use/m5v/phase1_screenshot_target_v1/policy_phase1_dualnet_m553.pt`；训练后**离线**在留出 GIMP 20 任务 pre→target 样本上评测（不调用 GIMP 调参；成功判定用冻结 M550 检测器+tol=0.004；dose exact/hit±1/MAE），同时记录训练应用内验证；**判定 553-train-ok = 1 次训练 run 完成 + checkpoint 保存 + 留出 GIMP 20 任务离线指标写出**；0 采集；单次≤90min；随后 M554 审计/收口，M555 同协议 Qwen3-VL-8B 留出对照。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-24 | v1.0 | M552：H' Phase-1 训练脚本准备 **552-prep-ok**（13,699,585 参数 10⁷–10⁸ 双帧策略；三训练应用 129 样本；GIMP 引用 0；编译+dry-run；0 训练/0 采集/0 推理/不启动应用） |
