# M648 结果：训练域数据扩增——Blender v1 seed63 Phase-1 Task A 采集 **648-partial**——19/20 valid（task11 target_template `magenta_not_detected`）、20 步、99 帧/75 unique（20 intentional noop=post + 4 pre==undo 身份帧）、0 bad png、检测器 17/19=0.8947（中心差 max 0.585 异常任务）、无残留/QGIS canonical ok、947.2s（15.8 分钟）；0 训练、1 采集

> 日期：2026-12-26（今日训练 3/3 次周六非工作日额度已满、34.46 分钟；采集 4→5、cap null 不限）　预注册：`M648_PREREG.md`（648-collect-ok = 20/20 valid + JSON/MD + 无残留 + QGIS canonical ok；否则 partial 如实记录）
> 成本：**0 训练、1 次采集（947.2s = 15.8 分钟）**；训练域数据（Blender），GIMP 留出集未触碰。

## 1. 采集结果（`experiments/computer_use/m648_blender_seed63_collect.py` → `results/computer_use/m648_blender_seed63_collection.json`；数据 `artifacts/computer_use/m5v/phase1_screenshot_target_v1/blender_v1_seed63/`）

| 指标 | 值 |
|---|---|
| 任务 / valid | 20 / **19**（task 11 `target_template` 失败 `magenta_not_detected`；其余 19 任务 reset/selection/success/tpl 全过） |
| 步骤总数 / 帧数 | 20 步 / 99 png（75 unique；24 duplicate groups = 20 intentional `noop=last_post` + 4 `pre==undo` 身份帧（task 4/9/11/14，脚本模板未计入 intentional）；0 bad png） |
| 帧类型完整性 | frame_types_ok **false**（因 task11 缺 target_template） |
| 泛型检测器校准（tol 0.004） | 17/19 = 0.8947；abs_center_diff median 0.0 / max 0.585（异常值）；noop 差 0.0；changed null；undo 0.335 |
| wrong-template FP（342 对） | 22/342 = 0.0643 |
| 环境 | remaining_pids []、QGIS canonical ok（scale 318059.1985） |
| 秒数 / verdict | 947.2s / **partial**（按预注册 15–19 valid） |

- 说明：seed63 训练域三 app 采集完毕（Scribus 20/20 M646、Inkscape 20/20 M647、Blender 19/20 M648 = 59 有效任务）；task11 缺 target_template 不计入训练样本（可按需剔除该任务）；GIMP 留出未动；总计扩增约 +100–120 样本供后续训练（M643 seed6 用原 387 样本预注册；扩增数据后续训练单独预注册）。

## 2. 下一步（`M649`：M648 收口 + 扩增数据集构建/核对——0 训练/0 采集；~2 分钟）

- 预注册草案：只读更新 `M5_REAL_GUI_REPORT.md`（M648 表/partial 说明）+ `M486_CLAIM_GAP_ANALYSIS.md` §8（记录 M648 partial；seed63 扩增 59 有效任务；M643 加权损失 seed6 仍排队待跨日）；并预注册 M650 离线**扩增数据集构建核对**（将 m545/m547/m549 seed60 + m570 seed61 + m573 seed62 的 387 样本 与 seed63 三 app 采集 JSON（m646/m647/m648，剔除 task11）合并为 ~500 样本 manifest，硬断言无 gimp；报告 per-app 样本数/位移分布；0 训练/0 采集）；随后跨日额度重置后 M643 先跑原 387 样本加权损失 seed6，再视结果训练 seed7（扩增数据）。

## 3. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-26 | v1.0 | M648：训练域扩增 Blender v1 seed63 采集 **648-partial**（19/20 valid，task11 magenta_not_detected；20 步、99 帧/75 unique、20 noop=post + 4 pre==undo 身份帧、0 bad png；检测器 17/19；无残留/QGIS ok；947.2s；0 训练 1 采集） |
