# M253 结果：Notepad `新建标签页→关闭选项卡` 可逆动作 **0/3（fail）**——菜单项选中/点击正确，但 TabItem 未回基线且会话标签累积 4→5→6→7

> 日期：2026-12-17　预注册：`M253_PREREG.md`（3 trials；3/3 strong、2/3 partial、≤1/3 fail/blocker；清理 3/3）
> 成本：**0 采集**；确定性 M220 配方 CPU 重训 **37.5 秒**（计 0.6 训练分钟）；live 脚本 **1.27 分钟**；今日训练预算 **18.9/600 分钟**、采集 **1/2**。

---

## 1. 结果（每 trial 新 Notepad 进程；UIA-only；未输入/未保存）

| Trial | 基线 Tab | Step1 文件菜单打开 | Step2 新建标签页 | Step3 重开文件 | Step4 关闭选项卡 | Tab after close | 清理 | 成功 |
|---|---:|---|---|---|---|---:|---|---|
| 1 | 4 | top1 `文件` open pd1 .343 | top1 `新建标签页` clicked → Tab 5 | top1 `文件` open | top1 `关闭选项卡`（rect [145,544,268,29]）clicked | **5（未回 4）** | ✅ remaining=[] | **False** |
| 2 | 5 | top1 `文件` open pd1 .344 | top1 `新建标签页` clicked → Tab 6 | top1 `文件` open | top1 `关闭选项卡` clicked | **6（未回 5）** | ✅ | **False** |
| 3 | 6 | top1 `文件` open pd1 .344 | top1 `新建标签页` clicked → Tab 7 | top1 `文件` open | top1 `关闭选项卡` clicked | **7（未回 6）** | ✅ | **False** |

- **0/3 = fail**：4 步的 top1 选择/安全闸/点击均正确（Step1 `文件` 打开、Step2 `新建标签页` Tab+1、Step3 重开 `文件`、Step4 `关闭选项卡` 选中且 clicked=True、enabled=True），但点击 `关闭选项卡` 后 1.0s 的 UIA TabItem 数没有减少（仍=base+1）；下一 trial 基线也相应 4→5→6→7，说明新建标签写入现代 Notepad 的**跨进程会话并在终止进程后恢复**，而 `关闭选项卡` 选择/点击未产生 TabItem 减少（可能被确认/异步/菜单语义影响；本轮未继续调参）。
- 清理 3/3：仅终止本次新启动 pid，remaining=[]；无已有 Notepad 进程被触碰；无输入/无文件保存；0 错误点击白名单外控件。
- 预注册判定：**fail（0/3，≤1/3 blocker）**；记录 blocker（Notepad close-tab 菜单项动作无法用 UIA TabItem 计数验证恢复，且新建标签跨进程会话累积；不重复同配置）。

## 2. 判定与边界

- 跨应用新建标签状态改变可验证（M251 3/3）；但**关闭标签的 UIA 恢复在本协议下不成立**（Top1 选择/点击正确不等于 TabItem 减少）；现代 Notepad 会话跨进程恢复会保留新标签；本轮 3 次新建导致会话 TabItem 基线 4→7；未保存任何文件，仅终止新进程，不触碰用户/已有数据；
- 不再尝试 Notepad close-tab 同配置；跨应用状态可逆性以 M244–M246（QGIS checkable）为准；Notepad 结论仅保留 M248/M250 菜单打开/恢复、M251 新建标签状态增加（含会话跨进程边界）；
- 0 采集、未重训 Florence；不外推其他菜单项/软件。

## 3. 下一步（`M254`：更新 M5 报告加入 M253 边界）

- 将 M253（Notepad 新建标签后 `关闭选项卡` 0/3 fail；会话 TabItem 4→7 累积；清理 3/3；无输入/保存；不再重复 close-tab 配置）追加到 `M5_REAL_GUI_REPORT.md` 与 `READER_MAP.md` 第 8 节边界/变更记录；不夸大跨应用可逆性；0 训练/0 采集。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-17 | v1.0 | M253：Notepad 新建标签页→关闭选项卡 0/3 fail（菜单项 top1 正确/点击正确但 TabItem 不回基线；跨进程会话累积 4→5→6→7；清理 3/3，无输入/保存）；记录 blocker 并停止该配置；下一歩 M254 更新 M5 报告边界 |
