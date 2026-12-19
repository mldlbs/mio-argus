# M342 预注册（blocking-instrument 现场标定）：Tiled 画布像素点击编辑 → Ctrl+S 保存 → TMX XML 终局验证

> 日期：2026-12-19（今日训练预算 4.0/600 分钟；采集 0/2；本步 **0 训练、0 采集**）；live ≤10 分钟
> 背景：`M341` Tiled 打开最小 TMX 地图 render-ok（1200×700、std 25.41/795 色、UIA 具名 17）；本步验证自绘地图画布的像素点击能改变地图模型，并由保存的 TMX 网格（XML CSV）机械验证改变——为 M5-V 第二真实自绘任务（画指定瓦片/位置）建立动作+终局验证接口。
> `moves:` M5-V 主线（自绘/像素真实 GUI）：标定 Tiled 画布点击编辑 → 文件保存 → TMX XML 终局验证链路。
> `expected_delta:` 复制测试地图 `artifacts/computer_use/m5v/m341_probe.tmx`→`m342_probe.tmx`；启动 Tiled 打开→等 2.5s→按瓦片颜色检测地图视图 bbox→在 bbox 内选 3 个基线 gid=2 网格中心点击→Ctrl+S 等 1s→解析 TMX CSV 对比基线：记录 changed_cells / 新 gid 分布 / 地图 bbox；**calibration-ok = 地图 bbox 检出（面积≥5000 px）且 TMX 解析成功且 ≥1 格值改变；partial = bbox 检出但保存后 0 格改变；fail = 无 bbox/TMX 解析失败**；关闭仅终止本次启动 Tiled pid；0 训练/0 采集。
> `stop_rule:` 一次现场标定 ≤10 分钟；0 训练/0 采集；仅操作我们生成的 `artifacts/computer_use/m5v/` 测试文件（不碰用户数据/不联网/不登录）；仅终止本次启动 Tiled pid；失败一次记录停止不循环；QGIS pid 10408 不触碰；不重训 Florence。

## 1. 协议（Tiled 1.12.2；测试文件）
1. 复制 `m341_probe.tmx`→`m342_probe.tmx`（同目录 tileset PNG 不变）；解析基线 8×8 CSV 网格；
2. `Popen(Tiled.exe, m342_probe.tmx)`；找窗≤15s、focus、等 2.5s；截窗；
3. 颜色掩码（红 `R>150,G<110,B<110` 或绿 `G>110,R<90,B<130`，来自测试瓦片颜色）→ 4px 下采样 → 最大连通域 bbox（面积≥5000 px 为地图区域）；
4. 由 bbox 反推 8×8 网格：选 3 个基线 gid=2 的格子中心（避开前 1 个/避免边缘）点击（pyautogui.click，间隔 0.3s，默认 Stamp 工具/当前瓦片）；
5. Ctrl+S 保存，等 1.2s；解析 `m342_probe.tmx`（XML/CSV），与基线逐格比较并记录 changed cells/gid；
6. 关闭/终止仅本次启动 Tiled pid，核对无残留。

## 2. 判定（锁定）
- **calibration-ok**：地图 bbox 检出（最大连通域 ≥5000 px）且保存后 TMX XML 可解析且 **≥1 格** gid 改变；
- **partial**：bbox 检出且 TMX 可解析但 0 格改变（工具/选中瓦片未知，记录实际）；
- **fail**：无 bbox / 无窗口 / 保存后 TMX 无法解析。

## 3. 边界
- 仅测试 TMX 文件（artifacts 内）；未确定默认工具/选中瓦片，只验证“点击→保存→TMX 改变”链路；不宣称任务/策略；0 训练/0 采集。
