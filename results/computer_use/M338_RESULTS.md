# M338 结果：已安装开源自绘应用只读探针 **probe-ok（8/9 窗口测量）**——推荐顺序 Pinta > Tiled > （KiCad/Scribus/FreeCAD/Blender/GIMP/Inkscape 需补探）

> 日期：2026-12-19　预注册：`M338_PREREG.md`（只读探针，0 训练/0 采集；probe-ok ≥5 个应用测量并排序）
> 成本：**0 训练、0 采集**（只读启动/关闭空文档 ~2 分钟）；今日训练预算 **4.0/600 分钟**、采集 **0/2**。

---

## 1. 结果（逐应用启动空文档→读窗口/渲染/UIA→关闭；无残留进程 remaining=[]）

| App | 状态 | 启动 s | 窗口 title / class 摘要 | rect | 渲染（mean/std/颜色） | UIA 具名（2 层）/子节点 | 终局 verifier 预期 |
|---|---|---:|---|---|---|---|---|
| **Pinta 3.1** | window_found | 4.97 | 未保存的图像 1 - Pinta | 1150×800 @ (104,104) | **193.9 / 93.9 / 1620 色** | **0 / 0** | PNG/ORA 像素 |
| **Tiled 1.12** | window_found | 1.85 | Tiled | 1200×700 @ (680,346) | **73.0 / 89.7 / 617 色** | 15 / 24 | TMX XML |
| Scribus 1.6 | window_found | 2.03 | Scribus（启动窗） | 500×401 @ (1030,519) | 99.5 / 39.2 / 885 色 | 0 / 0 | SLA XML |
| KiCad 10.0 | window_found | 2.77 | KiCad 配置 | 696×462 @ (932,465) | 228.3 / 48.0 / 214 色 | 9 / 11 | kicad_sch/pcb |
| FreeCAD 26.3 | window_found | 7.43 | FreeCAD 26.3.0 | 1800×1000 @ (380,227) | 235.0 / 31.3 / 1398 色 | 80 / 103 | FCStd/API |
| Blender 5.3 | window_found | 6.34 | (Unsaved) - Blender 5.3.1 | 1936×1168（y 坐标疑 DPI 偏移）| 1.6 / 18.9 / 50 色（暗） | 4 / 5 | bpy/.blend |
| Inkscape 1.4 | window_found | 4.26 | Inkscape 1.4.4（Welcome 窗，坐标偏屏外）| 752×661 | 0 / 0 / 1 色（未截到） | 0 / 0 | SVG XML/CLI |
| GIMP 3.2 | window_found | 13.04 | GIMP 启动（splash，坐标偏屏外）| 849×580 | 0 / 0 / 1 色（未截到） | 0 / 0 | XCF/PNG |
| Godot | missing_exe | — | 未找到预期 exe 路径 | — | — | — | tscn |

- **判定 probe-ok**：9 个应用中 8 个成功启动并测量窗口，全部关闭且 `remaining_pids=[]`；Godot 缺少预期 exe 路径。
- **推荐排序与理由**：
  1. **Pinta 3.1（首选第二真实自绘应用）**：4.97s 启动、1150×800 自绘位图画布（std 93.9、1,620 色）、**UIA 具名 0/子节点 0**（无任何可访问名捷径）、空文档即就绪、PNG/ORA 终局文件可像素解析、无账号/网络/隐私；下一步标定画布拖拽/撤销/保存验证。
  2. **Tiled 1.12**：启动最快 1.85s、1200×700 地图画布渲染清晰（617 色）、UIA 具名 15 但画布内容为 QGraphicsView 自绘、TMX XML 终局 verifier 简单；需新建/打开地图与 tileset 才能有内容，稍后作为第三候选。
  3. **Scribus / KiCad / FreeCAD**：启动窗为配置/启动壳或较多 UIA 名称（FreeCAD 80 具名），需要进入文档后再测量；可作为后续备选。
  4. **Inkscape / Blender / GIMP**：本次窗口坐标为启动欢迎窗/splash 且截屏偏屏外/暗（可能 DPI 或启动时序），需二次探针才能评估；不据此排除（Inkscape SVG CLI verifier 仍强）。
- 0 训练/0 采集；未登录/未联网/未保存/未写用户文件；QGIS pid 10408 未触碰。

## 2. 边界

- 仅只读启动/窗口/渲染/UIA 计数与安全关闭；未做任何面板操作/绘图/保存；Black/off-screen 渲染的三个应用（Inkscape/Blender/GIMP）需补测；0 训练/0 采集。

## 3. 下一步（`M339`：Pinta 画布拖拽/撤销/像素验证标定）

- 写 M339 预注册并做 small live 标定：启动 Pinta 空文档 → 截画布基线 → 画布中心拖拽绘制短线（像素动作）→ 截图确认像素变化 → Ctrl+Z 撤销确认像素基本恢复（或记录）；终止本次启动 pid；判据 calibration-ok/partial/fail；0 训练/0 采集；为 M5-V Pinta 任务（画指定图形/位置）与 PNG/ORA 终局 verifier 提供依据。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-19 | v1.0 | M338：已装开源自绘应用只读探针 probe-ok（8/9 测量，Pinta/Tiled 渲染佳且 Pinta UIA 0 具名；推荐 Pinta > Tiled；Inkscape/Blender/GIMP 需补测；Godot missing）；0 训练/0 采集；下一步 M339 Pinta 画布绘制/撤销/像素验标定 |
