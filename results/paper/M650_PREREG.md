# M650 预注册（扩增数据集构建核对：旧 387 样本 + seed63 三 app（剔除 Blender task11）→ ~500 样本 manifest；0 训练/0 采集；~2 分钟）

> 日期：2026-12-26（今日训练 3/3 次周六非工作日额度已满、34.46 分钟；采集 5 cap null；本步 **0 训练、0 采集**，仅离线读取/核对；墙钟 ≤10 分钟；距 last_run 29 分钟）
> 背景：M646/M647/M648 完成 seed63 训练域三 app 采集（Scribus 20/20、Inkscape 20/20、Blender 19/20 partial task11 `magenta_not_detected` = 59 有效任务）；M643 seed6 加权损失训练排队待跨日预算重置；本步用与 m574 `build_combined_samples` 完全相同的 Phase-1 样本构造规则合并旧 387 样本与 seed63 新任务，构建核对扩增训练数据集 manifest（约 500 样本），为后续 seed7 训练准备。
> - `experiments/computer_use/m650_expanded_dataset_check.py`：① 调用 m574 `build_combined_samples()` 得旧 387 样本（seed60/61/62 三 app；硬断言无 gimp）；② 对 seed63 三 app 采集 JSON（m646 scribus/step1.0、m647 inkscape/step2.0、m648 blender/step1.0）：跳过非 success/缺 target_template_png/`target_template.ok=False`/generic_center 失败行（即 Blender task11 被剔除）；按 m574 同规则为每任务生成 pre 样本与每 step post 样本：`dose_y=clamp_dose((target_x - x)/step)/MAX_DOSE`、`d_norm=c_tpl - c_cur`；③ 合并 manifest 写入 `artifacts/computer_use/m5v/phase1_screenshot_target_v1/expanded_seed63_manifest.json`（gitignored）并输出 `results/computer_use/m650_expanded_dataset_check.json`：总样本数、旧/新增各 app 样本数（pre/post）、位移分布（|target_x-x_cur|/step 键：≤5 / 6–12 / >12）、硬断言 manifest 无 'gimp' 字符串/路径、所有 current_png/target_png 文件存在、无重复 (source_json, task, frame_kind)、新样本 app 标签一致；**判定 650-ok = manifest 构建 + 全部核对通过 + check_status_numbers 通过**；0 训练/0 采集；不调参、不触碰 GIMP 数据/结果。

## 1. 判定（锁定）
- **650-ok**：扩增 manifest 构建 + 全部断言/核对通过 + JSON/MD + check_status_numbers 通过；
- **partial**：缺项；**fail**：构建或断言失败。

## 2. 边界
- 仅训练域数据工程核对（0 训练/0 采集）；GIMP 留出零训练/零调参；不宣称 H' 已解。
