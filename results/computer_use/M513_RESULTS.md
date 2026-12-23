# M513 结果：只读复现清单 **513-ok**——最终检查点/数据集/脚本/证据 41/41 路径核验全部存在；只读，0 训练/0 采集/0 推理

> 日期：2026-12-23（今日训练 6.78/600 分钟；采集 3 cap null）　预注册：`M513_PREREG.md`（513-ok = 清单写入且路径存在性核验且 check_status_numbers 通过）
> 结果：**41/41 路径存在**（missing：[]）；0 训练/0 采集/0 推理。

## 1. 复现清单（路径 / 存在 / 角色）

| 路径 | 存在 | 角色 |
|---|---|---|
| `artifacts/computer_use/m5v/sprint_m437_ablation/inkscape_v7_dense_wd01_bestlr_bs32_m451.pt` | ✅ | Inkscape best 检查点 (M451 bs32, 127,009 params) |
| `artifacts/computer_use/m5v/sprint_m437_ablation/scribus_v1_dense_wd01_bestlr_bs64_m451.pt` | ✅ | Scribus 旧 best 检查点 (M451 bs64, 对照) |
| `artifacts/computer_use/m5v/sprint_m437_ablation/blender_v1_dense_wd01_m447.pt` | ✅ | Blender best 检查点 (M447) |
| `artifacts/computer_use/m5v/sprint_m437_ablation/gimp_v1_dense_wd01_bestlr_s2_m450.pt` | ✅ | GIMP best 检查点 (M450 s2) |
| `artifacts/computer_use/m5v/sprint4_scribus_right_v1/policy_scribus_right_v1_m506.pt` | ✅ | Scribus 右侧修复检查点 (M506, 127,009 params, live 20/20) |
| `artifacts/computer_use/m5v/sprint4_scribus_right_v1/manifest.json` | ✅ | Scribus 右侧 15 任务 manifest (M505) |
| `artifacts/computer_use/m5v/sprint3_scribus_v1/manifest.json` | ✅ | Scribus 原 30 任务 manifest (M404) |
| `artifacts/computer_use/m5v/sprint2_inkscape_fullscreen_v5/manifest.json` | ✅ | Inkscape v7 30 任务 manifest (M395) |
| `artifacts/computer_use/m5v/sprint3_blender_v1/manifest.json` | ✅ | Blender v1 30 任务 manifest (M411) |
| `artifacts/computer_use/m5v/sprint3_gimp_v1/manifest.json` | ✅ | GIMP v1 30 任务 manifest (M420) |
| `experiments/computer_use/m454_gimp_best_live_eval.py` | ✅ | GIMP best live 脚本 (M454) |
| `experiments/computer_use/m455_scribus_best_live_eval.py` | ✅ | Scribus best live 脚本 (M455) |
| `experiments/computer_use/m457_blender_best_live_retry.py` | ✅ | Blender best live 脚本 (M457) |
| `experiments/computer_use/m458_inkscape_best_live_eval.py` | ✅ | Inkscape best live 脚本 (M458) |
| `experiments/computer_use/m498_gimp_best_live_expansion.py` | ✅ | GIMP 扩样 live 20 脚本 (M498) |
| `experiments/computer_use/m498_inkscape_best_live_expansion.py` | ✅ | Inkscape 扩样 live 20 脚本 (M498) |
| `experiments/computer_use/m498_blender_best_live_expansion.py` | ✅ | Blender 扩样 live 20 脚本 (M498) |
| `experiments/computer_use/m498_scribus_best_live_expansion.py` | ✅ | Scribus 扩样 live 20 脚本 (M498) |
| `experiments/computer_use/m505_scribus_right_collection.py` | ✅ | Scribus 右侧采集脚本 (M505) |
| `experiments/computer_use/m506_scribus_right_train.py` | ✅ | Scribus 组合训练脚本 (M506) |
| `experiments/computer_use/m507_scribus_right_live_eval.py` | ✅ | Scribus 修复 live 复测脚本 (M507) |
| `results/computer_use/m454_gimp_best_live_eval.json` | ✅ | GIMP best live 10/10 结果 (M454) |
| `results/computer_use/m455_scribus_best_live_eval.json` | ✅ | Scribus best live 10/10 结果 (M455) |
| `results/computer_use/m457_blender_best_live_retry.json` | ✅ | Blender best live 10/10 结果 (M457) |
| `results/computer_use/m458_inkscape_best_live_eval.json` | ✅ | Inkscape best live 10/10 结果 (M458) |
| `results/computer_use/m498_gimp_best_live_expansion.json` | ✅ | GIMP 扩样 20/20 结果 (M498) |
| `results/computer_use/m498_inkscape_best_live_expansion.json` | ✅ | Inkscape 扩样 20/20 结果 (M498) |
| `results/computer_use/m498_blender_best_live_expansion.json` | ✅ | Blender 扩样 20/20 结果 (M498) |
| `results/computer_use/m498_scribus_best_live_expansion.json` | ✅ | Scribus 扩样 18/20 结果 (M498) |
| `results/computer_use/m502_scribus_right_boundary_diagnosis.json` | ✅ | Scribus 域外诊断 502-diagnosis-ok 结果 (M502) |
| `results/computer_use/m505_scribus_right_collection.json` | ✅ | Scribus 右侧采集 505-collect-ok 结果 (M505) |
| `results/computer_use/m506_scribus_right_train.json` | ✅ | Scribus 组合训练 506-train-ok 结果 (M506) |
| `results/computer_use/m507_scribus_right_live_eval.json` | ✅ | Scribus 修复 live 20/20 507-live-ok 结果 (M507) |
| `results/computer_use/m460_final_inference_cost.json` | ✅ | 最终前向成本 (M460: GPU 0.379–0.485ms) |
| `results/computer_use/m492_end_to_end_cost.json` | ✅ | 端到端成本拆解 (M492: 12.92–41.85s/task, 前向占比) |
| `results/computer_use/m488_vlm_same_task_baseline.json` | ✅ | Qwen3-VL-8B 零样本基线 16 对 (M488) |
| `results/computer_use/m490_vlm_calibrated_baseline.json` | ✅ | Qwen3-VL-8B few-shot 基线 16 对 (M490) |
| `results/computer_use/m500_vlm_explicit_calibration.json` | ✅ | Qwen3-VL-8B 显式标定基线 16 对 (M500) |
| `results/paper/M5_REAL_GUI_REPORT.md` | ✅ | 主报告（§1 诚实口径摘要、§6.2.9–§6.2.13） |
| `results/paper/M486_CLAIM_GAP_ANALYSIS.md` | ✅ | 缺口分析 + §6 最终对账 (M510) |
| `results/paper/GOAL_MILESTONES.md` | ✅ | 里程碑与变更记录 |

