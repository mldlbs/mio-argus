# M478 结果：旋转 v2（非对称物体）数据集 v1 采集 **collected-ok**——30/30 有效、30 步/30 张唯一 392×248 PNG、角度全部精确、QGIS 恢复；hide_select 标记一次选中；1 次采集/0 训练

> 日期：2026-12-23（今日训练 0/600 分钟；采集 0→1、cap null）　预注册：`M478_PREREG.md`（478-collected-ok = 30/30 有效、deg 全部精确、PNG 无重复/坏、无残留 pid、QGIS canonical；partial ≥24；fail <24）
> 成本：**1 次采集、0 训练**（墙钟 958.9s ≈ 16.0 分钟）。

---

## 1. 结果（非对称旋转模板：品红 ProbeCube @ (0,0,0) + 蓝色子标记 A(0.9,−0.9,0.9)/B(0.9,0.9,−0.9)（`hide_select=True`），ortho_scale 8.0；15° 网格 `R Z <deg> Enter` + Ctrl+S；start_deg∈[−120,120]、target_deg∈[−150,150]；30 新任务 seed29 排除 M472 的 30 个配对；GUI focus/关 splash → magenta 检测 → 点击选中（标记 hide_select，点击落到父对象）→ 选区校验 R Z 15 / R Z −15 → 每步 392×248 PNG + oracle dose=clamp(round((target−cur)/15),−8,8) 键 → `R Z (dose×15) Enter` + Ctrl+S → headless rotation_euler deg 校验 ±0.05°）

- **Summary**：`n_tasks=30, n_valid=30, n_steps=30, n_pngs=30, n_unique_pngs=30, dup_groups=0, bad_png=0, deg_bad=0, resets_ok=30, selection_ok=30, remaining_pids=[], qgis_ok=true, verdict=collected-ok`。
- **判定 478-collected-ok**：30/30 有效、30 步 `delta_deg == dose×15` 全部精确、30 张 PNG 唯一非退化、无残留 Blender pid、QGIS canonical 精确恢复；**`hide_select=True` 标记方案验证有效**（30/30 点击选中父对象一次通过，解决 M477 attempt1 的子标记抢点击问题）。
- **数据**：`artifacts/computer_use/m5v/sprint3_blender_rot_v2_asym/manifest.json`（含 30 任务、30 步、PNG 相对路径、start_deg/target_deg/dose、meta.asymmetric=true）；`blends/`、`pngs/`。结果 JSON：`results/computer_use/m478_blender_rot_asym_collection.json`。

## 2. 边界

- 非对称旋转数据集 v1；1 次采集、0 训练、0 策略、0 live 评测；样本量 30 任务/30 步；是否解决部分可学待 M479 训练验证。

## 3. 下一步（`M479`：旋转 v2 非对称策略 v1 训练——127,009 参数 single-head，dense 配对，固定留出 task%5==0；1 次训练/0 采集）

- 预注册草案：数据 `sprint3_blender_rot_v2_asym/manifest.json`（x_norm 180、step 15°、max_keys 8、bounds [−150,150]）；dense 训练/expanded 留出（同 M473 配对规则），single-head `PixelPolicyInkscapeXOnly` 127,009 参数 loss 1000·MSE(pred/180)，AdamW wd=0.1 lr3e-4 余弦 400 epochs batch32 clip5 GPU seed0；留出 x MAE（度）、dose exact/hit±1/near_target_exact/no_op；**对照 M473 原立方体 v1（x MAE 15.641、exact 0.5125、hit±1 0.8375、near 0.6333）检验对称性破缺是否修复部分可学**；保存检查点 `sprint3_blender_rot_v2_asym/policy_blender_rot_asym_v1_m479.pt` + `results/computer_use/m479_blender_rot_asym_policy_v1.json` + `M479_RESULTS.md`；**判定 479-ok = 训练完成且留出指标保存**；1 次训练/0 采集；stop_rule ≤20 分钟。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-23 | v1.0 | M478：旋转 v2 非对称物体数据集 v1 采集 **collected-ok**（30/30 任务、30 步/30 唯一 PNG、deg 全精确、hide_select 标记一次选中、QGIS 恢复；1 次采集/0 训练，墙钟 958.9s）；下一步 M479 非对称旋转策略训练 |
