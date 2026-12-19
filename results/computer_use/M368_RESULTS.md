# M368 结果：Inkscape 对象移动剂量-响应标定 **calibration-ok 4/4**（d=1/3/6/10 → Δx=2/6/12/20 精确线性 2.0 单位/键；反向回基线误差 0）

> 日期：2026-12-20　预注册：`M368_PREREG.md`（calibration-ok = 4/4 剂量 |Δx−2d|≤0.01 且 |x_back−40|≤0.01 且红连通域定位 4/4 且无残留 pid 且 QGIS canonical）
> 成本：**0 训练、0 采集**；live 54.6s；今日训练预算 **5.0/600 分钟**、采集 **2/2**。

---

## 1. 结果（每个剂量独立临时 SVG `m368_d{d}.svg`，rect id=`probe_rect` 起始 x=40；测试期间最小化 QGIS pid 7508，结束恢复）

| 剂量 d | 最大红连通域面积 / bbox | 点击质心（全局） | Right×d 后 `rect@x` | Δx（期望 2d） | err_move | Left×d 后 `rect@x` | err_back |
|---:|---:|---|---:|---:|---:|---:|---:|
| 1 | 69,724 / 289×242 | [385,671] | 42.0 | **2.0**（2） | 0.0 | 40.0 | 0.0 |
| 3 | 69,724 / 289×242 | [255,581] | 46.0 | **6.0**（6） | 0.0 | 40.0 | 0.0 |
| 6 | 69,724 / 289×242 | [307,633] | 52.0 | **12.0**（12） | 0.0 | 40.0 | 0.0 |
| 10 | 69,724 / 289×242 | [359,671] | 60.0 | **20.0**（20） | 0.0 | 40.0 | 0.0 |

- **预注册判定 calibration-ok 4/4**：最大红色连通域（mask R>150,G<90,B<90；8-连通）每剂量均定位到 69,724 px 的 rect（bbox 289×242，无 UI 红干扰）；点击质心选中 → 方向键剂量精确 **2.0 SVG 单位/键**（误差 0）；反向 Left×d + Ctrl+S 精确回 40（误差 0）；SVG 保存后 ~1302–1305 B（Inkscape 重写 attrs）；仅清理本次 Inkscape pid+子进程，remaining=[]。
- QGIS 恢复后 bridge 核验 `ping ok`、`canvas` scale **318059.20** / canonical extent 未变；无 Inkscape 残留进程；临时 SVG 仅在 `artifacts/computer_use/m5v/inkscape_scratch/`。

## 2. 锁定任务族（Sprint 2 Inkscape 像素-only 对象位置控制）
- 状态：SVG `probe_rect@x`（初始位置可变）；观测：窗口截图像素 + 数值目标 x；动作：点击选中 rect（像素定位）+ 方向键剂量 d（±2.0 单位/键）；终局校验：Ctrl+S 后读 SVG `rect@x`，容差 ±2.0（1 键）为成功。
- 本步只锁定剂量-响应与定位；**未采集训练数据、未训练、0 采集**。

## 3. 下一步（`M369`：Sprint 2 Inkscape 对象位置任务真实数据采集（30 tasks）——预算自检；今日采集 2/2 满 → 严格延期至新预算日 2026-12-21）

- 预注册草案：`M369_PREREG.md` + 自检采集脚本：30 tasks（不同起始 x ∈ [12..220] × 目标 x 差值 ±(6..80) 单位），每条轨迹用 oracle 方向键移动到目标（≤8 步，步长 clamp(|Δx|/2, 1, 15)）+ Ctrl+S 读 SVG 记录每步 action/scale 对应 rect@x；每步存前态窗口截图 PNG（缩至策略输入 196×124 或保存原图）+ manifest{task,start_x,target_x,step,x_before,x_after,action_dir,action_d,hits_ok,png}；每 task 后重置 rect 到起始 x（新 SVG 或反向 nudge+CtrS 核对）并核对；要求 ≥27/30 有效轨迹、每步 action 实测 Δx==2d、恢复 30/30；采集 1 次（若当日 collect<2，否则脚本写 deferred 不动作）；0 训练；输出 `artifacts/computer_use/m5v/sprint2_inkscape_arrow/` + JSON。
- 采集后 M370：训练 Sprint 2 像素策略（截图+target_x → pred_x / signed dose 头）并 live 评测（≤8 步、±2.0 容差、strong ≥8/10 & 10/10 恢复）。
- 当前 2026-12-20 采集 2/2 已满，本步仅准备脚本，待 2026-12-21 重置后执行。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-20 | v1.0 | M368：Inkscape 剂量-响应标定 calibration-ok 4/4（d=1/3/6/10 → Δx=2/6/12/20，2.0/键；反向误差 0；最大红连通域 69,724px 定位稳定；QGIS 恢复 canonical）；0 训练/0 采集；下一步 M369 采 30-task 数据（今日采集 2/2 满，延期至 2026-12-21） |
