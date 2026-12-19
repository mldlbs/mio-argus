# M359 预注册（今日第 2 次采集，1/2→2/2）：8 个新中心/广角 extent ×5 zooms = 40 张真实画布 PNG（扩展地理多样性）

> 日期：2026-12-20（今日训练预算 1.0/600 分钟；采集 1/2；本步 **0 训练、1 次采集（2/2）**）；live ≤20 分钟
> 背景：`M358` v4 在留出 extent E4 上 fail_no_signal（canonical log MAE 0.0034 但 E4 log MAE 0.2748、log 头 hit±2 0.16）——训练仅 E1–E3 三个广角中心，地理多样性不足。本步第二次采集（今日额度 1/2→2/2）：采 8 个新中心/广角 extent（E5–E12）×5 zoom = **40 张**真实画布 PNG，为 v5 提供多样地理视野。
> `moves:` M5-V1 主场景：用真实多样中心/广角截图扩充训练数据（E5–E12），修复 v4 留出 extent 泛化失败。
> `expected_delta:` 8 新 extent（中心覆盖区域四周与纬度偏差，base span 1.00–1.35）×5 zoom [0.75,0.82,0.88,0.94,1.00]（绝对 factor ≈0.75–1.35）=40 张 PNG（1956×1241）+ manifest，存 `artifacts/computer_use/m5v/sprint_multi_extent2/`；**collected-ok = ≥36/40 有效（std≥5）且 8/8 extent 后 canonical 恢复精确；partial 28–35；fail <28 或恢复失败**；0 训练。
> `stop_rule:` 一次采集 ≤20 分钟；采集 1 次（今日 2/2 满）；0 训练；仅 QGIS pid 7508 bridge `set_extent`/`canvas`/`close_dialogs` + 画布截图存 `artifacts/computer_use/m5v/sprint_multi_extent2/`；不点 UI 控件/不输入/不碰用户文件；每 extent 后恢复 canonical；记录实际；不重训 Florence。

## 1. 采集设计
- 8 个新 extent（center lon/lat，base span factor）：
  - E5 (115.3, 40.8) base 1.00；E6 (116.4, 39.3) 1.10；E7 (117.4, 40.8) 1.20；E8 (118.2, 39.6) 1.30；
  - E9 (115.0, 39.6) 1.15；E10 (117.8, 40.5) 1.25；E11 (116.0, 41.2) 1.05；E12 (116.8, 39.0) 1.35；
- Zooms [0.75,0.82,0.88,0.94,1.00]；box 半宽=1.33946×base×z，半高=0.84933×base×z；expected_scale=318,059.20×base×z；
- 每 task：`set_extent(box)`→等 0.38s→读 canvas scale（记录 actual/log_scale/rel err）→截画布 PNG→std/colors 有效判定；每 extent 5 张后 `set_extent(CE)` 核对恢复；最后汇总 manifest+JSON。

## 2. 判定（锁定）
- **collected-ok**：≥36/40 有效（std_gray≥5）且 8/8 extent 恢复 canonical；
- **partial**：28–35 有效且 8/8 恢复；
- **fail**：<28 或恢复失败（中止）。

## 3. 边界
- 数据仅用于之后 v5 训练/验证（E4 与 1 个新 extent 可留出，具体 M360 锁定）；0 训练；不宣称跨 extent 已解决。
