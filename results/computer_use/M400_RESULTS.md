# M400 结果：Scribus DTP 像素任务链路探针 **probe-ok**——UIA 按钮点击关闭 `警告` 模态、主窗在屏内渲染（std 32.09 / 1505 色）、SLA XML 可解析（23 页/22 对象）；像素动作→SLA 未确认（需 M401 正确置前后重测）

> 日期：2026-12-21（今日训练 0/600、采集 0）　预注册：`M400_PREREG.md`（probe-ok = 警告关闭/不存在 + 主窗在屏内渲染 std≥5/colors≥20 + SLA 可解析 + 无残留 pid + QGIS canonical；partial = 主窗渲染但警告/像素→SLA 某项未完成；fail = 无主窗/渲染失败/清理失败；`pixel_action_changed` 单独记录）
> 成本：**0 训练、0 采集**（blocking-instrument 探针）；两次尝试共 ~30s；今日训练预算 **0/600 分钟**、采集 **0（无上限）**。

---

## 1. 尝试记录

| 尝试 | 时长 | 警告框 | 关闭方式 | 主窗渲染 | SLA | 像素动作→SLA | 清理/QGIS | 判定 |
|---|---:|---|---|---|---|---|---|---|
| 1（初版） | 15.3s | `警告` [1075,649,413,131]；UIA 文本“您已打开由 Scribus 1.3.4 - 1.3.9 或 1.4.x 生成的文件…”，按钮 `关闭`/`确定`；win32 children 为空（Qt 自绘） | Enter/Esc 未关闭 | **黑屏** mean 0/std 0/1 色（模态阻塞绘制） | before/after 均 23 页/22 对象、121,861 B | 未变（sha 同） | remaining=[]；QGIS 恢复 True | **fail** |
| 2（修复：UIA 节点带 bounding rect，点击按钮中心；等待主窗绘制并重取前景） | ~15s | 同左；UIA 节点含 `关闭` [1447,650,1481,680]、`确定` [1394,738,1469,761] | **`uia_click:关闭`**（pyautogui 点击 UIA 按钮中心）→ 对话框消失 | **在屏内渲染**：visible_rect [249,139,2064,1152]，mean 169.56，**std 32.09**，**1505 色** | 23 页/22 对象可解析（121,861 B，sha `22b03c3f13f4d10d` 前后相同） | 已尝试（click 窗口中心 + Right×5 + Ctrl+S 1.0s），SLA sha/size/coords **均未变**；`fg_ok=false`（窗口置前未确认，点击可能未落在 Scribus） | remaining=[]；QGIS 最小化/恢复 True；bridge canonical scale 318059.20 | **probe-ok** |

- 模板：`C:\Program Files\Scribus 1.6.6\share\templates\Lulu_and_Createspace_6x9_paper_book\Lulu_and_Createspace_6x9_paper_book.sla` 复制到 `artifacts/computer_use/m5v/scribus_scratch/m400_probe.sla`；23 页、22 个 PAGEOBJECT（PTYPE=4 文本框；页 0 对象 XPOS 589.6008 / YPOS 56.0016 / WIDTH 338.4 / HEIGHT 576，页面 432×648 pt）。
- 关键发现：Qt 对话框子控件不是 win32 子窗口（`EnumChildWindows` 为空），需用 UIA 节点的 bounding rectangle 点击；`警告` 是旧版文档格式提示（1.3.4–1.4.x 生成），可安全关闭（点击 `关闭` 后主窗正常渲染）。
- **未确认项**：像素动作→SLA 外部校验。尝试 2 中主窗 `fg_ok=false`（`GetForegroundWindow` 返回无标题 hwnd），click/Right 可能落到其他窗口；且点击窗口中心是否为页 0 文本框/是否选中未知。需 M401 用 `focus_window_no_restore`（topmost + SetForegroundWindow/SwitchToThisWindow + 标题栏点击）正确置前，再验证点击页面对象 → 方向键 nudge → Ctrl+S → SLA `XPOS` 变化。

## 2. 边界

- 仅探针（blocking-instrument）；0 训练/0 采集；未建立 Scribus 任务/策略/数据；`pixel_action_changed=false` 不代表链路不可行，只表示本次未确认。

## 3. 下一步（`M401`：Scribus 像素动作→SLA 外部校验链路确认；0 训练/0 采集）

- 预注册草案：复制模板 SLA 到 scratch；启动 Scribus；检测 `警告` 并 UIA 点击 `关闭`/`确定`；用 `focus_window_no_restore` 置前主窗（记录 fg_ok）；截图（仅 scratch 探针图，不入数据集）或像素检测定位白色页面/对象区域；点击页 0 对象中心（或像素检测到页面后按比例定位对象 XPOS/YPOS→屏幕映射），按 Right×5、Ctrl+S 等 1.0s，解析 SLA `PAGEOBJECT[OwnPage=0]` 的 XPOS 差值；判据 **link-ok = 主窗置前成功且 SLA 中该对象 XPOS 增加 ≈10 pt（5 键×2 pt）或至少 >0 且 Ctrl+S 后文件更新；partial = 主窗置前但点击未选中/无变化；fail = 无主窗/清理失败**；若 link-ok → 进入 Scribus 任务族标定（箭头步长/容差/截图窗口）；若 partial/fail → 记录 blocker，转 KiCad/FreeCAD/Electron 候选。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-21 | v1.0 | M400：Scribus DTP 链路探针 probe-ok（尝试 1 fail：Qt 对话框 Enter/Esc 无效+主窗黑屏；尝试 2 修复：UIA 按钮 rect 点击 `关闭` 成功、主窗渲染 std 32.09/1505 色、SLA 23 页/22 对象可解析、无残留、QGIS canonical；像素动作→SLA 未确认因 fg_ok=false）；0 训练/0 采集；下一步 M401 正确置前重测像素→SLA 链路 |
