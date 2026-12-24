# M551 结果：H' Phase-1 GIMP v1 留出应用采集 **collected-ok**——20/20 有效、5 类帧齐全、104 PNG/84 唯一、20 dup 全有意、0 意外 dup、无残留、QGIS canonical ok；冻结通用评估（M550 检测器+tol=0.004）GIMP 留出 20/20 正确、错误模板 FPR 5.00%；1146.6s；0 训练/1 采集

> 日期：2026-12-24（今日训练 0/600 分钟；采集 3→4，cap null）　预注册：`M551_PREREG.md`（551-collect-ok = 20/20 有效 + 5 类帧齐全 + 无坏图/意外 dup + 无残留 + QGIS canonical ok）
> 成本：**0 训练**、1 次采集会话（1146.6s = 19.11 分钟 ≤30 分钟）。

---

## 1. 采集结果（`experiments/computer_use/m551_phase1_gimp_collect.py`；GIMP v1 **留出应用，仅评估数据**；20 任务 seed60 与 m544 dry-run 同生成器；协议参考 m420/m454；数据 `artifacts/computer_use/m5v/phase1_screenshot_target_v1/gimp_v1/`，gitignored）

| 指标 | 结果 |
|---|---|
| n_tasks / n_valid | 20 / **20**（reset/selection/success/template 全 ok） |
| n_steps | 24 |
| n_pngs / n_unique / 总 dup 组 | 104 / 84 / 20 |
| dup 构成 | **20 组 intentional `noop_01 == final_post`**；0 意外 dup |
| bad_png / frame_types_ok | 0 / **True**（pre/target_template/post/noop/undo） |
| remaining_pids / QGIS canonical | [] / **ok** |
| 墙钟 | 1146.6s（19.11 分钟） |

## 2. 冻结留出评估（**不用于调参**；M550 忽略贴边检测器 + 共享 tol=0.004，GIMP 零接触规则/阈值/模型选择）

| 指标 | 结果 |
|---|---|
| 最终帧 vs 目标模板中心差（n=20） | 中位 0.0、max **0.0009**（远小于 tol 0.004） |
| 冻结 tol=0.004 success | **20/20 = 1.000** |
| wrong-template FPR（all-pairs 380 对；无同 target 重复） | **19/380 = 5.00%**（≤5% 门槛边缘；记录边界，不用 GIMP 回调阈值） |
| noop diff / changed diff / undo diff（中位） | **0.0** / **0.152** / **0.029** |

- 判定 **551-collect-ok**：20/20 有效、5 类帧齐全（pre/target_template/post/noop/undo）、无坏图、无意外 dup、无残留进程、QGIS canonical ok。
- 意义：四应用 Phase-1 Task A 数据齐全——训练数据 Inkscape/Scribus/Blender 各 20 任务，留出 GIMP 20 任务（全程不参与训练/检测器/阈值选择）；冻结通用评估在留出 GIMP 上 20/20 正确、FPR 5.00%（边缘边界，如实记录）。

## 3. 边界

- 1 次 GIMP 采集会话（0 训练）；GIMP 留出只评估，不调参；单模板 Task A；wrong-template FPR 恰 5.00% 属门槛边缘；通用评估只验证视觉判定可判性，不代表策略已训练/成功（模型训练尚未开始）。

## 4. 下一步（`M552`：Phase-1 训练脚本准备/预注册——只读/脚本/dry-run，不训练；GIMP 留出不接触）

- 预注册草案：写 `M552_PREREG.md` + `experiments/computer_use/m552_phase1_train_prep.py`（只读脚本/dry-run）：定义 10⁷–10⁸ 参数跨应用策略架构（如 10–20M 参数双帧 current+target 输入 CNN/适配头），验证参数量落 10⁷–10⁸（打印/记录）；训练数据仅 Inkscape/Scribus/Blender 的 pre/target/post/noop/undo 帧（不读取 GIMP 目录/不把 GIMP 路径写入训练 manifest）；固定 split/seed/epochs/batch/预算估计（单次≤90min）；定义同协议 Qwen3-VL-8B 留出对照计划；dry-run 检查样本计数、张量形状、参数量与目标域；**552-prep-ok = 脚本编译+dry-run 通过且参数量 10⁷–10⁸ 验证 + check_status_numbers**；0 训练/0 采集/0 推理/不启动应用；M553 再正式训练（预注册+预算+单次≤90min）。

## 5. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-24 | v1.0 | M551：H' Phase-1 GIMP 留出应用采集 **collected-ok**（20/20 有效、5 类帧齐全、104 PNG/84 唯一、20 有意 dup、0 意外 dup、无残留、QGIS canonical ok；冻结留出评估 20/20 正确/FPR 5.00%；1146.6s；0 训练/1 采集） |
