# M394 结果：回退 M390 同几何协议 v6 live 复测 **strong 8/10**（有效策略 episode 8/9；task1 err18 振荡、task3 reset 选中失败）；复现 v6 在训练一致几何下的强表现

> 日期：2026-12-20　预注册：`M394_PREREG.md`（strong = ≥8/10 成功且 10/10 起点/选中/清理恢复通过且无残留且 QGIS canonical；partial 6–7；fail ≤5 或恢复失败）
> 成本：**0 训练、0 采集**（不保存截图）；live **153.7s**；今日训练预算 **14.8/600 分钟**、采集 **7（无上限）**。

---

## 1. 结果（策略 `policy_single_head_v6_m389.pt` 127,009 参数；10 新 tasks seed 4251，排除 240 已有对；回退 M390 同协议：不强制最大化、同 focus/空白点击/`5` 路径；FAILSAFE=False）

`summary {n:10, success:8, restored_ok:true, resets_ok:10, remaining_pids:[], total_steps:17, verdict:"strong"}`；QGIS 最小化/恢复 True、bridge canonical scale 318059.20 核验；无 Inkscape 残留。

| task | start | target | sel_att | steps | final | err | 成功 | 备注 |
|---:|---:|---:|---:|---:|---:|---:|---|---|
| 1 | 170 | 122 | 2 | 8 | 140 | 18 | ❌ | pred_x 141.2→−10→150→142→136→140→136→140（pred 118.7↔126.1 振荡，8 步未收敛） |
| 2 | 53 | 73 | 1 | 1 | 73 | 0 | ✅ | — |
| 3 | 134 | 86 | 3 | 0 | — | — | ❌ | `selection_failed`（3 次重试未选中；reset 层，非策略） |
| 4 | 166 | 150 | 1 | 1 | 150 | 0 | ✅ | — |
| 5 | 129 | 109 | 1 | 1 | 109 | 0 | ✅ | — |
| 6 | 135 | 115 | 1 | 1 | 115 | 0 | ✅ | — |
| 7 | 35 | 47 | 1 | 1 | 49 | 2 | ✅ | — |
| 8 | 162 | 146 | 1 | 1 | 146 | 0 | ✅ | — |
| 9 | 34 | 86 | 1 | 2 | 86 | 0 | ✅ | — |
| 10 | 162 | 142 | 1 | 1 | 142 | 0 | ✅ | — |
| **合计** | — | — | — | **17** | — | 成功 0–2 | **8/10** | — |

- **预注册判定 strong 8/10**；**有效策略 episode 8/9 成功（88.9%）**（8 个中 7 个 1 步、1 个 2 步；task1 为 pred_x 振荡 err18）。
- 与 M390（同策略/同 M390 几何、seed4247）9/10 一致：**在训练一致的 996×1250 小窗默认缩放几何下 v6 复现 strong（M390 9/10、M394 8/10；合计 17/20，有效策略 episode 17/18=94.4%）**；M391–M393 的低分由窗口几何/缩放失配导致，已定位。
- 剩余失败：1 例 reset `selection_failed`（task3）、1 例 pred_x 振荡（task1，err18）。
- 0 训练/0 采集；无截图保存；无用户文件改动；QGIS canonical 核验；无 Inkscape 残留。

## 2. 边界

- 单 Inkscape 对象水平位置任务；10 tasks seed4251；几何协议隐式依赖 996×1250 小窗默认缩放（训练数据同样来源）；reset 偶发失败；不宣称跨应用/成本/8B；不重训 Florence。

## 3. 下一步（`M395`：显式标准化视口（真正全屏 + 点击命中窗口 + `5` 生效 + 红域面积校准）重新采集 30 tasks v5 数据集；0 训练）

- 动机：当前训练/评测依赖 996×1250 小窗默认缩放（由历史代码路径隐式决定，M391–M393 已证脆弱）。建立显式、可校验的统一视口：
  - 协议：强制真正全屏（`ShowWindow(SW_MAXIMIZE)`/`MoveWindow(-8,-8,2576,1408)`，visible≥2500×1350）→ 实际窗口 rect 内空白点击（`vx+120, vy+vh//2`）→ `5` Zoom Page → **视口校准检查**：中心裁剪最大红域面积须在 `[200000, 350000]`（实测全屏+`5` red≈247k–283k）且位置一致，否则重试/记 `viewport_calibration_failed`；选中校验同前（focus_no_restore 不 SW_RESTORE）；oracle ≤8 步；每步保存 392×248 pre PNG；30 新 tasks seed11 排除历史对；输出 `artifacts/computer_use/m5v/sprint2_inkscape_fullscreen_v5/` + manifest；门禁（图像完整性、dx exact、标签一致、task 隔离、无合成、viewport_calibration 通过率）；
  - 判据 collected-ok ≥27/30 有效 & all dx exact & viewport 校准 30/30 & resets 30/30 & 无残留 & QGIS canonical；1 次采集、0 训练。
- 采集后 M396：用 fullscreen v5 数据训练 v7（同 single-head 127,009 参数）并评测；随后 live 在显式视口下验证。这样消除隐式小窗几何依赖。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-20 | v1.0 | M394：回退 M390 同几何协议 v6 live strong 8/10（seed4251；有效策略 episode 8/9，总步数17；task1 pred_x 振荡 err18、task3 reset selection_failed；10/10 reset/清理、QGIS canonical；0 训练/0 采集；153.7s）；M390+M394 同几何合计 17/20；下一步 M395 显式全屏+`5` 视口校准重采 v5 数据集 |
