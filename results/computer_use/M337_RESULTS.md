# M337 结果：QGIS 画布滚轮剂量-响应 **usable-zoom-range**（+10 → 8.33%、+30 → 25.0%、恢复精确）

> 日期：2026-12-19　预注册：`M337_PREREG.md`（blocking-instrument；+10/+30 `scroll`；usable-zoom-range = +30 ≥10% 且恢复精确；partial = 单调但 <10%；fail 其他）
> 成本：**0 训练、0 采集**（现场标定 ~10s）；今日训练预算 **4.0/600 分钟**、采集 **0/2**。

---

## 1. 结果（fresh QGIS pid 10408；canvas rect 1956×1241 @ (300,123)；基线 scale 318,059.20、span [2.6789, 1.6987]）

| 滚轮 dose | scale | factor | zoom | 像素差 vs base | extent span | set_extent 恢复 |
|---:|---:|---:|---:|---:|---|---|
| +10 | 293,592.80 | 0.92308 | **1.0833×（+8.33%）** | 9.5841 | [2.4728, 1.5680] | 精确（rel 0.0、extent diff 0.0） |
| +30 | 254,446.66 | 0.80000 | **1.2500×（+25.0%）** | 26.1200 | [2.1431, 1.3589] | 精确（rel 0.0、extent diff 0.0） |

- **判定 usable-zoom-range**：`usable_zoom_30=true`（+30 产生 25% ≥10%）、`monotonic_dose_response=true`（+10→8.33% < +30→25.0%，约 0.833%/单位，与 M336 +2→1.67% 一致）、`restores_ok=true`（两次 scale rel 0.0、extent max diff 0.0）。
- 像素动作接口已标定：画布中心滚轮缩放可控（`scroll(+d)` → 约 `(1.00833)^d` 放大，d 为滚轮单位；反向负值可缩小待后续标定）；拖拽 +100px 平移 5.12% 跨度（M336）；终局 scale/extent/center/span 由 bridge `canvas` 机械读取；`set_extent` 恢复基线精确。
- 0 训练/0 采集；未点击 UI 控件/未输入/未写文件；QGIS 已恢复基线。

## 2. 边界

- 仅滚轮正向剂量 +10/+30（1 次 each）与 `set_extent` 恢复；负向/键盘/工具栏未测且不使用；0 训练/0 采集；不宣称策略或 M5-V 任务成功。

## 3. 下一步（`M338`：已安装开源自绘应用只读可行性探针，选 M5-V 第二目标）

- 对新装自绘应用（优先 Tiled、Inkscape、KiCad/Scribus/FreeCAD/Blender/GIMP/Pinta/Godot 按名单）做只读探针：能否启动、窗口/画布自绘、UIA 可访问名稀缺、保存终局文件（TMX/SVG/S-expr/SLA 等）是否可解析验证、无网络/账号/隐私副作用；输出比较表并选出下一候选（0 训练/0 采集）；之后 X 任务预注册。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-19 | v1.0 | M337：QGIS 画布滚轮剂量-响应 usable-zoom-range（+10→1.0833×、+30→1.25×；恢复精确两次）；0 训练/0 采集；下一步 M338 新装开源自绘应用只读可行性探针 |
