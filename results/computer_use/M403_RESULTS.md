# M403 结果：Scribus 最小单红矩形任务文档 + 端到端像素链路 **probe-ok**——headless Scribus Scripter 生成 1 页 1 红矩形 SLA（无模态、加载 0.14s），红域像素检测 area 48,060，点击红域中心 + Right×5 + Ctrl+S → SLA 页内 x 60→65（+5.0 pt）

> 日期：2026-12-21（今日训练 0/600、采集 0）　预注册：`M403_PREREG.md`（probe-ok = 打开/模态处理 + 白页出现 + 红域像素检测 area≥5000 + 点击红域后 SLA XPOS 精确 +5.0 pt + 无残留 + QGIS canonical；partial = 文档打开/渲染但红域检测或点击移动失败；fail = 打开失败/清理失败）
> 成本：**0 训练、0 采集**（blocking-instrument 探针）；3 次尝试共 ~45s；今日训练预算 **0/600 分钟**、采集 **0（无上限）**。

---

## 1. 尝试记录

| 尝试 | 最小文档构造 | 渲染/红域 | 点击→SLA | 判定 |
|---|---|---|---|---|
| 1 | 克隆模板 DOCUMENT（PTYPE=4 文本框改 180×120，新增 `M403Red` 用 R/G/B 属性，path `180.0`） | 渲染成 **338×576 黑色大框**（Scribus 1.6.6 COLOR 需 `RGB="#rrggbb"` 十六进制；R/G/B 属性被解析为 0,0,0；文本框几何仍 338×576）；红检测只找到页边细红线 area 3,272 | 点击 [1408,739] 仍在黑框内 → XPOS +5.0（选中大框）；但 red area<5000 | **partial** |
| 2 | 克隆模板改 PTYPE=6 + 修改 `Red` 为 RGB hex `#d33a3a` | Scribus 重存后对象 `SHADE=0`/`PRINTABLE=0`/`path=""` → 页面纯白，对象不可见；红检测仍仅页边 3,272 | 点击空白 → dx 0.0 | **partial** |
| 3（**修复：改用 Scribus headless Scripter `-g -py` 直接生成干净 1 页 1 矩形 SLA**） | `scribus.newDocument((432,648),(0,0,0,0),0,1,0,0,0,1)` + `createRect(60,60,180,120,"probe_rect")` + `defineColorRGB("ProbeRed",211,58,58)` + fill/line 2 + `saveDocAs`；生成：1 页（PAGEXPOS 100/PAGEYPOS 20）、1 PAGEOBJECT PTYPE=6 WIDTH 180 HEIGHT 120 XPOS 160 YPOS 80 path 180×120、PCOLOR ProbeRed | **无模态**（dialogs=[]）；加载 **0.14s**；fg_ok=true；render mean 236.8/std 33.26/1315 色；白页 bbox [178,111,654,981] area 590,054 aspect 0.667；**红连通域 [270,203,270,178] area 48,060**（另有页边细红线 3,274） | 点击红域中心 [654,431]（fg_ok=true）→ Right×5 → Ctrl+S：SLA 页内 x **60.0→65.0（dx +5.0 pt）**；sha `f2edf4fc81594074`→`3628b1c957bc26a9` | **probe-ok** |

- **预注册判定 probe-ok**：dialogs 无阻断（无模态）、白页出现、红域 area 48,060≥5,000、点击红域后 XPOS 精确 +5.0 pt、无残留 pid（remaining=[]）、QGIS 最小化/恢复 True 且 bridge canonical scale **318059.20** / canonical extent；探针截图仅存 `scribus_scratch/m403_probe.png`（不入数据集）。
- **关键经验**：Scribus 1.6.6 手改 SLA XML 的几何/颜色属性易被重序列化破坏（SHADE/path/COLOR 格式）；**用 Scribus 自带 headless Scripter 生成 SLA** 干净可靠（1 页 1 红矩形，无字体模态，加载 0.14s）。页内 x = `PAGEOBJECT.XPOS - PAGE.PAGEXPOS`（生成文档 PAGEXPOS=100）。

## 2. 边界

- 仅探针（blocking-instrument）；0 训练/0 采集；尚未建立 Scribus 任务数据/策略；不宣称跨应用/成本；不重训 Florence。

## 3. 下一步（`M404`：Scribus 像素任务 v1 数据采集——30 tasks，392×248 观测 + 数值 target x，红矩形 x 控制，SLA 外部校验；1 次采集）

- 预注册草案：30 tasks seed 12；每 task 用 headless Scribus Scripter 生成全新 1 页 1 红矩形 SLA（`scribus_scratch/m404_task{NN}.sla`；矩形 180×120 pt、页内 y=60、页内 x=start_x；start_x∈[24,216]；target_x=start_x+k，k∈±{6,8,10,12,14,16,18,20,22,24,26,28,30}，target_x∈[12,236]）；启动 Scribus（QGIS 最小化）；循环处理模态（预期无）；等待白页；`focus_window_no_restore`；红域像素检测（area≥5000）→ 点击红域中心；策略=oracle dose 公式 `clamp(round(target_x - x_cur), -15, 15)`（1.0 pt/键），≤8 步；每步：**392×248 窗口截图**（visible_rect→resize）+ 记录 x_before/target_x/dose/direction → 方向键 → Ctrl+S 等 1.0s → 解析 SLA 页内 x 得 x_after；|x−target|≤1.0 成功停；每 task 清理本次 pid+子进程；记录 reset/selection/dx exact/labels/cleanup；结束恢复 QGIS canonical；**collected-ok = 30/30 tasks 有效（起点 reset、红域检测、选中、最终 |x−target|≤1.0）、所有步 dx 精确 == dose×1.0 pt、截图 392×248 唯一/非坏图、无残留、QGIS canonical；partial = 24–29 有效；fail ≤23 或清理失败**；1 次采集（计数 1，cap null）、0 训练；保存 `M404_RESULTS.md`+JSON+manifest+PNGs 到 `artifacts/computer_use/m5v/sprint3_scribus_v1/`。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-21 | v1.0 | M403：Scribus 最小单红矩形任务文档 + 端到端像素链路 **probe-ok**（3 次尝试：1 模板克隆 PTYPE=4 颜色/几何被重序列化破坏黑大框 partial；2 PTYPE=6 手改 SHADE=0/path 空不可见 partial；3 改用 headless Scribus Scripter 生成 1 页 1 红矩形 SLA，无模态加载 0.14s，红域 area 48,060，点击红域中心+Right×5+Ctrl+S → SLA 页内 x 60→65 +5.0 pt，无残留，QGIS canonical）；0 训练/0 采集；下一步 M404 Scribus v1 数据采集 30 tasks |
