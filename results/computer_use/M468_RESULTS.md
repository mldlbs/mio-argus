# M468 结果：联合策略 live 验证 **468-ok**——同一 127,009 参数 x+z 联合策略 live **20/20 strong**（x 10/10 12 步 + z 10/10 10 步，0 误差，restored_ok，QGIS 恢复）

> 日期：2026-12-22（今日训练 190.1/600 分钟；采集 1、cap null）　预注册：`M468_PREREG.md`（468-ok = 20 任务完成且两模板各自 ≥8/10 成功且 restored_ok；partial 任一模板 6–7 或恢复不满足；fail <6 或无法完成）
> 成本：**0 训练、0 采集**（live 评测 20 任务；墙钟 653.7s ≈ 10.9 分钟）。

---

## 1. 结果（同一检查点 `policy_blender_xz_joint_m467.pt`（127,009 参数，x_norm 20、step 1.0、max_keys 8，M467 在 Blender x M411 + z M464 合并 dense 训练集上训练）；x 模板 10 新任务 seed26（排除 M411 配对，ortho_scale 4.0，`G X dose`）+ z 模板 10 新任务 seed26（排除 M464 配对，ortho_scale 16.0，`G Z dose`）；两模板均用修复版选区（Esc/重检 magenta/悬停 0.3s/click/等待 0.6s/最多 5 次）与策略循环 ≤8 步 392×248 截图 + target/20 → pred → dose=clamp(round(target−pred),−8,8) → G X/Z dose Enter + Ctrl+S → headless location.x/z 校验；success |final−target|≤0.25）

| 模板 | n | success | reset | selection | 总步数 | final_err | verdict |
|---|---:|---:|---:|---:|---:|---|---|
| x（水平，M411 模板） | 10 | **10/10** | 10/10 | 10/10 | 12 | 全部 0.0 | **strong** |
| z（竖直，M464 模板） | 10 | **10/10** | 10/10 | 10/10 | 10 | 全部 0.0 | **strong** |
| **合计** | **20** | **20/20** | 20/20 | 20/20 | **22** | 全部 0.0 | **strong** |

- **Summary**：`n=20, x={success 10, resets 10, selection 10, steps 12, strong}, z={success 10, resets 10, selection 10, steps 10, strong}, restored_ok=true, remaining_pids=[], qgis_ok=true, verdict=strong`。
- **判定 468-ok**：两模板各 10/10 strong 且 restored_ok（resets/selection 20/20、无残留 Blender pid、QGIS canonical 恢复）；平均 1.1 步/任务、全部 0 误差。
- **结论**：**同一 127,009 参数像素策略**在 live 上同时覆盖 Blender 水平 x 与竖直 z 两个任务模板（20/20 strong）；结合 M463–M466（z 模板独立策略）与 M467（联合离线 exact/near 1.0），“任务族单一”纠偏得到实质回应：像素策略范式可扩展到第二任务模板，且单策略可多模板共享。
- 结果 JSON：`results/computer_use/m468_blender_xz_joint_live_eval.json`。

## 2. 边界

- 两模板同属 Blender（图像/控制相似：仅轴向与 ortho_scale 不同）；每模板 10 任务（seed26）；单次 live；0 训练/0 采集；不宣称跨应用多模板通用或大规模泛化。

## 3. 下一步（`M469`：多模板结果收口——报告补第二任务模板与联合单策略 live 结果 + 边界；只读文档；0 训练/0 采集）

- 预注册草案：只读更新 `M5_REAL_GUI_REPORT.md` §6.2 增加 6.2.6“第二任务模板与多模板单策略（M463–M468）”：M463 probe-ok、M464 collected-ok 30/30（31 步/31 PNG）、M465 z 策略离线 x MAE 0.0004/exact 1.0 + M466 live 10/10 strong 11 步、M467 x+z 联合单策略离线 x 0.0018/z 0.0061 exact/near/no_op 1.0、M468 联合策略 live 20/20 strong（x 12 步 + z 10 步，0 误差）；边界：同应用 Blender、同 cube 控制、两模板、每模板 10 任务、小样本、非跨应用；changelog v2.13；写 `results/computer_use/M469_RESULTS.md`；**判定 469-ok = 报告更新且 check_status_numbers 通过**；0 训练/0 采集。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-22 | v1.0 | M468：联合 x+z 策略 live 验证 **468-ok**（同一 127,009 参数策略 20/20 strong：x 10/10 12 步 + z 10/10 10 步，0 误差，restored_ok、QGIS 恢复；墙钟 653.7s；0 训练/0 采集）；下一步 M469 多模板结果收口（只读文档） |
