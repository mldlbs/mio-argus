# M368 预注册（Sprint 2 像素可逆任务标定；blocking-instrument）：Inkscape 对象移动剂量-响应（d=1/3/6/10；最大红色连通域定位；SVG `rect@x` 校验；反向回基线）（0 训练/0 采集）

> 日期：2026-12-20（今日训练预算 5.0/600 分钟；采集 2/2；本步 **0 训练、0 采集**）；live ≤10 分钟
> 背景：M367 证实 Inkscape 像素点击 rect→方向键 nudge→Ctrl+S→SVG `rect@x` 外部校验可逆（10 键 Δ+20，2.0 单位/键，回基线误差 0），但红色 bbox 混入 UI 红色元素（316k 像素）。本步为 Sprint 2 候选任务族标定剂量-响应与稳定定位：对 d∈{1,3,6,10} 独立副本，最大红色连通域定位点击 rect，Right×d → Ctrl+S 读 `rect@x`（预期 40+2d），Left×d → Ctrl+S 读回 40；期间最小化 QGIS 保前台，结束恢复并核对 canonical。
> `moves:` M5-V 主场景多样性（Sprint 2）：在非地图/非 Electron 应用 Inkscape 锁定像素-only 对象位置控制任务（窗口截图+数值目标 x → 点击 rect+方向键剂量 → SVG 终局验证）的线性响应与参数。
> `expected_delta:` 4 剂量 d∈{1,3,6,10} 各用新副本 `m368_d{d}.svg`（rect id=probe_rect x=40 y=40 180×120 fill #d33a3a；circle）；启动 Inkscape、最小化 QGIS pid 7508、置前；截图找**最大红色连通域**（mask R>150,G<90,B<90，8-连通，面积≥5000 px）并点击其质心；Right×d（0.1s 间隔）→ Ctrl+S 等 0.9s → 解析 `rect@x` 记 Δx；Left×d → Ctrl+S → 解析 x_back；每剂量结束仅清理本次 Inkscape pid+子进程；全部结束恢复 QGIS；**calibration-ok = 4/4 剂量满足 |Δx−2d|≤0.01 且 |x_back−40|≤0.01 且红连通域定位成功 4/4 且无残留 pid 且 QGIS 恢复 canonical；partial = 3/4；fail ≤2/4 或定位/保存失败**；0 训练/0 采集；保存 `M368_RESULTS.md`+JSON。
> `stop_rule:` 一次标定 ≤10 分钟；0 训练、0 采集；仅 `artifacts/computer_use/m5v/inkscape_scratch/` 下临时副本与本次启动 Inkscape 进程；鼠标/键盘仅作用于本次 Inkscape 窗口（点击红 rect/方向键/Ctrl+S）；测试期间最小化 QGIS 并在结束恢复、用 bridge 核对 canonical；不碰用户文件/个人配置/网络；仅终止本次启动 pid 及子进程；失败记录并停止/换路；不重训 Florence。

## 1. 步骤
1. 最小化 QGIS（pid 7508 最大可见窗口）；对每个 d∈{1,3,6,10}：
   - 写新副本 `m368_d{d}.svg`（rect x=40 y=40，fill #d33a3a；circle fill #3366cc）；
   - 启动 `inkscape.exe <svg>`；1.5s 后找文档窗（pid 或后代，w≥250,h≥150）；`ShowWindow(SW_RESTORE)`+`SetWindowPos(HWND_TOP)`+`SetForegroundWindow`/标题栏点击确保前台；等 0.6s；
   - 截窗口可见区域；`scipy.ndimage.label`（8 连通；不可用则降采样 BFS fallback）取最大红色连通域；记录面积/bbox/质心；面积<5000 则重试 1s 一次；失败则该剂量 fail；
   - 点击质心选中 rect；等 0.3s；按 Right d 次（0.1s）；等 0.3s；Ctrl+S 等 0.9s；解析 `probe_rect@x`（记 x_move、Δx、期望 2d、大小）；
   - 按 Left d 次（0.1s）；等 0.3s；Ctrl+S 等 0.9s；解析 x_back；
   - 清理本次 pid+子进程；
2. 恢复 QGIS 窗口并 bridge 核对 scale 318059.20/canonical extent；记录 remaining；
3. 判定/写 JSON+MD。

## 2. 判定（锁定）
- **calibration-ok**：4/4 剂量均 |Δx−2d|≤0.01 且 |x_back−40|≤0.01 且每剂量红连通域定位成功（面积≥5000）且无残留 pid 且 QGIS canonical；
- **partial**：3/4 剂量满足；
- **fail**：≤2/4 或定位/保存/清理失败；记录每剂量实际。

## 3. 边界
- 仅标定剂量-响应；0 训练/0 采集；不宣称像素策略/任务成功；任务族定义（策略像素观测+数值目标 x；评测器 Ctrl+S 后 SVG `rect@x`；容差 ±2.0）待采集/训练；不碰用户文件；不重训 Florence。
