# M390 结果：Sprint 3E live 复测 **strong 9/10**——M389 single-head v6 策略有效策略 episode **9/9 全成功**、总步数 11；唯一失败 task3 reset 选中失败

> 日期：2026-12-20　预注册：`M390_PREREG.md`（strong = ≥8/10 成功且 10/10 起点/选中/清理恢复通过且无残留且 QGIS canonical；partial 6–7；fail ≤5 或恢复失败）
> 成本：**0 训练、0 采集**（不保存截图）；live **146.6s（2.4 分钟）**；今日训练预算 **14.8/600 分钟**、采集 **7（无上限）**。

---

## 1. 结果（策略 `policy_single_head_v6_m389.pt`，`PixelPolicyInkscapeXOnly` **127,009 参数**，392×248 输入，x_head×400=pred_x；10 新 tasks seed 4247，排除 200 已有对；固定 `5` 视口 + 强化前台聚焦；外部 Ctrl+S 解析 SVG `rect@x`）

| task | start_x | target_x | 步数 | final_x | final_err | 成功 | 备注 |
|---:|---:|---:|---:|---:|---:|---|---|
| 1 | 109 | 81 | 1 | 81 | 0.0 | ✅ | — |
| 2 | 88 | 64 | 1 | 66 | 2.0 | ✅ | — |
| 3 | 119 | 155 | 0 | — | — | ❌ | `selection_failed`（3 次重试未选中；fg_ok=true；reset 层，非策略） |
| 4 | 63 | 123 | 2 | 123 | 0.0 | ✅ | — |
| 5 | 34 | 18 | 1 | 20 | 2.0 | ✅ | — |
| 6 | 51 | 27 | 1 | 27 | 0.0 | ✅ | — |
| 7 | 164 | 120 | 2 | 120 | 0.0 | ✅ | — |
| 8 | 50 | 26 | 1 | 26 | 0.0 | ✅ | — |
| 9 | 95 | 123 | 1 | 123 | 0.0 | ✅ | — |
| 10 | 124 | 96 | 1 | 96 | 0.0 | ✅ | — |
| **合计** | — | — | **11** | — | 成功 0–2.0 | **9/10** | 10/10 起点 reset、fg_ok 10/10、remaining_pids=[]、QGIS 最小化/恢复 True、bridge 核验 scale **318059.20** / canonical extent 未变 |

- **预注册判定 strong 9/10**（≥8 且 10/10 reset/清理且 QGIS canonical）。**有效策略 episode 9/9 成功（100%）**：8/9 步数为 1、1 个 2 步，总步数仅 **11**；final err 0–2；无 pred_x 偏差/dose=0 死区/越界失败。
- 唯一失败 task3 为 reset 层 `selection_failed`（0 步，fg_ok=true），按协议计入失败但仍达 strong；相比 M387（8/10、13 步）v6 进一步提升到 **9/10、11 步**。
- 0 训练/0 采集；无截图保存；无 Inkscape 残留；QGIS canonical 核验；无用户文件改动。

## 2. 边界

- 单 Inkscape 对象水平位置任务；10 tasks seed4247；单次 live；reset 选中仍偶发失败（1/10）；无跨应用/成本/8B 对照；不重训 Florence。

## 3. 下一步（`M391`：reset 选中可靠性修复 + v6 live 复测（seed 4248）；0 训练/0 采集）

- 预注册草案：不改策略/控制器（`policy_single_head_v6_m389.pt`），仅强化 reset：选中校验失败时除当前 3 次重定位点击外，增加 **重新启动本次 Inkscape（新 pid）并重做 `5`/红域检测/点击** 的 fallback（最多 1 次 relaunch），记录 attempts/relaunch 次数；10 新 tasks seed 4248（排除 manifests v1–v4 + M386 + seeds4242–4247 全部已有对）；392×248 输入、固定 `5` 视口、强化前台聚焦、同 dose 公式；≤8 步、±2.0 容差；**strong ≥8/10 且 10/10 reset/清理且无残留且 QGIS canonical；partial 6–7；fail ≤5**；0 训练/0 采集。
- 若 10/10 或 ≥9/10 且 reset 失败 0：记录 Sprint 3E v6 复现；后续转第二类别（Scribus 任务化）或成本/8B 对照。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-20 | v1.0 | M390：Sprint 3E live 复测 strong 9/10（M389 single-head v6 127,009 参数；seed4247；有效策略 episode 9/9 全成功、1–2 步、11 步、err 0–2；唯一失败 task3 reset selection_failed；10/10 reset/清理、fg_ok 10/10、QGIS canonical；0 训练/0 采集；146.6s） |