## 2. 复现命令样例（只读对照；运行 live/训练会消耗预算/需预注册）

- 离线成本：`python experiments/computer_use/m460_final_inference_cost.py`（结果 `m460_final_inference_cost.json`）
- 端到端成本拆解（只读）：`python experiments/computer_use/m492_end_to_end_cost.py`（结果 `m492_end_to_end_cost.json`）
- Scribus 域外诊断（只读离线）：`& artifacts\audit_env\Scripts\python.exe experiments\computer_use\m502_scribus_right_boundary_diagnosis.py`
- 右側采集（需预注册/1 采集会话）：`& artifacts\audit_env\Scripts\python.exe experiments\computer_use\m505_scribus_right_collection.py`
- 组合训练（需预注册/1 训练 run）：`& artifacts\audit_env\Scripts\python.exe experiments\computer_use\m506_scribus_right_train.py`
- 修复 live 复测（需预注册/live）：`& artifacts\audit_env\Scripts\python.exe experiments\computer_use\m507_scribus_right_live_eval.py`
- best live 复跑（四类，需预注册）：`m454/m455/m457/m458_*_live_eval.py` 与 `m498_*_best_live_expansion.py`
- 一致性检查：`python experiments/paper/check_status_numbers.py`

## 3. 边界

- 只读清单/存在性核验；未运行 live/训练/推理；0 采集。命令样例仅为指针，复跑需遵守 AUTONOMY 预注册/预算/防抖动与 QGIS canonical 要求；`artifacts/` 为 gitignored 本地产物。

## 4. 变更记录
| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-23 | v1.0 | M513：只读复现清单 **513-ok**（41/41 路径存在核验；检查点/数据/脚本/结果/报告索引 + 命令样例；只读；0 训练/0 采集） |
