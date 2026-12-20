# M386 预注册（Sprint 3D 闭环转移数据采集：动作前后截图 `S_t→A_t→S_{t+1}` + no-op 转移 + 小偏移任务；30 tasks seed 10；0 训练）

> 日期：2026-12-20（Sprint 3B 覆盖修复→3C 单头优选→本步 3D 动作后截图；采集上限已放开，collect 6、cap null；本步 **0 训练、1 次采集会话**）
> 背景：M383 审计 P2 缺动作后截图；M384 修复 near-target 覆盖（3b-ok）；M385 单/双头消融（3c-ok，single-head 偏好，但 near_target_exact/no_op_precision 均 0.5、逐截图 5 好 5 坏双峰）。本步采集真实视觉闭环转移数据：每步保存动作前与动作后 392×248 截图 + Oracle 状态转移，并记录 dose=0 no-op 转移，任务混合小偏移（|Δunits|∈{1,2,3,4}）与大偏移。
> `moves:` M5-V 训练数据引擎 Sprint 3D：构建可验证的 `S_t→A_t→S_{t+1}` 视觉状态转移数据（pre/post 截图 + Oracle x 差值 + no-op 转移），补 P2 缺口与 near-target 独立状态覆盖。
> `expected_delta:` 30 新 tasks（seed 10；排除 M369/M371/M373/M374/M375 manifests 及 seed4242–4245 全部已有对；前 12 个任务从小偏移 k∈±{1,2,3,4} 抽，其余 k∈±{1,2,3,4,6,8,10,12,15,18,21,24,28,32,35}，target∈[6,214]）；沿用 M375 协议（最小化 QGIS、启动 Inkscape、等待屏内主窗 ≥900×600、强化前台聚焦 HWND_TOPMOST+SwitchToThisWindow+fg 校验、空白点击 + `5`、中心裁剪红域 ≥15,000 + 选中校验 Right1+CtrlS(+2)/Left1+CtrlS(回起点)）；oracle ≤8 步（dose=clamp(round(|rem|/2),1,15)、方向键、Ctrl+S、解析 `rect@x`）；**每动作步保存动作前 `pre` 与动作后 `post` 两张 392×248 RGB PNG**（`taskXX_stepYY_pre.png` / `_post.png`），记录 `pre_png/post_png/x_before/x_after/action_dir/action_d/expected_dx/dx_actual/dx_exact/is_noop=false`；**到达目标后再记录一个 dose=0 no-op 转移**（`taskXX_noop_pre.png` / `_post.png`，不发按键，x_before=x_after，`action_dir="none", action_d=0, expected_dx=0, dx_actual=0, is_noop=true`）；每 task 清理本次 pid；30/30 起点核对；结束恢复 QGIS 并 bridge 核对 canonical；输出 `artifacts/computer_use/m5v/sprint2_inkscape_closed_loop/`（PNG + `manifest.json`）与结果 JSON；**门禁**：图像完整性（存在/392×248/RGB/std>1）、pre/post 配对完整、动作 dx 精确（±2d 误差≤0.01）、标签公式一致（不匹配 0）、任务对与历史无重复、无残留 pid、QGIS canonical；**collected-ok = ≥27/30 有效轨迹（终局 |x−target|≤2.0 且动作步全精确）且所有动作步 pre/post 配对完整且每有效 task 有 no-op pre/post 对 且 resets 30/30 且无残留且 QGIS canonical；partial = 22–26 有效且门禁/清理通过；fail <22 或 reset/清理失败**；0 训练；保存 `M386_RESULTS.md`+JSON。
> `stop_rule:` 一次采集 ≤20 分钟；采集 1 次（cap null 允许）、0 训练；仅 `artifacts/computer_use/m5v/inkscape_scratch/` 临时 SVG 与 `artifacts/computer_use/m5v/sprint2_inkscape_closed_loop/` PNG/manifest；采集期间最小化 QGIS 结束恢复并 bridge 核对 canonical；只操作本次启动 Inkscape 窗口（置顶聚焦、空白点击、`5`、中心红 rect 点击、方向键、Ctrl+S）；只终止本次 pid+子进程；不碰用户文件/配置/网络；失败记录/中止；不重训 Florence。

## 1. 任务与采集协议
- 任务生成 seed 10，30 个唯一 (start_x,target_x)，排除全部历史对；前 12 个任务 k 取 ±{1,2,3,4}（小偏移 near-target），其余 k 取 ±{1,2,3,4,6,8,10,12,15,18,21,24,28,32,35}；
- 每 task 新 SVG；主窗等待/置顶/`5`/选中校验同 M375/M379；选中校验通过后开始；
- 动作步：保存 pre PNG（392×248）→ 按 dose 方向键 → 等 0.3s → Ctrl+S 0.9s → 解析 x_after → 保存 post PNG → 记录 transition；直到 |x−target|≤2.0 或 8 步；
- 每 task（无论 reached 与否，只要选中成功）追加一个 no-op 转移：保存 pre PNG → 等 0.25s → 保存 post PNG → 解析 x（应等于当前 x，dx=0，is_noop=true）；
- 结束清理/恢复/门禁统计。

## 2. 判定（锁定）
- **collected-ok**：≥27/30 有效轨迹 且全部动作步 dx_exact 且 pre/post 配对完整 且每有效 task no-op 对存在 且 resets 30/30 且无残留 pid 且 QGIS canonical；
- **partial**：22–26 有效且门禁/清理通过；
- **fail**：<22 或 reset/清理失败。

## 3. 边界
- 真实 Inkscape 截图与 Oracle 状态转移；0 训练；后续 M387 做状态转移训练/评估，M388 3E live 单独报告；不重训 Florence。
