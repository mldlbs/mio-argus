# M517 预注册（跨类别零样本迁移只读离线探针——4 检查点 × 4 类别 holdout PNG；0 训练/0 采集）

> 日期：2026-12-23（今日训练 6.78/600 分钟；采集 3、cap null；本步 **0 训练、0 采集**，blocking-instrument 只读离线前向；墙钟 ≤15 分钟）
> 背景：最终缺口表（M486 §6/M510）列“无跨类别零样本迁移”为剩余边界但此前未量化；本步离线把四个 best 检查点（Inkscape m451 bs32、Scribus old m451 bs64、Blender m447、GIMP m450 s2）交叉评到其他类别既有 manifest 的 task%5==0 holdout PNG steps（8/10/6/10 步）上，量化 16 个有序对（4 同类 sanity + 12 跨类）的 dose exact/hit±1/MAE/x 偏差。
> 协议：源检查点的 `x_norm` 归一化目标输入 `target/src_x_norm`、输出 `pred_x = out*src_x_norm`；dose 用**目标类别**的 step/max_keys 计算（`clamp(round((target-pred_x)/step))`）；true dose 用目标 x_before；全部只读既有 PNG/检查点，不启动应用、不重训、不采集。
> `moves:` 主命题 P2 边界：量化跨类别零样本迁移（负/正结果如实记录；0 采集/0 训练）。
> `expected_delta:` `experiments/computer_use/m517_cross_category_zero_shot.py` + `results/computer_use/m517_cross_category_zero_shot.json` + `M517_RESULTS.md`：16 对矩阵每对 n/exact/hit1/MAE/x_bias/x_mae + 同类别 sanity 4 对 + 跨类汇总；**判定 517-probe-ok = 16 对（12 跨类 + 4 sanity）全部完成并保存 JSON**；0 训练/0 采集。
> `stop_rule:` 只读离线推理（既有检查点 + 既有 PNG）；≤15 分钟；0 训练/0 采集；不启动应用、不下载模型；不改既有结果 JSON；中断保存部分 JSON。

## 1. 判定（锁定）
- **517-probe-ok**：16 对全部完成 + JSON/MD 保存（跨类结果负/正如实）；
- **partial**：部分完成；**fail**：无法加载检查点/数据。

## 2. 边界
- 只读离线探针：跨应用单位/坐标体系/截图外观不同，仅说明现有策略的直接零样本迁移能力，不代表微调/多任务训练后的迁移上限；0 训练/0 采集。
