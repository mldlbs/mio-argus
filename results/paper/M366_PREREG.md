# M366 预注册（Sprint 2 像素可逆任务标定；blocking-instrument）：Inkscape 画布缩放动作 → Ctrl+S → SVG namedview `inkscape:zoom` 外部校验（0 训练/0 采集）

> 日期：2026-12-20（今日训练预算 5.0/600 分钟；采集 2/2；本步 **0 训练、0 采集**）；live ≤10 分钟
> 背景：M365 已证 Inkscape 临时 SVG 文档窗可移回屏内渲染（std 36.3 / 848 色）且 `--query-all` 可用。Sprint 2 需要像素-only 闭环可逆任务；本步标定 **像素动作（画布 Ctrl+滚轮/`+` 键缩放）→ Ctrl+S 保存 → SVG `sodipodi:namedview` 的 `inkscape:zoom`（以及 cx/cy）可外部读取** 的链路，作为非地图/非 Electron 应用的首个像素任务基座（类比 QGIS 画布 scale）。
> `moves:` M5-V 主场景多样性（Sprint 2）：在非地图/非 Electron 应用 Inkscape 上建立像素动作→可验证视图状态的外部校验链路。
> `expected_delta:` 在 `artifacts/computer_use/m5v/inkscape_scratch/` 用 m365_probe.svg 副本 m366_work.svg；启动 Inkscape 打开、移回屏内 (80,80,1200,800)；基线 Ctrl+S 后解析 namedview zoom/cx/cy（记录）；动作 A：Ctrl+滚轮上 3 格（若 zoom 相对变化 <1% 则回退 `+` 键 3 次）→等 0.5s→Ctrl+S→等 0.8s→解析 zoom（记录相对变化与渲染 stats）；动作 B：反向 Ctrl+滚轮下 3 格（或 `-` 键 3 次）→等 0.5s→Ctrl+S→等 0.8s→解析 zoom 与相对基线偏差；关闭/仅清理本次 pid+子进程核对无残留；**calibration-ok = SVG 可解析且正向 zoom 相对变化 ≥5% 且反向回到基线 ±2% 且无残留 pid；partial = zoom 变化可测但反向/保存不完整；fail = 无变化/窗口或保存问题**；0 训练/0 采集；保存 `M366_RESULTS.md`+JSON。
> `stop_rule:` 一次标定 ≤10 分钟；0 训练、0 采集；仅 `artifacts/computer_use/m5v/inkscape_scratch/` 下临时 SVG 副本与本次启动 Inkscape 窗口；鼠标/键盘仅作用于本次启动窗口画布（Ctrl+滚轮/按键/Ctrl+S）；不碰用户文件/个人配置/网络；仅终止本次启动 pid 及子进程；失败记录并下一步换 Scribus/KiCad/FreeCAD 候选；不重训 Florence。

## 1. 步骤
1. 复制 `m365_probe.svg` → `m366_work.svg`；生成副本前记录 m365 base 不变；
2. 启动 `inkscape.exe m366_work.svg`，win32gui 找文档窗并 MoveWindow(80,80,1200,800)+SetForegroundWindow（沿用 M365 健壮窗口枚举）；等 1.5s；
3. 焦点：在窗口画布空白区点一次（可选）或直接 SetForegroundWindow；`pyautogui.hotkey('ctrl','s')`，等 0.8s，解析 work SVG 的 namedview（localname namedview，attrs zoom/cx/cy）→基线 zoom0（若 namedview 缺失记录 None/默认 1.0）；
4. 动作 A：鼠标移动到画布中心（窗口 rect 中心偏上排除工具栏：x=680,y=450）；`keyDown('ctrl')`+`scroll(+3)`+`keyUp('ctrl')`；等 0.5s；Ctrl+S；等 0.8s；解析 zoomA（若相对变化<1%，记录并回退尝试 `press('+')`×3 后再保存解析 zoomA2）；截窗 render stats；
5. 动作 B：反向 `Ctrl+scroll(-3)`（或 `-`×3 若回退键路径），等 0.5s；Ctrl+S；等 0.8s；解析 zoomB；核对回到基线 ±2%；
6. 清理：仅终止本次 pid 及子进程，等待后检查 remaining；
7. 判定/写 JSON+MD。

## 2. 判定（锁定）
- **calibration-ok**：work SVG 可解析且 namedview zoom 正向相对变化 ≥5% 且反向动作后 |zB−z0|/z0 ≤2% 且无残留 pid；
- **partial**：zoom 正向变化可测（≥5%）但反向未回基线 ±2% 或保存/解析不完整；
- **fail**：zoom 无变化（<5% 或无 namedview）或窗口/保存失败；记录实际。

## 3. 边界
- 仅标定链路；0 训练/0 采集；不宣称像素策略/任务成功；不碰用户文件/配置；不重训 Florence。
