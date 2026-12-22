# M464 结果：Blender z 轴第二任务模板数据集 v1 采集 **collected-ok**——30/30 有效、31 步/31 张唯一 392×248 PNG、dz 全部精确、QGIS 恢复；1 次采集/0 训练

> 日期：2026-12-22（今日训练 187.9/600 分钟；采集 0→**1**、cap null）　预注册：`M464_PREREG.md`（464-collected-ok = 30/30 有效且 dz 全部精确、无重复/坏 PNG、无残留 pid、QGIS canonical 恢复；partial ≥24；fail <24 或清理失败）
> 成本：**1 次采集、0 训练**（墙钟 949.0s ≈ 15.8 分钟）。

---

## 1. 结果（Blender z 模板：ProbeCube @ (0,0,start_z)，target_z = start_z ± k（K_CHOICES=[2,3,4,5,6,7,8,10,12]），start_z∈[-4,4]、target_z∈[-6,6]，ortho_scale 16.0；30 任务 seed24；headless 生成 .blend → GUI focus/关 splash → magenta 检测 → 选区校验 G Z 1/−1 → 每步 392×248 截图 + oracle dose=clamp(round(target_z−z_cur),−8,8) → `G Z dose Enter`+Ctrl+S → headless location.z 校验；记录 z_before/target_z/dose/z_after/dz）

- **Summary**：`n_tasks=30, n_valid=30, n_steps=31, n_pngs=31, n_unique_pngs=31, dup_groups=0, bad_png=0, dz_bad=0, resets_ok=30, selection_ok=30, remaining_pids=[], qgis_ok=true (minimized/restored true), verdict=collected-ok`。
- **判定 464-collected-ok**：30/30 有效、31 步全部 `dz == dose`（精确）、31 张 PNG 全唯一且非退化、无残留 Blender pid、QGIS canonical 精确恢复。
- **数据**：`artifacts/computer_use/m5v/sprint3_blender_z_v1/manifest.json`（含 30 任务、31 步配对、PNG 相对路径、target_z/start_z/dose）；`blends/`（30 .blend）、`pngs/`（31 PNG）。结果 JSON：`results/computer_use/m464_blender_z_collection.json`。
- 备注：30 任务中 29 任务 1 步完成、task27 等 0 步容差内（正负方向 |Δ|≤0.25 时 0 步）——与 M411 一致；本步仅采集，不宣称策略/泛化。

## 2. 边界

- 第二任务模板（Blender z 轴）数据集 v1；1 次采集、0 训练、0 策略、0 live 评测；不宣称第二模板已训练/泛化；样本量 30 任务/31 步较小。

## 3. 下一步（`M465`：Blender z 轴策略 v1 训练——127,009 参数 single-head 像素策略，dense 配对，固定留出 task%5==0；1 次训练，0 采集）

- 预注册草案：数据 `sprint3_blender_z_v1/manifest.json`（x_norm 20、step 1.0、max_keys 8、bounds [−6,6]）；dense 训练配对（orig + old ±{3,4,6,8} + near ±{0,1,2} + 额外中间偏移 ±{5,7}，bounds 过滤去重），留出 task%5==0 用 expanded 配对评估；single-head `PixelPolicyInkscapeXOnly` 127,009 参数 loss 1000·MSE，AdamW wd=0.1 lr3e-4 余弦 400 epochs batch32 clip5 GPU seed0；报告留出 x MAE/dose exact/hit±1/near_target_exact/no_op；保存检查点 `artifacts/computer_use/m5v/sprint3_blender_z_v1/policy_blender_z_v1_m465.pt` + `results/computer_use/m465_blender_z_policy_v1.json` + `M465_RESULTS.md`；**判定 465-ok = 训练完成且留出指标保存**；1 次训练、0 采集；stop_rule ≤20 分钟。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-22 | v1.0 | M464：Blender z 轴第二任务模板数据集 v1 采集 **collected-ok**（30/30 有效、31 步/31 唯一 PNG、dz 全精确、QGIS 恢复；1 次采集/0 训练，墙钟 949s）；下一步 M465 z 策略 v1 训练 |
