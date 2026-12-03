# M2 基础设施核验（2026-12-03）

> 目的：在花训练预算之前，确认 W31 闭环（验证器在环）真的能跑。
> 结论：**bridge 可用；阻塞在"QGIS 项目里没有图层"，不是代码问题。**

---

## 1. 已通过

| 检查 | 结果 |
|---|---|
| QGIS 可启动（D:\QGIS\bin\qgis-ltr-bin.exe） | ✅ |
| bridge socket 可用（`{"op":"win"}` 返回 `ok:True`，rect 0,23,2560,1369） | ✅ 需先 `ensure_qgis()` |
| `w31_loop.py` 之前直接调 bridge → `ConnectionRefusedError` | 已修：改成"探活失败就 `ensure_qgis()` 再重试" |

## 2. 阻塞

```
RuntimeError: 找不到 provinces/roads 图层 extent
```

`calibrate()` 要求 QGIS 会话里有名为 `provinces` / `roads` 的图层；
但仓库里**没有任何 `.qgz/.qgs` 工程文件**，现有 shp 是另外三份：

| 文件 | 大小 |
|---|---|
| `artifacts/bench_dl/hai_aoi/hai_aoi.shp` | 28.7 KB |
| `artifacts/bench_dl/hai_box/hai_box.shp` | 0.2 KB |
| `artifacts/qgis_real/bigemap/vector/sjs_admin_20261105.shp` | 248.5 KB |

且 bridge **没有 `add_layer` 操作**（可用 op：ping/truth/structure/act/shot/reset/
layer_tree_click/activate_layer/find_actions/shortcuts/close_dialogs/menu_items/
select_expr/zoom_to_selection/export/set_extent/canvas/layouts/windows/win）。

## 3. 修复方案（下一步，零训练）

1. 启动 QGIS 时用 `--code` 加载 `sjs_admin_20261105.shp`（或 hai_aoi），把它命名为 `provinces`；
2. 放宽 `calibrate()`：**任意一个有 extent 的矢量图层**都可用，不再硬编码两个名字；
3. 重跑 `w31_loop.py --dry --trials 1`，确认 oracle 基线能出数。

预计 30–40 分钟，不占训练预算。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-03 | v1.0 | bridge 可用（需 ensure_qgis）；阻塞于缺图层与无 add_layer；给出 --code 加载 + 放宽 calibrate 的方案 |
