# M472 结果：Blender 旋转（第三任务类型）数据集 v1 采集 **collected-ok**（attempt2 修复后）——30/30 有效、30 步/30 张唯一 392×248 PNG、角度全部精确、QGIS 恢复；1 次采集/0 训练

> 日期：2026-12-22（今日训练 190.1/600 分钟；采集 1→2、cap null）　预注册：`M472_PREREG.md`（472-collected-ok = 30/30 有效、deg 全部精确、PNG 无重复/坏、无残留 pid、QGIS canonical；partial ≥24；fail <24）
> 成本：**1 次采集（2 次 bulk 运行：attempt1 fail + attempt2 修复后成功）、0 训练**（成功运行墙钟 955.8s ≈ 15.9 分钟）。

---

## 1. 结果（旋转模板：ProbeCube @ (0,0,0)，ortho_scale 8.0；`R Z <deg> Enter`，15° 网格；start_deg∈{−120..120 step 15}、target_deg=start_deg±k×15（k∈{2..8}，target∈[−150,150]）；30 任务 seed27；GUI focus/关 splash → magenta 检测 → 选区校验 R Z 15 / R Z −15（rotation_euler 归一 ±180）→ 每步 392×248 PNG + oracle dose=clamp(round((target−cur)/15),−8,8) 键 → `R Z (dose×15) Enter` + Ctrl+S → headless rotation_euler deg 校验 ±0.05°）

- **Attempt1（fail）**：30 任务仅 2 有效（resets_ok 2、selection 9）——原因：生成 .blend 时未写入初始 `rotation_euler.z = radians(start_deg)`，导致非 0 起始角任务 reset 失败；机械 bug 已修。
- **Attempt2（collected-ok）**：生成脚本写入初始旋转角并清理旧 PNG 后重跑：
  - `n_tasks=30, n_valid=30, n_steps=30, n_pngs=30, n_unique_pngs=30, dup_groups=0, bad_png=0, deg_bad=0, resets_ok=30, selection_ok=30, remaining_pids=[], qgis_ok=true, verdict=collected-ok`。
- **判定 472-collected-ok**：30/30 有效、30 步 `delta_deg == dose×15` 全部精确（±0.05°）、30 张 PNG 唯一非退化、无残留 Blender pid、QGIS canonical 精确恢复。
- **数据**：`artifacts/computer_use/m5v/sprint3_blender_rot_v1/manifest.json`（含 30 任务、30 步配对、PNG 相对路径、start_deg/target_deg/dose）；`blends/`、`pngs/`。结果 JSON：`results/computer_use/m472_blender_rot_collection.json`。

## 2. 边界

- 第三任务类型（旋转/非平移）数据集 v1；1 次采集、0 训练、0 策略、0 live 评测；样本量 30 任务/30 步较小；不宣称旋转任务已训练/泛化。

## 3. 下一步（`M473`：Blender 旋转策略 v1 训练——127,009 参数 single-head，dense 配对，固定留出 task%5==0；1 次训练/0 采集）

- 预注册草案：数据 `sprint3_blender_rot_v1/manifest.json`（x_norm 180、step 15.0°、max_keys 8、bounds [−150,150] 度）；dense 训练配对（以 key 偏移定义：orig + old keys ±{2,3,4,5,6,8} + near ±{0,1,2} + 额外 ±{7}，target 按 bounds 过滤去重），留出 task%5==0 用 expanded 配对评估；single-head `PixelPolicyInkscapeXOnly` 127,009 参数 loss 1000·MSE(pred_deg/180)，AdamW wd=0.1 lr3e-4 余弦 400 epochs batch32 clip5 GPU seed0；报告留出 x MAE（度）、dose exact/hit±1、near_target_exact、no_op；保存检查点 `artifacts/computer_use/m5v/sprint3_blender_rot_v1/policy_blender_rot_v1_m473.pt` + `results/computer_use/m473_blender_rot_policy_v1.json` + `M473_RESULTS.md`；**判定 473-ok = 训练完成且留出指标保存**；1 次训练、0 采集；stop_rule ≤20 分钟。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-22 | v1.0 | M472：Blender 旋转数据集 v1 采集 **collected-ok**（30/30 任务、30 步/30 唯一 PNG、deg 全精确、QGIS 恢复；attempt1 初始角度缺失 fail→修复后 attempt2 成功；1 次采集/0 训练，墙钟 955.8s）；下一步 M473 旋转策略 v1 训练 |
