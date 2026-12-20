# M410 预注册（Blender 任务族标定：选中校验 + 剂量-响应 d∈{1,3,6,10}；0 训练/0 采集）

> 日期：2026-12-21（今日训练 1.2/600 分钟；采集 2、cap null；本步 **0 训练、0 采集**；防抖动 `last_run` <20 分钟 → 本轮仅准备预注册+脚本，下一轮执行）
> 背景：M409 已确认 Blender 5.3 第三非地图类别链路（probe-ok）：headless 生成品红 ProbeCube（size 2.0）`.blend`；GUI 关闭启动页、品红检测 area 8,888、点击中心 + `G`→`X`→`5`→`Enter` + Ctrl+S → headless 外部校验 `ProbeCube.location.x` 0→5.0。本步做 Blender 任务族标定：d∈{1,3,6,10} 剂量-响应（G X d Enter → location.x 应 == d）与 d=1 选中校验（+1 后 G X −1 Enter 回 0）。
> `moves:` M5-V 主场景多样性：标定第三非地图类别 Blender 3D 任务族（选中校验 + 剂量-响应，外部 `.blend location.x` 校验），为第三类别任务/数据采集做准备。
> `expected_delta:` 对每个 d∈{1,3,6,10}：headless Blender 生成全新 `artifacts/computer_use/m5v/blender_scratch/m410_dose{d}.blend`（ProbeCube size 2.0 品红 (0.9,0.1,0.9) 位于原点；正交相机；与 M409 同场景）；校验初始 location.x=0；最小化 QGIS（按标题）；启动 Blender GUI；等待窗口并 `MoveWindow` 到 [120,80,1800,1050]；`focus_fixed` 置前；点击视口空白（rr+300,300）关闭首次启动页；等待品红检测（R≥120,B≥120,R−G≥50,B−G≥50；area≥3,000）并点击中心；按 `G`、`X`、`d`、`Enter`（0.5/0.5/0.7/0.7s 间隔，按键间截图到 scratch 稳定时序）→ Ctrl+S 等 1.5s → 清理本次 pid+子进程 → headless Blender 读取 `ProbeCube.location.x` 计算 dx（期望精确 == d，误差≤0.01）；**d=1 选中校验**：+1 后按 `G`、`X`、`-`、`1`、`Enter` → Ctrl+S → headless 读取应回到 0.0（误差≤0.01）；每 run 记录 dialogs/focus/render/magenta/click/keys/x_before/x_after/dx/sha/cleanup；结束恢复 QGIS 并 bridge 核对 canonical；**calib-ok = 品红检测 + 四剂量 dx 全部精确 == d（≤0.01）+ d=1 选中校验回到 0 + 无残留 + QGIS canonical；partial = 选中校验通过但剂量有偏差；fail = 打开/清理失败**；0 训练/0 采集；保存 `M410_RESULTS.md`+JSON。
> `stop_rule:` 本轮仅准备/编译脚本（0 训练/0 采集/不启动 GUI）；执行时一次标定 ≤12 分钟，0 训练/0 采集；仅 `artifacts/computer_use/m5v/blender_scratch/` 临时 .blend/.py/截图与本次启动 Blender pid；只操作本次启动窗口；不碰用户文件/个人配置/网络；仅终止本次 pid+子进程；恢复 QGIS canonical；失败记录 blocker；不重训 Florence。

## 1. 判定（锁定）
- **calib-ok**：品红检测 + 四剂量 dx 精确 == d + d=1 选中校验回 0 + 无残留 + QGIS canonical；
- **partial**：选中校验通过但剂量有偏差；
- **fail**：打开/清理失败。

## 2. 边界
- 仅标定（blocking-instrument）；0 训练/0 采集；不宣称 Blender 策略/数据；不重训 Florence。
