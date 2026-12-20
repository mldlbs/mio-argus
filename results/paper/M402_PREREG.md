# M402 预注册（Scribus 像素任务族标定：选中校验 + 剂量-响应 d∈{1,3,6,10}；0 训练/0 采集）

> 日期：2026-12-21（今日训练 0/600 分钟；采集 0、cap null；本步 **0 训练、0 采集**）；live ≤12 分钟
> 背景：M401 已确认 Scribus 像素动作→SLA XML 外部校验链路（link-ok）：处理 `警告`→确定、`替换字体`→确认(O)、字体替换提示→确定；白页 bbox 653×981（aspect 0.666）；点击页 0 对象中心 + Right×5 + Ctrl+S → SLA `PAGEOBJECT[OwnPage=0]` XPOS +5.0 pt（1.0 pt/键）。本步为 Scribus 第二类别任务族标定：选中校验（Right1→+1.0 pt→Left1→回起点）与剂量-响应（d∈{1,3,6,10} 从全新模板副本开始，Right×d → dx 应 == d×1.0 pt）。
> `moves:` M5-V 主场景多样性：标定 Scribus DTP 任务族（选中校验 + 剂量-响应，外部 SLA XPOS 校验），为第二非地图类别任务/数据采集做准备。
> `expected_delta:` 对每个 d∈{1,3,6,10}：复制模板 SLA → `artifacts/computer_use/m5v/scribus_scratch/m402_dose{d}.sla`；最小化 QGIS（按标题）；启动 Scribus；循环处理模态（UIA 按钮偏好 `确认`/`确定` 优先于 `关闭`/`取消`：`警告`→确定、`替换字体`→确认(O) 不勾永久化、字体替换提示→确定）；等待白页连通域（area≥80,000、0.4≤aspect≤1.2）；`focus_window_no_restore` 置前主窗记录 `fg_ok`；白页 bbox 映射页 0 对象中心 (0.525,0.5) 并点击；按 Right×d（0.12s 间隔）→ Ctrl+S 等 1.0s → 解析 SLA `PAGEOBJECT[OwnPage=0]` XPOS 计算 dx；**d=1 时做选中校验**：Right1 后 dx 应为 +1.0 pt（≤0.01），随后 Left×1 → Ctrl+S → XPOS 应回到起点（dx_total=0）；每 run 清理本次 pid+子进程；结束恢复 QGIS 并 bridge 核对 canonical；记录每 run 的 dialogs/load/page_bbox/fg_ok/render/sha/dx/cleanup；**calib-ok = 模态全部处理 + 白页出现 + d=1 选中校验通过（+1.0 后回 0）+ d∈{1,3,6,10} 四个剂量 dx 全部精确等于 d×1.0 pt（误差≤0.01） + 无残留 + QGIS canonical；partial = 选中校验通过但剂量有偏差；fail = 模态/页面/清理失败**；0 训练/0 采集；保存 `M402_RESULTS.md`+JSON。
> `stop_rule:` 一次标定 ≤12 分钟；0 训练/0 采集；仅 `artifacts/computer_use/m5v/scribus_scratch/` 临时 SLA 副本与本次启动 Scribus pid；只操作本次启动窗口；不碰用户文件/个人配置/网络（不勾“使这些替换永久化”）；仅终止本次 pid+子进程；恢复 QGIS canonical；失败记录 blocker；不重训 Florence。

## 1. 判定（锁定）
- **calib-ok**：模态处理 + 白页出现 + d=1 选中校验（Right1→+1.0，Left1→回 0）+ 四剂量 dx 精确 == d×1.0 pt（≤0.01）+ 无残留 + QGIS canonical；
- **partial**：选中校验通过但剂量有偏差；
- **fail**：模态/页面/清理失败。

## 2. 边界
- 仅标定（blocking-instrument）；0 训练/0 采集；不宣称 Scribus 策略/数据；不重训 Florence。
