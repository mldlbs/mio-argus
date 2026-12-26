# M650 结果：扩增训练域数据集构建核对 **650-ok**——旧 387 样本 + seed63 新 **134 样本** = **521 样本**（+34.6%）；新样本 Scribus 47 / Inkscape 49 / Blender 38（剔除 Blender task11）；0 gimp、0 缺失文件、0 重复键；0 训练/0 采集，1.44s

> 日期：2026-12-26（今日训练 3/3 次周六非工作日额度已满、34.46 分钟；采集 5 cap null）　预注册：`M650_PREREG.md`（650-ok = manifest 构建 + 全部断言/核对通过 + JSON/MD + check_status_numbers 通过）
> 成本：**0 训练、0 采集**，离线 CPU 1.44s；输出 manifest `artifacts/computer_use/m5v/phase1_screenshot_target_v1/expanded_seed63_manifest.json`（gitignored）与核对 JSON `results/computer_use/m650_expanded_dataset_check.json`。

## 1. 核对结果（`experiments/computer_use/m650_expanded_dataset_check.py` → `results/computer_use/m650_expanded_dataset_check.json`）

| 项目 | 数值 |
|---|---:|
| 旧样本（m574 build_combined_samples：seed60/61/62 三 app） | **387**（Scribus 132 / Inkscape 135 / Blender 120） |
| seed63 新样本 | **134**（Scribus 47 = 20 pre+27 post；Inkscape 49 = 20+29；Blender 38 = 19+19） |
| **扩增后总样本** | **521**（+134，+34.6%） |
| 新样本位移分布（|Δx|/step 键：≤5 / 6–12 / >12） | 85 / 25 / 24 |
| 旧 387 位移分布（同口径） | 240 / 86 / 61 |
| 全 521 位移分布 | 325 / 111 / 85 |
| 剔除行 | Blender task11（`not_success_or_no_target_template`）1 行 |
| 核对断言 | no_gimp_anywhere true；missing_files 0；duplicate_sample_keys 0 |

- 说明：样本构造与 m574 `build_combined_samples` 完全同规则（pre + 每 step post 帧，`d_norm=center(target_template)−center(current)`，`dose_y=clamp_dose((target_x−x)/step)/MAX_DOSE`）；硬断言无 gimp、全部帧路径存在、无重复；GIMP 留出集未动。

## 2. 下一步（`M651`：扩增数据 seed7 加权损失训练准备——预注册 + 训练/评估脚本（读 521 样本 manifest），仅静态编译/预算闸门自测，**不训练**；0 采集）

- 预注册草案：`experiments/computer_use/m652_weighted_loss_seed7_expanded_train.py`：从 `expanded_seed63_manifest.json` 读 521 样本（硬断言 no gimp、521、路径存在）；同 M643 加权损失变体 `mean(w*(pred−y)^2), w=|y|/mean(|y|)`、新 seed7、Batch16、LR3e-4、400ep、在线水平翻转等变增强 p=0.5 标签取负；运行预算闸门（同 M643：日期/runs/minutes/无并发；今日 3/3 会 blocked_by_budget）；`--check-gate` 自测不训练；checkpoint `policy_phase1_pixelshift_flip_m652_seed7_expanded_weighted.pt`；训练后 GIMP seed60/61/62 离线评估：seed7_tta、five_12345_tta 复现、five_23457_tta（seeds2–5+7）、five_12347_tta、six_012345 复现、six_123457_tta（seeds1–5+7）等，平行报告不调参；参数量 ≤6×13.7M=82.2M <1e8。
- 判定 651-prep-ok = 预注册/脚本写入 + py_compile 通过 + `--check-gate` 输出 blocked_by_budget（今日 3/3）+ nightly_audit --fast PASS + 0 训练/0 采集；跨日预算重置后先执行 M643 seed6（原 387），随后 M652 seed7（扩增 521 数据）。

## 3. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-26 | v1.0 | M650：扩增训练域数据集构建核对 **650-ok**（旧 387 + seed63 新 134 = 521 样本 +34.6%；新 Scribus 47/Inkscape 49/Blender 38；剔除 Blender task11；0 gimp/0 缺失文件/0 重复；1.44s） |
