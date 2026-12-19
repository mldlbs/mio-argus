# M369 预注册（Sprint 2 Inkscape 对象位置任务真实数据采集；自检采集额度；今日 2/2 满 → 延期至 2026-12-21）：30 tasks 真实像素轨迹 + 196×124 截图 + SVG rect@x 标签

> 日期：2026-12-20 准备（原定执行：预算自检，若当日采集 2/2 满则脚本写 deferred_budget_cap、0 GUI 动作；**严格延期至 2026-12-21 额度重置后执行**；0 训练）
> 背景：`M368` 锁定 Inkscape 对象移动剂量-响应（2.0 SVG 单位/键，最大红连通域定位稳定，SVG `rect@x` 外部验证）。Sprint 2 需要真实像素轨迹数据集训练非地图/非 Electron 像素策略；今日采集额度 2/2 已满，本步准备自检采集脚本与预注册。
> `moves:` M5-V 主场景多样性（Sprint 2）：采集 Inkscape 像素-only 对象位置控制任务真实 GUI 轨迹数据（截图+动作+SVG 状态标签）。
> `expected_delta:` 30 tasks（seed 0；start_x ∈ [12,198]，target_x=start_x+2k，k∈±{3,4,5,6,8,10,12,15,18,21,24,25,28,30,32} 适配 [6,214]；确保 |Δunits|≥6 且 ≤8 步可达）；每 task 新临时 SVG `m369_task{tid:02d}.svg`（rect id=`probe_rect` x=start_x；circle）；启动 Inkscape（采集期间最小化 QGIS pid 7508，结束恢复并 bridge 核对 canonical）；最大红连通域（面积≥5000）点击选中 rect → 移动鼠标离开 → 每步：保存窗口截图缩至 **196×124 RGB** PNG 到 `artifacts/computer_use/m5v/sprint2_inkscape_arrow/` → oracle 计算余量 rem=target_x−x、dose=clamp(round(|rem|/2),1,15)、方向 Right/Left → 按方向键 dose 次 → Ctrl+S 等 0.9s → 解析 SVG `rect@x` 得 x_after、实测 dx；≤8 步或 |x−target|≤2.0 停止；每步记录 manifest{task,step,start_x,target_x,x_before,x_after,action_dir,action_d,expected_dx,dx_actual,png}；每 task 清理本次 pid；30/30 起始状态核对（新 SVG rect@x=start_x）；**collected-ok = ≥27/30 轨迹终局 |x−target|≤2.0 且全部步 |dx_actual−sign·2·d|≤0.01 且重置核对 30/30 且无残留 pid 且 QGIS canonical；partial = 22–26 有效；fail <22 或重置/清理失败**；采集 1 次（若预算允许）、0 训练；输出 JSON+manifest。
> `stop_rule:` 一次采集 ≤20 分钟；采集 1 次（脚本自检：若 `budget.date == today` 且 `collect_sessions_today >= collect_cap`，只写 deferred JSON、不启动 Inkscape/不动作）；0 训练；仅 `artifacts/computer_use/m5v/inkscape_scratch/` 临时 SVG 与 `artifacts/computer_use/m5v/sprint2_inkscape_arrow/` 截图/manifest；采集期间最小化 QGIS 并于结束恢复、用 bridge 核对 canonical；仅操作本次启动 Inkscape 窗口（红 rect 点击/方向键/Ctrl+S）并只终止本次 pid+子进程；不碰用户文件/个人配置/网络；不重训 Florence。

## 1. 任务设计（30 tasks，seed 0）
- 页面 400×300，rect 180×120；x 合法范围 [4,216]；start_x 随机整数 ∈ [12,198]（保证 rect 完全在页面内且离左右边界≥12）；
- 目标偏移 units k ∈ ±{3,4,5,6,8,10,12,15,18,21,24,25,28,30,32,35}（Δx=2k ∈ ±[6,70]）；target_x=start_x+2k 若越界 [6,214] 或 |k|<3 则重抽；每 task 记录 start_x/target_x/expected_steps（ceil(|k|/15)≤3，因 |k|≤35，最多 3 步；保证 ≤8 步上限内）；
- 轨迹 oracle：每步 dose=clamp(round(|target_x−x|/2),1,15)，方向随差值符号；发送方向键 dose 次（间隔 0.08s）→ Ctrl+S 等 0.9s → 解析 rect@x 校验实测 Δx = ±2d；循环至 |x−target|≤2.0 或 8 步。

## 2. 数据产物
- `artifacts/computer_use/m5v/sprint2_inkscape_arrow/manifest.json`：tasks[]（task,start_x,target_x,steps[{step,x_before,x_after,action_dir,action_d,expected_dx,dx_actual,png,valid}]、final_err、reached、n_steps、valid）；summary{n,valid_trajs,total_steps,all_dx_exact,resets_ok,verdict}；
- PNG：每步前态窗口截图 resize 196×124 RGB（训练策略输入）；临时 SVG 在 inkscape_scratch/；
- `results/computer_use/m369_inkscape_object_position_collection.json`：完整 JSON（meta/criteria/tasks/summary/verdict）。

## 3. 判定（锁定）
- **collected-ok**：≥27/30 轨迹有效（终局 |x−target|≤2.0 且 ≤8 步）且所有步 |dx_actual−dir·2d|≤0.01 且 30/30 起始核对通过 且无残留 pid 且 QGIS canonical；
- **partial**：22–26 有效且清理/恢复通过；
- **fail**：<22 有效或起始核对/清理/QGIS 恢复失败（中止记录）。

## 4. 边界
- 数据仅用于 M370 Sprint 2 像素策略训练（Inkscape rect 位置控制；留出任务划分在 M370 锁定）；0 训练；不宣称策略/任务成功；今日采集 2/2 满则不执行采集、仅保留脚本准备；不重训 Florence。
