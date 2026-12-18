# M321 结果：Notepad `编辑→转到` 对话框 **3/3 取消按钮可恢复，但 Esc 0/3 无效** → 预注册 partial（Esc 恢复不普适；安全 `取消` 兜底 3/3）

> 日期：2026-12-19　预注册：`M321_PREREG.md`（3 fresh Notepad；strong=3/3 且全 Esc 恢复；partial=3/3 恢复但 ≥1 需取消兜底；fail=<3/3 或 cleanup<3）
> 成本：**0 采集**；确定性 M220 配方 CPU 重训 **31.4 秒**（计 0.5 训练分钟）；live 脚本 **约 1 分钟（含 3 trial 新进程）**；今日训练预算 **2.5/600 分钟**、采集 **0/2**。

---

## 1. 结果（每 trial 新 Notepad 进程；UIA-only 候选池；未输入文本/未点转到/未保存/未写文件）

| Trial | Step1 `编辑` menu / pd1 | Step2 `转到` / pd2 | 主窗 UIA 新增 | Esc ≤2 | restored_esc / UIA add/rem / pd_esc | Step3 `取消` 按钮 | restored_cancel / pd_cancel | 清理 | 成功 |
|---|---:|---|---:|---:|---|---:|---|---:|---:|
| 1 | top1 `编辑`、open / 0.2746 | top1 `转到`、clicked / 23.6493 | +12（含 `转到`/`行号`/`取消`） | 2 | **False**；12/0；23.6478 | top1 `取消`、clicked | **True**；0.0014 | remaining=[] | True |
| 2 | 同上 / 0.2744 | top1/clicked / 23.6482 | +12 | 2 | **False**；12/0；23.6491 | top1 `取消`、clicked | **True**；0.0005 | remaining=[] | True |
| 3 | 同上 / 0.2748 | top1/clicked / 23.6474 | +12 | 2 | **False**；12/0；23.6477 | top1 `取消`、clicked | **True**；0.0001 | remaining=[] | True |

- **预注册判定 partial**：3/3 对话框出现（UIA +12）且由安全 `取消` 按钮 3/3 恢复（UIA 0/0、pd_cancel 0.0001–0.0014 <0.05）、cleanup 3/3、0 错误点击；但 **Esc ≤2 次 0/3 恢复**（UIA 新增仍 12、pd 仍 ~23.65）→ `strong_esc_3_of_3=false`，`partial_cancel_3_of_3=true`。
- **边界意义**：M257/M319 `文件→页面设置` 的 Esc 1 次恢复**不普适**到 `编辑→转到` 导航对话框（后者 Esc 无效，需 `取消` 按钮）；同时策略能从候选中 top1 精确选到 `取消` 按钮并恢复（3/3）。未改变任何应用状态（不点转到/不输入行号/不保存）；`转到` 对话框导致全屏 pd≈23.65（疑窗口遮罩/暗化），取消后恢复 ≤0.0014。
- 0 采集、未重训 Florence；仅终止新 pid（cleanup 3/3）。

## 2. 边界

- Notepad 中文 UI `编辑→转到` 只读导航对话框；只打开→取消，不执行转到/不改文档；Esc 恢复不普适（0/3），安全按钮兜底可恢复（3/3）；不外推其他菜单/应用/语言；0 采集；不重训 Florence；可逆状态改变仍以 QGIS 为准。

## 3. 下一步（`M322`：更新 M5 报告 v1.34 纳入 M321 Esc 不普适/取消兜底结果）

- 将 M321（3/3 对话框+取消按钮恢复、Esc 0/3、pd_esc≈23.65、pd_cancel≤0.0014、cleanup 3/3 → partial）更新进 `M5_REAL_GUI_REPORT.md`（v1.34）与 `READER_MAP.md`；0 训练/0 采集。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-19 | v1.0 | M321：Notepad `编辑→转到` 对话框 3/3 出现（UIA +12），Esc ≤2 次 0/3（UIA 12/0、pd≈23.65），安全 `取消` 按钮 3/3 恢复（UIA 0/0、pd 0.0001–0.0014），cleanup 3/3 → partial（Esc 不普适、取消兜底可恢复）；下一步 M322 更新 M5 报告 |
