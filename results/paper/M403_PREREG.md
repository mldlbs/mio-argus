# M403 预注册（Scribus 最小单红矩形任务文档 + 端到端像素链路探针；blocking-instrument；0 训练/0 采集）

> 日期：2026-12-21（今日训练 0/600 分钟；采集 0、cap null；本步 **0 训练、0 采集**）；live ≤10 分钟
> 背景：M401/M402 已在 23 页模板上确认 Scribus 像素动作→SLA 外部校验链路与标定（1.0 pt/键、d∈{1,3,6,10} 精确）。模板每次启动有 3 个模态（旧格式警告+字体替换）且页 0 对象是 338×576 文本框；为建立干净、快速、可像素检测红域的水平 x 位置任务族（类似 Inkscape `probe_rect`），本步构造**最小单页单红矩形 SLA 文档**并端到端验证打开→渲染→红域像素检测→点击红域→Right×5→Ctrl+S→SLA XPOS +5.0 pt。
> `moves:` M5-V 主场景多样性：为第二非地图类别 Scribus DTP 建立干净单红矩形任务文档并端到端验证像素观测/点击→SLA 外部校验链路。
> `expected_delta:` 从模板 SLA 克隆最小文档：保留 DOCUMENT 属性（ANZPAGES=1）、1 个 PAGE（page0：PAGEXPOS 532.0008/PAGEYPOS 20.0016/432×648）、1 个 PAGEOBJECT（改为填充红色矩形：PCOLOR=`M403Red` R=211 G=58 B=58、PCOLOR2=Black、PWIDTH=2、WIDTH=180、HEIGHT=120、页内 x=60→XPOS 592.0008、页内 y=60→YPOS 80.0016、path/copath 180×120、移除 StoryText 内容；移除多余 22 页/21 对象/MASTEROBJECT）；保留 COLOR/STYLE/CHARSTYLE/LAYERS/MASTERPAGE/PDF/CheckProfile 等必要节点；写 `artifacts/computer_use/m5v/scribus_scratch/m403_min.sla`；最小化 QGIS（按标题）；启动 Scribus；循环处理模态（UIA 按钮偏好 确认/确定 优先于 关闭/取消，记录 dialogs）；等待白页连通域（area≥80,000、0.4≤aspect≤1.2）；`focus_window_no_restore` 置前并记录 fg_ok；探针截图仅存 `scribus_scratch/m403_probe.png`（不入数据集）；**像素检测红色连通域**（R≥150、R−G≥60、R−B≥60；最大连通域 bbox/area/center，期望 area≥5000）；点击红域中心 → Right×5（0.12s 间隔）→ Ctrl+S 等 1.1s → 解析 SLA `PAGEOBJECT[OwnPage=0]` XPOS 差值（期望 **+5.0 pt**）；清理本次 pid+子进程；恢复 QGIS 并 bridge 核对 canonical；**probe-ok = 文档可打开（模态处理/无阻断）+ 白页出现 + 红域可像素检测（area≥5000）+ 点击红域后 XPOS 精确 +5.0 pt（≤0.01）+ 无残留 + QGIS canonical；partial = 文档打开/渲染但红域检测或点击移动失败；fail = 打开失败/清理失败**；0 训练/0 采集；保存 `M403_RESULTS.md`+JSON。
> `stop_rule:` 一次探针 ≤10 分钟；0 训练/0 采集；仅 `artifacts/computer_use/m5v/scribus_scratch/` 临时 SLA 与探针截图及本次启动 Scribus pid；只操作本次启动窗口；不碰用户文件/个人配置/网络；仅终止本次 pid+子进程；恢复 QGIS canonical；失败记录 blocker；不重训 Florence。

## 1. 判定（锁定）
- **probe-ok**：打开/模态处理 + 白页出现 + 红域像素检测 area≥5000 + 点击红域后 SLA XPOS 精确 +5.0 pt + 无残留 + QGIS canonical；
- **partial**：文档打开/渲染但红域检测或点击移动失败；
- **fail**：打开失败/清理失败。

## 2. 边界
- 仅探针（blocking-instrument）；0 训练/0 采集；不宣称 Scribus 任务/数据成立；不重训 Florence。
