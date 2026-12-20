# M402 结果：Scribus 像素任务族标定 **calib-ok**——选中校验通过（Right1 +1.0 pt / Left1 回 0），剂量-响应 d∈{1,3,6,10} 全部精确 dx == d×1.0 pt（1.0 pt/键）

> 日期：2026-12-21（今日训练 0/600、采集 0）　预注册：`M402_PREREG.md`（calib-ok = 模态处理 + 白页出现 + d=1 选中校验（Right1→+1.0，Left1→回 0）+ 四剂量 dx 精确 == d×1.0 pt（≤0.01）+ 无残留 + QGIS canonical；partial = 选中校验通过但剂量有偏差；fail = 模态/页面/清理失败）
> 成本：**0 训练、0 采集**（blocking-instrument 标定）；总 **59.6s**；今日训练预算 **0/600 分钟**、采集 **0（无上限）**。

---

## 1. 结果（4 个全新模板副本各启动一次 Scribus：`m402_dose{1,3,6,10}.sla`；每次处理 3 个模态 `警告`→确定、`替换字体`→确认(O)、字体替换提示→确定；白页 bbox [833,110,653,981] aspect 0.666，加载 0.14–0.16s；`focus_window_no_restore` fg_ok=true；点击页 0 对象中心 [1424,739] → Right×d → Ctrl+S → 解析 SLA `PAGEOBJECT[OwnPage=0]` XPOS）

| d | start XPOS | end XPOS | dx（pt） | 期望 d×1.0 | 精确 | 选中校验 | dialogs | fg_ok | 清理 |
|---:|---:|---:|---:|---:|---|---|---|---|---|
| 1 | 589.6008 | 590.6008 | **+1.0** | +1.0 | ✅ | Right1 +1.0 → Left1 回 **589.6008**（dx_back 0.0） | 确定/确认(O)/确定 | true | rem=[] |
| 3 | 589.6008 | 592.6008 | **+3.0** | +3.0 | ✅ | — | 确定/确认(O)/确定 | true | rem=[] |
| 6 | 589.6008 | 595.6008 | **+6.0** | +6.0 | ✅ | — | 确定/确认(O)/确定 | true | rem=[] |
| 10 | 589.6008 | 599.6008 | **+10.0** | +10.0 | ✅ | — | 确定/确认(O)/确定 | true | rem=[] |

- **预注册判定 calib-ok**：selection_ok=true、doses_ok=true、dialogs_ok=true、pages_ok=true、cleanup_ok=true、qgis_ok=true；每 run SLA sha 变化（保存成功）；无残留 pid；QGIS 最小化/恢复 True，bridge canonical scale **318059.20** / canonical extent。
- **标定事实**：Scribus 模板页 0 对象（PTYPE=4 文本框；XPOS/YPOS 为文档绝对坐标，页面 PAGEXPOS 532.0008/PAGEYPOS 20.0016，页 432×648 pt）在 100% 缩放下白页 bbox 653×981 px（1 pt ≈ 1.512 px）；像素单击选中 + **Right/Left 键 = ±1.0 pt/键**；Ctrl+S 直接保存 SLA XML；外部校验用 `XPOS - PAGEXPOS`（页内 x）。

## 2. 边界

- 仅标定（blocking-instrument）；0 训练/0 采集；模板每次启动有 3 个模态（字体替换），尚未做 Scribus 任务数据/策略；不宣称跨应用/成本；不重训 Florence。

## 3. 下一步（`M403`：Scribus 最小单红矩形任务文档 + 端到端像素链路探针；0 训练/0 采集）

- 预注册草案：从模板 SLA 克隆最小文档（保留 1 页 page0 + 1 个 PAGEOBJECT：改为填充红色矩形（PCOLOR=自定义红、PWIDTH=2、180×120 pt、页内 x 可写），移除多余页/对象/master 对象与 StoryText；保留 COLOR/STYLE/CHARSTYLE/LAYERS 等必要节点）写入 `scribus_scratch/m403_min.sla`；启动 Scribus，循环处理模态（若仍出现）；等待白页 bbox；截图（仅 scratch 探针图）并**像素检测红色连通域**（bbox/面积/中心，红通道高、R-G/R-B 阈值）；点击红域中心 → Right×5 → Ctrl+S → 解析 SLA `PAGEOBJECT[OwnPage=0]` XPOS 增加 +5.0 pt；判据 **probe-ok = 文档可打开（模态处理）+ 白页出现 + 红域可像素检测（area≥5000）+ 点击红域后 XPOS 精确 +5.0 pt + 无残留 + QGIS canonical；partial = 文档打开/渲染但红域检测或点击移动失败；fail = 打开失败/清理失败**；0 训练/0 采集；保存 `M403_RESULTS.md`+JSON。
- 若 probe-ok → M404 Scribus 像素任务数据采集（30 tasks，392×248 观测 + 数值 target x，红矩形 x 控制，SLA 外部校验）。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-21 | v1.0 | M402：Scribus 任务族标定 **calib-ok**（4 个全新模板副本 d∈{1,3,6,10}：模态 确定/确认(O)/确定；白页 bbox 653×981 aspect 0.666 加载 0.14–0.16s；d=1 选中校验 Right1 +1.0 → Left1 回起点；剂量 dx=+1/+3/+6/+10 pt 全部精确 == d×1.0；fg_ok=true；无残留；QGIS canonical；0 训练/0 采集；59.6s）；下一步 M403 Scribus 最小单红矩形任务文档+端到端像素探针 |
