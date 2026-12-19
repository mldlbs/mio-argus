# M367 预注册（Sprint 2 像素可逆任务标定；blocking-instrument）：Inkscape 像素点击选中 rect → 方向键 nudge → Ctrl+S → SVG `rect@x` 外部校验 → 反向回基线（0 训练/0 采集）

> 日期：2026-12-20（今日训练预算 5.0/600 分钟；采集 2/2；本步 **0 训练、0 采集**）；live ≤10 分钟
> 背景：M366 证视图缩放不标脏/不落盘、plain SVG 无 namedview，外部校验失败。本步改用**文档对象编辑**：像素点击红色 rect 选中 → 方向键移动 → Ctrl+S 写回 SVG（verifier 直接读 `rect@x/y` XML 属性）→ 反向方向键回基线；更贴近 Sprint 2 像素编辑任务且终局可外部验证。
> `moves:` M5-V 主场景多样性（Sprint 2）：建立 Inkscape 非地图/非 Electron 像素动作→文档状态变化→外部 XML 校验的可逆链路。
> `expected_delta:` `artifacts/computer_use/m5v/inkscape_scratch/m367_work.svg` 为 m365_probe.svg 副本（rect id=probe_rect x=40 y=40 180×120 fill #d33a3a；circle #3366cc）；启动 Inkscape；窗口可见即可（≥800×500 不强行 MoveWindow，避免最大化/坐标错位）；截窗按颜色定位红色 rect（r>150,g<90,b<90）像素 bbox 面积≥2000；像素点击红色 bbox 中心选中；方向键 Right×10（每 0.1s）；等 0.4s；Ctrl+S；等 0.8s；解析 SVG `probe_rect@x`（记录 baseline→after_move delta、文件大小/namedview）；方向键 Left×10；Ctrl+S；解析 x 是否回基线；清理仅本次启动 pid+子进程核对无残留；**calibration-ok = 红 rect 可视定位且 rect@x 变化 |Δ|≥0.5 且反向 nudge 后回基线 ±0.01 且 SVG 可解析且无残留 pid；partial = rect@x 变化但反向未回基线；fail = 无变化/定位/保存失败**；0 训练/0 采集；保存 `M367_RESULTS.md`+JSON。
> `stop_rule:` 一次标定 ≤10 分钟；0 训练、0 采集；仅临时副本与本次启动 Inkscape 窗口；鼠标/键盘仅作用于本次窗口（点击红 rect/方向键/Ctrl+S）；不碰用户文件/个人配置/网络；仅终止本次启动 pid 及子进程；连续 2 次失败则换 Scribus/KiCad/FreeCAD 候选；不重训 Florence。

## 1. 步骤
1. 复制 `m365_probe.svg` → `m367_work.svg`（记 base 字节校验不变）；
2. `subprocess.Popen([inkscape.exe, m367_work.svg])`；找新 pid 文档窗（≥800×500 可见即可，不强行 MoveWindow）；等 1.5s；SetForegroundWindow；截窗记录 render stats；
3. 在窗口截图中定位红色像素（R>150,G<90,B<90）bbox；若未找到，尝试等待 1s 再截一次；记录 bbox/面积/截图统计；
4. 点击红色 bbox 中心；等 0.3s；按 Right 键 10 次（间隔 0.1s）；等 0.4s；Ctrl+S；等 0.8s；
5. 解析 `m367_work.svg`：`probe_rect` 的 x/y、namedview zoom（如存在）、文件大小；计算 Δx；
6. 按 Left 键 10 次；等 0.4s；Ctrl+S；等 0.8s；再解析 x/y 核对回基线；
7. 清理本次 pid+子进程，核对 remaining；
8. 判定写 JSON+MD。

## 2. 判定（锁定）
- **calibration-ok**：红 rect 定位成功 且 |Δx|≥0.5 且 反向回基线 |x_back−x0|≤0.01 且 SVG 可解析 且 无残留 pid；
- **partial**：rect@x 变化（≥0.5）但反向未回基线 ±0.01 或保存/解析不完整；
- **fail**：rect@x 无变化或红 rect 未定位或保存失败；记录实际。

## 3. 边界
- 仅标定链路；0 训练/0 采集；不宣称像素策略/任务成功；不碰用户文件/配置；不重训 Florence。
