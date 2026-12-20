# M372 预注册（M5-V 多样性候选 2：Scribus 非地图/非 Electron DTP 文档窗标定；blocking-instrument；0 训练/0 采集）

> 日期：2026-12-20（今日训练预算 5.0/600 分钟；采集 2/2；本步 **0 训练、0 采集**）；live ≤10 分钟
> 背景：M369 采集因今日额度 2/2 满延期至 2026-12-21；等待期间为 M5-V 主场景多样性（≥2 非地图应用类别）标定第二候选 **Scribus 1.6.6**（DTP，非 Electron）。M343 已探针启动窗（500×401 / 17 色），未打开文档。安装自带模板 SLA 可复制到 scratch 打开，验证文档窗渲染 + SLA 解析 + 清理由本次 pid。
> `moves:` M5-V 主场景多样性：标定第二个非地图/非 Electron 应用（Scribus DTP）文档窗像素观测基线（与 Inkscape 矢量不同类别）。
> `expected_delta:` 复制 `C:\Program Files\Scribus 1.6.6\share\templates\Lulu_and_Createspace_6x9_paper_book\Lulu_and_Createspace_6x9_paper_book.sla` → `artifacts/computer_use/m5v/scribus_scratch/m372_probe.sla`（原模板字节不变）；测试期间最小化 QGIS pid 7508；启动 `Scribus.exe m372_probe.sla`；≤10s 枚举本次 pid+子进程可见窗口（记录 title/class/rect）；取最大窗口，若可见区 <800×500 或偏屏 `MoveWindow(80,80,1200,800)`+`SetForegroundWindow`；等 1.5s；截窗渲染 stats（mean/std/颜色）+ UIA 2 层具名数；XML 解析 SLA（根元素/页对象数）；关闭仅本次启动 pid+子进程核对 remaining；恢复 QGIS；核对模板字节不变；**doc-window-ok = 窗口在屏内 ≥800×500 且 std≥5 且颜色≥20 且 SLA XML 可解析（含对象/页）且无残留 pid 且模板未改且 QGIS 恢复；partial = 渲染成功但尺寸/解析/清理某缺；fail = 无窗口或渲染失败**；0 训练/0 采集；保存 `M372_RESULTS.md`+JSON。
> `stop_rule:` 一次探针 ≤10 分钟；0 训练、0 采集；仅 scratch 副本与本次启动 Scribus 进程；不点击/不输入/不保存用户文件、不碰个人配置/网络；测试期间最小化 QGIS 结束恢复并桥核对 canonical；仅终止本次 pid/子进程；失败记录并转 KiCad/FreeCAD 候选；不重训 Florence。

## 1. 步骤
1. 复制模板 SLA 到 scratch，记录模板 sha256/大小；XML 解析原件统计页/对象数（若模板带字体弹窗，记录窗口列表不强行交互）；
2. 最小化 QGIS；`subprocess.Popen([scribus.exe, scratch_sla])`；等窗口≤10s（枚举 pid+后代可见 window，记录候选列表）；
3. 选最大窗口；如可见区不足/偏屏 MoveWindow 至 (80,80,1200,800)+set foreground；等 1.5s；
4. 截窗 stats、UIA 2 层具名数、记录工作窗/对话框标题；再次解析 scratch SLA 校验（记录是否被 Scribus 改写/大小）；
5. 仅终止本次 pid+子进程；恢复 QGIS；写 JSON+MD。

## 2. 判定（锁定）
- **doc-window-ok**：最大文档窗可见区 ≥800×500 且 std_gray ≥5 且 colors ≥20 且 SLA XML 可解析且无残留 pid 且模板字节未改且 QGIS 恢复；
- **partial**：渲染成功（std≥5/colors≥20）但尺寸/解析/清理某缺；
- **fail**：无窗口或渲染失败；记录候选/模态窗。

## 3. 边界
- 仅标定窗口/渲染/解析；0 训练/0 采集；未设计任务/策略；不碰用户文件；不重训 Florence。
