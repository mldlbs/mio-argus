# M482 结果：旋转 v2 非对称 5° 网格数据集 v2 采集 **collected-ok**——45/45 任务有效、45 步/45 张唯一 392×248 PNG、角度全部精确、QGIS 恢复；1 次采集/0 训练

> 日期：2026-12-23（今日训练 0.8/600 分钟；采集 1→2、cap null）　预注册：`M482_PREREG.md`（482-collected-ok = 45/45 有效、deg 全精确、PNG 无重复/坏、无残留、QGIS canonical；partial ≥36；fail <36）
> 成本：**1 次采集、0 训练**（墙钟 1382.6s ≈ 23.0 分钟）。

---

## 1. 结果（非对称旋转 5° 网格：ProbeCube + 蓝子标记 A/B（`hide_select=True`），ortho 8.0；`R Z <deg> Enter`，5° 步长；start_deg∈[−120,120] step 5、target_deg∈[−150,150]；45 新任务 seed31（排除 M472/M478 全部配对）；GUI focus/关 splash → magenta 检测 → 点击选中 → 选区校验 R Z 5 / R Z −5 → 每步 392×248 PNG + oracle dose=clamp(round((target−cur)/5),−8,8) 键 → `R Z (dose×5) Enter`+Ctrl+S → headless rotation_euler deg 校验 ±0.05°）

- **Summary**：`n_tasks=45, n_valid=45, n_steps=45, n_pngs=45, n_unique_pngs=45, dup_groups=0, bad_png=0, deg_bad=0, resets_ok=45, selection_ok=45, remaining_pids=[], qgis_ok=true, verdict=collected-ok`。
- **判定 482-collected-ok**：45/45 有效、45 步全精确、45 张 PNG 全唯一非退化、无残留 Blender pid、QGIS canonical 精确恢复；`hide_select` 标记 45/45 一次选中。
- **数据**：`artifacts/computer_use/m5v/sprint3_blender_rot_v2_asym_5deg/manifest.json`（45 任务/45 步、PNG 路径、start_deg/target_deg/dose、meta.step_deg=5）；`blends/`、`pngs/`。结果 JSON：`results/computer_use/m482_blender_rot_asym_5deg_collection.json`。
- 备注：任务 45 中每任务 1 步（delta 10–40° 均 ≤ 8 键×5°=40°）；日志标签仍显示“/30”为沿用模板字符串，不影响计数。

## 2. 边界

- 5° 网格非对称旋转数据集 v2；1 次采集、0 训练、0 策略、0 live 评测；样本量 45 任务/45 截图（较 v1 30 任务/截图提升 1.5×，网格 3× 更细）；是否改善离线/live 待 M483+ 训练验证。

## 3. 下一步（`M483`：旋转 v2 5° 网格策略训练——127,009 参数 single-head，同 M479 配方；1 次训练/0 采集）

- 预注册草案：数据 `sprint3_blender_rot_v2_asym_5deg/manifest.json`（x_norm 180、step 5°、max_keys 8、bounds [−150,150]）；dense 训练配对（以 key 偏移定义 old ±{2,3,4,5,6,8}、near ±{0,1,2}、extra ±{7}，×5°，bounds 过滤去重）；留出 task%5==0 expanded 评估；single-head `PixelPolicyInkscapeXOnly` 127,009 参数 loss 1000·MSE(pred/180)，AdamW wd=0.1 lr3e-4 余弦 400 epochs batch32 clip5 GPU seed0；留出 x MAE（度）、dose exact/hit±1、near_target_exact、no_op；**对照 M479（15° 数据集：x MAE 11.40°、exact 0.6951）检验更细网格/更多任务是否改善**；保存检查点 `sprint3_blender_rot_v2_asym_5deg/policy_blender_rot_asym_5deg_v1_m483.pt` + `results/computer_use/m483_blender_rot_asym_5deg_policy_v1.json` + `M483_RESULTS.md`；**判定 483-ok = 训练完成且留出指标保存**；1 次训练/0 采集；stop_rule ≤20 分钟。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-23 | v1.0 | M482：旋转 v2 非对称 5° 网格数据集 v2 采集 **collected-ok**（45/45 任务、45 步/45 唯一 PNG、deg 全精确、hide_select 一次选中、QGIS 恢复；1 次采集/0 训练，墙钟 1382.6s）；下一步 M483 5° 网格策略训练 |
