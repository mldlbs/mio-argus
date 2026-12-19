# M341 预注册（blocking-instrument 现场标定）：Tiled 打开最小 TMX 地图 → 画布渲染/UIA 检查 → 安全关闭

> 日期：2026-12-19（今日训练预算 4.0/600 分钟；采集 0/2；本步 **0 训练、0 采集**）；live ≤10 分钟
> 背景：`M338` Tiled 启动 1.85s、窗口 1200×700 渲染 std 89.7/617 色、UIA 具名 15，终局 verifier 预期 TMX XML；`M340` Pinta 重试仍 partial（拖拽疑触发布局切换/撤销不恢复）后按计划切 Tiled。本步验证 Tiled 打开真实 TMX 地图项目后的窗口渲染/画布存在与 UIA 可访问名情况，为 M5-V Tiled 任务（改瓦片→保存→解析 TMX 终局验证）打基础。
> `moves:` M5-V 主线（自绘/像素真实 GUI）：切换到第二/第三候选 Tiled，标定真实地图项目打开渲染 + TMX 终局 verifier 路径。
> `expected_delta:` 在 `artifacts/computer_use/m5v/` 生成最小合法 TMX（8×8、tile 32×32、内嵌 64×32 tileset PNG）并用 `Tiled.exe <tmx>` 打开：窗口 ≤15s、focus 后等 2.5s；记录 rect/title/render std/颜色数/UIA 具名数/无残留；**render-ok = 窗口出现且 std≥5 且颜色数>20 且 TMX 可解析；partial = 窗口但渲染弱/黑；fail = 无窗口/崩溃**；0 训练/0 采集。
> `stop_rule:` 一次现场标定 ≤10 分钟；0 训练/0 采集；仅在 `artifacts/computer_use/m5v/` 生成测试 TMX+PNG 并由 Tiled 打开（不保存、不改用户文件/不联网/不登录）；仅终止本次启动 Tiled pid；失败一次记录停止不循环；QGIS pid 10408 不触碰；不重训 Florence。

## 1. 协议
1. 生成 `artifacts/computer_use/m5v/m341_probe_tiles.png`（64×32，两瓦片不同颜色/纹理）与 `m341_probe.tmx`（8×8 网格 CSV，两种 gid），XML 解析校验；
2. `Popen([tiled.exe, tmx_path])`；新 pid 可见窗口 ≤15s；focus；等 2.5s；
3. 截窗渲染统计（mean/std/量化颜色），UIA 2 层具名计数（上限 4s）；记录 rect/title/class；
4. 关闭/终止仅本次启动 Tiled pid，核对无残留。

## 2. 判定（锁定）
- **render-ok**：窗口出现 ≤15s 且 render std≥5 且量化颜色 >20 且 TMX 解析通过；
- **partial**：窗口出现但 render 弱/黑（std<5 或颜色≤20）；
- **fail**：无窗口/崩溃/TMX 生成失败。

## 3. 边界
- 仅 Tiled 空环境测试项目打开/读屏/UIA 枚举/关闭；不编辑保存；`artifacts/computer_use/m5v/` 测试文件可保留作后续项目；0 训练/0 采集；不宣称任务/策略成立。
