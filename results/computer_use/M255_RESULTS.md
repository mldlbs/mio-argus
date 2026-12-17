# M255 结果：fresh-process Notepad **菜单→页面设置对话框→Esc 恢复** 0/3 fail（未检测到同 pid 新顶层窗口；点击后 2/3 出现画面变化但无顶层窗，判定仪器/检测不足）

> 日期：2026-12-17　预注册：`M255_PREREG.md`（3 trials；3/3 strong、2/3 partial、≤1/3 fail/blocker；清理 3/3）
> 成本：**0 采集**；确定性 M220 配方 CPU 重训 **79.7 秒**（计 1.3 训练分钟）；live 脚本 **2.0 分钟**；今日训练预算 **20.2/600 分钟**、采集 **1/2**。

---

## 1. 结果（每 trial 新 Notepad 进程；UIA-only；未输入/未保存/未写文件）

| Trial | Step1 打开 `文件` | Step2 点击 `页面设置` | pd1 / pd2 | 额外顶层窗（同 pid） | Esc 次数 | restored | 清理 | 成功 |
|---|---|---|---:|---:|---:|---:|---|---|
| 1 | top1 `文件`、clicked、MenuItem 打开 pd1 0.3427 | top1 `页面设置`（rect `[145,475,222,29]`）、clicked、pd2 **0.0045** | 0.3427 / 0.0045 | **0**（仅主窗） | 0 | False | ✅ remaining=[] | **False** |
| 2 | top1 `文件`、clicked、pd1 0.3420 | top1 `页面设置`、clicked、pd2 **1.6472** | 0.3420 / 1.6472 | **0**（仅主窗） | 0 | False | ✅ | **False** |
| 3 | top1 `文件`、clicked、pd1 0.3417 | top1 `页面设置`、clicked、pd2 **1.6486** | 0.3417 / 1.6486 | **0**（仅主窗） | 0 | False | ✅ | **False** |

- **0/3 = fail**：`文件` 菜单打开验证 3/3；`页面设置` 在打开菜单的 39 个候选中 top1 精确选中/安全闸/点击 3/3；但按预注册“同新 pid 额外顶层窗口”检测 3/3 为 0，故 `esc_attempts=0`（wiring 上仅当 `dialog_appeared` 才按 Esc）；随后 pd_restore≈1.648 说明画面未回到基线（2/3 的 pd2 已经 ≈1.647；trial1 pd2≈0.0045 与另两次不一致）。
- 清理 3/3：仅终止本次新启动 pid，remaining=[]；无输入/保存/写文件；无已有 Notepad 被触碰；0 错误白名单点击。
- 预注册判定 **fail（0/3，≤1/3）**；但这是**仪器/检测不足 + wiring bug**（未检测对话框就不发 Esc），不能据此断言“页面设置不打开对话框/策略失败”。可复核线索：现代 Notepad 的页面设置可能是同进程主窗内的模态/内嵌 dialog 或不同 pid/子窗，不在 Desktop 顶层窗枚举中；trial1 显示点击可能因时序未触发。

## 2. 判定与边界

- 本轮没有验证到“菜单→对话框→Esc 恢复”闭环，也没有否定该路线；**记录 blocker-instrument**：对话框检测需同时检查主窗 UIA 新增控件/模态元素（如 `确定`/`取消`/`应用`/`帮助` 等按钮文本）、同进程/所有进程顶层窗、以及像素残余；并需无条件 Esc 关闭再验证。
- 清理 3/3、无输入/无保存/无文件写；Notepad 会话标签状态未在本轮再改变（仅打开菜单与点击页面设置；页面设置未点确定）。
- 0 采集、未重训 Florence；不外推为跨应用多步成功。

## 3. 下一步（`M256`：blocking-instrument 诊断探针，1 trial）

- 同 fresh-process Notepad、UIA-only 点击 `文件`→`页面设置` 后：保存全屏截图到 `results/computer_use/`（或 artifacts；避免大文件入库则只记录路径/哈希/pd），比较点击前后主窗 UIA 后代新增/减少（候选类型全集+更广 control types：Button/Edit/ComboBox/RadioButton/CheckBox/Text/Window 等文本），枚举**所有**进程可见顶层窗（记录 pid/title/class/rect 与 newo pids 关系）；随后**无条件**按 Esc（最多 2 次），每次等待并重采集同样信息，验证是否恢复；最后仅终止新 pid 清理；
- 判据：诊断成功 = 得到足够证据判定页面设置点击后是否存在对话框/模态控件（UIA 或窗口或像素+Esc 后是否消失），且清理 1/1；0 采集；训练预算重训 ~1.3 分钟；若仍无法判定则记 blocker 并停该路线（不重复 3 次）；
- 该步骤为 blocking-instrument（为解除 M255 的检测/时序歧义），不宣称 M5 成功。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-17 | v1.0 | M255：Notepad 文件→页面设置→Esc 预注册试验 0/3 fail；点击 top1 正确 3/3 但同 pid 新顶层窗检测 0/3，Esc 未执行（检测 wiring）；pd2 0.0045/1.6472/1.6486；清理 3/3；记 blocking-instrument，下一步 M256 诊断探针 |
