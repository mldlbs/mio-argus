# M364 结果：高分辨率像素策略 v8（392×248，v5 10 中心 292 样本，留出 E4）离线 **fail_no_signal**——E4 log MAE 0.1564、hit±2 0.36（v5 0.0614/0.76 退化），canonical 0.1380

> 日期：2026-12-20　预注册：`M364_PREREG.md`（learnable = canonical log MAE ≤0.10 且 E4 log MAE ≤0.03 且 E4 log 头 hit±2 ≥0.90；partial = E4 log MAE ≤0.0614 或 hit±2 ≥0.76；fail 其他）
> 成本：**0 采集、训练 1.0 分钟**（GPU 11.69s / 总 ~18s）；今日训练预算 **5.0/600 分钟**、采集 **2/2**。

---

## 1. 结果（训练 292 样本 = canonical 42 + E1–E3 75 + E5–E11 175；排除 E12；留出 E4；127,984 参数；输入 392×248 RGB；120 epochs；无合成增广）

| 验证集 | log-scale MAE | log 头 dose MAE / hit±2 | 分类头 dose hit±2 |
|---|---:|---|---:|
| Canonical val（12 步） | 0.13796（v5 0.11656） | 7.083 / 0.1667 | 0.75 |
| **留出 E4**（25 组合） | **0.15637**（v5 0.06136） | 6.16 / **0.36**（v5 0.76） | 0.72 |

- **预注册判定 fail_no_signal**：提高输入分辨率到 392×248 未提升留出 E4 精度，反而从 v5 的 0.0614/0.76 退化到 0.1564/0.36；canonical 也小幅退化（0.1380）。
- **连续失败记录**：跨 extent 路线自 v5 partial（0.0614/0.76，live 6/10）后，v6 扩容（fail 0.1279）、v7 加 E12（fail 0.3814）、v8 高分辨率（fail 0.1564）**连续 3 次 fail**；按章程 §5 换路/降级，**停止在 QGIS 上继续堆架构/分辨率/数据微调**。冻结状态：QGIS canvas 像素策略 canonical 10/10（M350）；v5 为跨 extent 最佳离线（0.0614/0.76）与 live partial 6/10（M361）；E12 极端中心数据有毒；跨 unseen extent 精度不足以 live 强标准（需 ≤0.02，仅靠 12 中心/292 样本未达）。
- 保存 `policy_v8.pt` + `m364_pixel_policy_v8.json`；0 采集；训练计数 today train 5.0/600、runs 5、capability runs=9。

## 2. 边界

- 离线单留出 E4；0 live；0 采集；不宣称跨 extent 成立。

## 3. 下一步（`M365`：§5 换路——Sprint 2 非地图/非 Electron 应用启动（Inkscape 临时 SVG 文档窗标定）；0 训练/0 采集）

- 背景：M5-V 主场景要求不止地图软件的多样性（用户点名 Electron 类与非地图）；VS Code 隔离标定连续 2 次 partial（M344/M345，文件未变）已挂起；M343 探针显示 Inkscape 启动窗偏屏（y>1440）但 exe 可用、SVG/`--query-all` 终局验证清晰。
- M365 预注册（blocking-instrument，0 训练/0 采集，≤10 分钟）：
  - 在 `artifacts/computer_use/m5v/inkscape_scratch/` 生成临时 SVG（400×300，含 1 个 rect + 1 个 circle，初始 fill 红/蓝，XML 可解析）；
  - 启动 `C:\Program Files\Inkscape\bin\inkscape.exe <svg>`；win32gui 找新 pid 文档窗，若 rect 偏屏（y>1440 或超出屏幕）用 `MoveWindow` 移回屏内 (80,80,1200,800)+`SetForegroundWindow`；等 2.5s；
  - 截窗渲染统计 mean/std/颜色 + UIA 2 层具名数；验证 `inkscape --query-all <svg>` CLI 可用（只读）；
  - 关闭/终止仅本次启动 pid（清理）；
  - 判据 **open-render-ok = 文档窗在屏内渲染 std≥5 且颜色≥20 且 SVG 可解析且无残留 pid**；partial/fail 记录；不点击/不输入/不保存用户文件。
- 若 open-render-ok：M366 设计像素-only 可逆任务（如画布视图缩放/对象属性通过像素操作，SVG/namedview 外部校验）→ 采数据/训练/评测；若不 ok，转 Scribus/KiCad/FreeCAD 候选（M343 已测启动窗渲染）。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-20 | v1.0 | M364：v8 高分辨率 392×248（v5 10 中心 292 样本、留出 E4）离线 fail_no_signal（canonical 0.1380；E4 0.1564/hit 0.36 vs v5 0.0614/0.76）；连续 3 次 fail 后按 §5 换路；训练 11.69s 计 1.0 分钟、0 采集；下一步 M365 Sprint 2 Inkscape 文档窗像素标定 |
