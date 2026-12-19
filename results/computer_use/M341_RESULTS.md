> 2026-12-19 **更正（M342 发现）**：M341 的 render-ok 是**假阳性**——窗口实际显示"打开文件出错 - Tiled：图层 'ground' 数据已损坏（行 16 列 1）"错误窗，TMX CSV 格式无效，地图未打开；M341 的 render std 25.41/795 色来自错误对话框而非地图画布。M341 的 render-ok 判定撤销，等待 M343 修正 TMX CSV 后重测。

# M341 结果：Tiled 打开最小 TMX 地图 **render-ok**（1200×700、std 25.41 / 795 色、UIA 具名 17、无残留）

> 日期：2026-12-19　预注册：`M341_PREREG.md`（render-ok = 窗口 ≤15s、std≥5、颜色 >20、TMX 可解析；partial 窗口但弱渲染；fail 无窗口）
> 成本：**0 训练、0 采集**（~10s）；今日训练预算 **4.0/600 分钟**、采集 **0/2**。

---

## 1. 结果（fresh Tiled 1.12.2 打开 `artifacts/computer_use/m5v/m341_probe.tmx`）

| 项 | 值 |
|---|---|
| 测试资产 | `artifacts/computer_use/m5v/m341_probe_tiles.png`（64×32，两瓦片红黄/绿白）+ `m341_probe.tmx`（8×8、tile 32×32、layer `ground` CSV 交替 gid 1/2）；XML 解析通过 |
| 窗口 | `Tiled`，rect [680, 346, 1200, 700]，启动后等 2.5s |
| 渲染 | mean_gray 198.61、**std_gray 25.41**、量化颜色 **795** |
| UIA | 2 层具名 **17**（子节点总计见 JSON），画布内容非可访问名捷径候选仍待后续验证 |
| 清理 | remaining_pids=[]（仅终止本次启动 Tiled） |
| **预注册判定** | **render-ok**（窗口/stats/TMX 解析全满足） |

- 真实开源自绘地图编辑器 Tiled 可打开我们生成的 TMX 并渲染地图（std 25.41/795 色）；M338 空文档 1200×700 渲染 std 89.7，本次载入地图后窗口布局变化但渲染正常。
- 0 训练/0 采集；未编辑/未保存/未联网/未登录；QGIS pid 10408 未触碰；Tiled 已清理无残留。

## 2. 边界

- 仅打开/渲染/UIA 计数/关闭；未编辑地图内容、未验证保存后 TMX 变更；不宣称策略/任务成功。

## 3. 下一步（`M342`：Tiled 画布瓦片编辑 → 保存 TMX → XML 终局验证标定）

- 写 M342 预注册并做现场标定：复制测试 TMX 为 `m342_probe.tmx`；启动 Tiled 打开；通过截图像素检测地图视图（红/蓝瓦片区域）→ 在检测到的地图区域单击/拖拽（像素动作）→ Ctrl+S 保存 → 解析 TMX CSV 比较基线，检查是否有 ≥1 个瓦片值改变且 XML 仍合法；记录 changed cells/block；终止本次 pid；判据 calibration-ok = 地图区域检测成功 & 点击保存后 TMX ≥1 瓦片改变；partial = 可点击但 TMX 无变化/保存未生效；fail = 无地图区域/保存失败；0 训练/0 采集。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-19 | v1.0 | M341：Tiled 打开最小 TMX render-ok（rect 1200×700、std 25.41、795 色、UIA 具名 17、remaining=[]）；0 训练/0 采集；下一步 M342 Tiled 画布点击编辑→保存→TMX 验证 |
