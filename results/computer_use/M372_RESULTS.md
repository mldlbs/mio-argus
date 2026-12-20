# M372 结果：M5-V 多样性候选 2 Scribus 文档窗标定 **doc-window-ok**——打开模板 SLA（23 页/28 对象），窗 2064×1152 渲染 std 27.79 / 1772 色，0 残留

> 日期：2026-12-20　预注册：`M372_PREREG.md`（doc-window-ok = 文档窗在屏内 ≥800×500 且 std≥5 且颜色≥20 且 SLA XML 解析且无残留 pid 且模板未改且 QGIS 恢复；partial = 渲染成功但某项缺；fail 无窗/渲染失败）
> 成本：**0 训练、0 采集**；live ~22s（第二次重试延长等待到主窗）；今日训练预算 **5.0/600 分钟**、采集 **2/2**。

---

## 1. 结果（Scribus 1.6.6 `Scribus.exe` 打开 scratch 模板副本 `artifacts/computer_use/m5v/scribus_scratch/m372_probe.sla`；测试期间最小化 QGIS pid 7508 结束恢复）

| 项 | 结果 |
|---|---|
| 模板 | `Lulu_and_Createspace_6x9_paper_book.sla`，121,861 B；XML：`SCRIBUSUTF8NEW`，**23 页 / 28 对象**（22 PAGEOBJECT + 母版/文本），sha 未变（template_unchanged=True） |
| 启动等待 | 首跑 3s 只见启动窗 `Scribus` 500×401（partial）；改为轮询 ≤20s 找到主窗 |
| 主窗口 | `Scribus 1.6.6` pid 36552，class `Qt51518QWindowIcon`，rect [249,139,2064,1152]（已在屏内，≥800×500） |
| 渲染 | mean_gray **167.4**、std_gray **27.79**、量化颜色 **1772** |
| 警告窗（边界） | 同时存在模态 `警告` 窗 [1075,649,413,131]（未交互；UIA 具名 70 含 `警告`/菜单工具栏），未阻塞渲染记录；后续任务需先处理该对话框或换无警告模板 |
| SLA 解析（after） | ✅ 仍 23 页/28 对象，大小 121,861 B（未改写） |
| 清理/恢复 | 仅终止本次 pid 36552；remaining=[]；QGIS 恢复后 bridge 核对 scale **318059.20** / canonical extent 未变；无 Scribus 残留 |

- **判定 doc-window-ok**：主文档窗在屏内渲染达标、SLA 解析成功、模板未改、清理/恢复完整；但存在模态 `警告` 窗 caveat（不宣称可交互编辑/任务已标定）。
- 0 训练/0 采集；临时副本仅在 `artifacts/computer_use/m5v/scribus_scratch/`。

## 2. 边界

- 仅窗口/渲染/解析基线；未设计像素可逆任务、未训练、未采集；警告窗原因未定位（可能字体替换/模板资源）；不宣称 Scribus 任务成立。

## 3. 下一步

- 优先级仍为 **`M369`：Inkscape 30-task 采集（今日 2026-12-20 采集 2/2 已满，严格延期到 2026-12-21 重置）→ M370 训练 → M371 live 评测**（脚本均就绪并逻辑自检）。
- Scribus 候选保留：若未来需要第二类别（DTP），先处理 `警告` 模态框（如 Esc/Enter 或换模板）再做像素点击/移动对象+SLA XML 校验标定。
- 0 训练/0 采集；不重训 Florence。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-20 | v1.0 | M372：Scribus 1.6.6 模板 SLA 文档窗标定 doc-window-ok（主窗 2064×1152、std 27.79/1772 色；`警告` 模态框为 caveat；模板未改、0 残留；QGIS canonical 核验）；0 训练/0 采集；优先级仍 M369（延期 2026-12-21） |
