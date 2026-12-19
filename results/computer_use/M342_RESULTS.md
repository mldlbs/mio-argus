# M342 结果：Tiled 画布编辑标定 **fail**——测试 TMX CSV 格式损坏（M341 也受此影响，render-ok 撤销）；地图未打开

> 日期：2026-12-19　预注册：`M342_PREREG.md`（calibration-ok = 地图 bbox 检出且保存后 TMX ≥1 格改变；partial/fail 其他）
> 成本：**0 训练、0 采集**（~7s）；今日训练预算 **4.0/600 分钟**、采集 **0/2**。

---

## 1. 结果

| 项 | 值 |
|---|---|
| 启动 | Tiled 1.12.2，window `Tiled` rect [680,346,1200,700]，launch 1.95s |
| 地图区域检测 | 最大彩色连通域仅 **area 2,080 px、bbox 52×52**（远 < 5000 px 门槛）——实际是瓦片缩略图，不是地图画布 |
| 点击/保存 | bbox 未达门槛，未执行点击；changed cells=0 |
| TMX 解析 | 文件 XML 可解析（parse_ok=True），但 Tiled 不认其 CSV 数据 |
| 清理 | remaining_pids=[] |
| **预注册判定** | **fail** |

- **根因定位（后续只读诊断）**：Tiled 窗口显示错误对话框文本 `打开 'D:/work/code/nanoGPT/artifacts/computer_use/m5v/m341_probe.tmx' 出错：图层 'ground' 数据已损坏 行 16, 列 1`。`m341_probe.tmx`/`m342_probe.tmx` 的 `<data encoding="csv">` 前导/尾随换行导致 Tiled CSV 解析失败，地图从未打开。
- **连带更正**：`M341` 的 render-ok 是假阳性（当时 UIA 已出现 `打开文件出错 - Tiled` 对话框，但判定只看 render std/颜色未检查错误窗）——M341 render-ok 撤销；M341 的 render stats 来自错误对话框；M341 记录保留但标注无效，需 M343 修正后重测。
- 0 训练/0 采集；未修改用户文件（仅测试 artifacts TMX）；QGIS pid 10408 未触碰；Tiled 清理无残留。

## 2. 边界

- 失败为测试资产 CSV 格式问题，不是 Tiled 画布/点击能力结论；M342 未取得任何画布编辑证据；M341/M342 的 Tiled render-ok/编辑结论均不成立。

## 3. 下一步（`M343`：修正 TMX CSV 格式（无前导/尾随换行）→ 重测 Tiled 打开/渲染 → 画布点击编辑 → 保存 → TMX 验证）

- 写 M343 预注册：
  1. 生成修正 TMX（`<data encoding="csv">` 后紧接单行 64 值逗号分隔、无换行/空格，`</data>` 紧接末尾；并检查文件行/解析），命名 `m343_probe.tmx` + 新 tileset；
  2. 启动 Tiled 打开，检查 UIA 文本不含 `出错`（显式错误窗检测），窗口 render std≥5 且彩色地图掩码最大连通域面积 ≥5000 px（真正地图区域）；
  3. 在 bbox 内按 8×8 网格选 3 个基线 gid=2 中心点击（默认 Stamp 工具/选中瓦片）→ Ctrl+S → 解析 TMX 比较 changed cells（≥1 为 calibration-ok）；若默认工具/瓦片不对导致 0 改变，记录 partial 并保留 bbox 检出/无错误窗结果；
  4. 关闭仅终止启动 pid；0 训练/0 采集。
- 判据：calibration-ok = 无错误窗 + 地图 bbox 检出（≥5000 px）+ 保存后 ≥1 格改变；partial = 无错误窗 + bbox 检出但 0 格改变；fail = 错误窗/无 bbox/解析失败。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-19 | v1.0 | M342：Tiled 编辑标定 fail；根因 TMX CSV 数据损坏（行16列1），M341 render-ok 假阳性撤销；0 训练/0 采集；下一步 M343 修正 CSV 无换行并重测打开/编辑/TMX 验证 |
