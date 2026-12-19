# M357 预注册（真实多 extent 广角训练数据采集；仅采集额度允许时执行）：4 extents × 5 zoom = 20 张画布 PNG

> 日期：2026-12-19 准备（原定 2026-12-19 执行，但当日采集 2/2 已满 → 严格延期至 **2026-12-20** 额度重置；0 训练）
> 背景：合成 zoom-out/平移增广路线（v2 M354 5/10、v3 M356 6/10）已停止；根因是模型对不同地理视野的尺度预测有偏差（D pred_log err −0.09），需要**真实多 extent 广角数据**训练。本步 1 次采集会话（≤20 分钟；采集计 1 次），0 训练。
> `moves:` M5-V1 主场景：采集真实多 extent 广角画布截图（4 extents×5 zooms）修复跨视野泛化数据缺口。
> `expected_delta:` 4 个不同中心/广角 base 的 extent（E1 canonical 中心 1.35×；E2 +0.8lon 1.30×；E3 −0.6lon 1.25×；E4 +0.4lon+0.3lat 1.20×）×5 zoom levels（0.75/0.82/0.88/0.94/1.00 × base factor，覆盖绝对 factor 约 0.90–1.35、log ≈ −0.105..+0.300）=**20 张**画布 PNG（1956×1241）+ manifest{extent_id,center,box,expected_scale,actual_scale,log_scale,png}；要求 ≥18/20 有效截图（非黑 std≥5）且每个 extent 目录恢复 canonical 核对 4/4；**collected-ok = ≥18/20 & 4/4 恢复；partial = 14–17；fail <14 或恢复失败**；0 训练。
> `stop_rule:` 仅当 `budget.date != today` 或 `collect_sessions_today < 2` 时执行（否则脚本不启动 QGIS 动作并退出）；一次采集 ≤20 分钟；采集 1 次；0 训练；仅 QGIS pid 7508 bridge `set_extent`/`canvas`/`close_dialogs` + 画布区域截图存 `artifacts/computer_use/m5v/sprint_multi_extent/`；不点 UI 控件/不输入/不碰用户文件；恢复 canonical（每 extent 后核对）+ 末次核对；不重训 Florence。

## 1. 采集设计（真实多视野、覆盖广角 scale range）
- canonical 基线：CE=[115.12303460969052,39.40101687960277,117.80195459767994,41.09967699481202]（scale 318,059.20；中心 116.4625,40.2503；半跨度 dx=1.33946, dy=0.84933）；
- Extents（center, base span factor）：
  - E1: center=(116.4625,40.2503), base=1.35
  - E2: center=(117.2625,40.2503), base=1.30
  - E3: center=(115.8625,40.2503), base=1.25
  - E4: center=(116.8625,40.5503), base=1.20
- 每个 extent 的 box(zoom_level z ∈ {0.75,0.82,0.88,0.94,1.00})：half_dx=1.33946*base*z, half_dy=0.84933*base*z；box=[cx-half_dx, cy-half_dy, cx+half_dx, cy+half_dy]；绝对 factor=base*z；expected_scale=318059.1985*(base*z)；
- 每 task：`set_extent(box)`→等 0.35s→读 canvas.scale（校验与 expected 相对差 <2%，记录）→截图 canvas rect→PNG；每个 extent 5 张后 `set_extent(CE)` 等 0.3s 核对恢复（scale rel≤1e-4、extent diff≤1e-4）；
- manifest + 汇总 JSON；0 训练；采集 1 次（预算状态更新另记）。

## 2. 判定（锁定）
- **collected-ok**：≥18/20 有效截图（std_gray≥5）且 4/4 extent 恢复 canonical；
- **partial**：14–17 有效且恢复 4/4；
- **fail**：<14 或恢复失败（中止）。

## 3. 边界
- 数据仅用于 M5-V1 像素策略训练（后续 M358 混合 canonical 54 + 本批 20、按 extent 留出 E4 作为 held-out 评测；是否留出另在 M358 预注册锁定）；0 训练；不宣称跨 extent 已解决。
- 若执行当日（2026-12-19）采集已满 2/2，不执行采集，仅保留脚本准备；等 2026-12-20。
