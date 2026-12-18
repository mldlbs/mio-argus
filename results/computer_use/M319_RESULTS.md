# M319 结果：复跑 M257 fresh-process Notepad 菜单→页面设置对话框→Esc 恢复 **3/3 strong**（UIA +36、Esc 1 次、UIA 0/0、pd_restore 0.0011–0.0029、清理 3/3）

> 日期：2026-12-19　预注册：`M319_PREREG.md`（3 trials fresh Notepad；strong=3/3 且 cleanup 3/3；partial=2/3；fail ≤1/3 或 cleanup<3）
> 成本：**0 采集**；确定性 M220 配方 CPU 重训 **27.4 秒**（计 0.5 训练分钟）；live 脚本 **1.04 分钟（62.1s）**；今日训练预算 **2.0/600 分钟**、采集 **0/2**。

---

## 1. 结果（每 trial 新 Notepad 进程；UIA-only 候选池；未输入/未保存/未写文件）

| Trial | 新 pid | Step1 `文件` / pd1 | Step2 `页面设置` / pd2 | 主窗 UIA 新增 | Esc | restored add/rem、pd_restore | 清理 | 成功 | 秒 |
|---|---:|---|---|---:|---:|---|---:|---:|---:|
| 1 | 30312 | top1 `文件`、菜单开 / 0.3438 | top1/clicked / 1.7416 | **+36**（含 页面设置/确定/取消） | 1 | 0/0、**0.0029** | remaining=[] | True | 14.64 |
| 2 | 28516 | 同上 / 0.3432 | top1/clicked / 1.7416 | +36 | 1 | 0/0、**0.0016** | remaining=[] | True | 8.04 |
| 3 | 15508 | 同上 / 0.3427 | top1/clicked / 1.7420 | +36 | 1 | 0/0、**0.0011** | remaining=[] | True | 7.99 |

- **预注册判定 strong**：3/3 完整成功、cleanup 3/3、0 错误点击；`文件` 菜单打开（pd1≈0.343）、`页面设置` 唯一找到并 top1 点击、主窗内嵌对话框（UIA +36）出现、无条件 Esc 1 次恢复（UIA 0 增 0 删、pd_restore 0.0011–0.0029 <0.05）、仅终止新 pid（remaining=[]）。
- `trial_seconds` 中位 **8.04s**（14.64 / 8.04 / 7.99；trial1 含窗口启动较慢）；0 输入/不点确定/不保存/不写文件；未触碰已有 Notepad/QGIS。
- **复现性**：与 M257（3/3 strong；UIA +36；Esc 1 次；pd_restore 0.0010–0.0019）一致，跨进程重新启动后复现成功；0 采集、未重训 Florence。

## 2. 边界

- 现代 Notepad 中文 UI 的打开安全对话框→Esc 取消；不改变任何应用状态（不点确定/不写文件）；不是可逆状态改变证据（可逆状态仍以 QGIS M244–M246/M287–M315 为准）；单应用/中文菜单项 `文件`→`页面设置`；0 采集；不重训 Florence；close-tab/中断路线仍停止。

## 3. 下一步（`M320`：更新 M5 报告 v1.33 纳入 M319 跨应用复现）

- 将 M319（3/3 strong、UIA +36、Esc 1、UIA 0/0、pd_restore 0.0011–0.0029、清理 3/3、trial_seconds 中位 8.04s；复现 M257）更新进 `M5_REAL_GUI_REPORT.md`（v1.33）与 `READER_MAP.md`；0 训练/0 采集。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-19 | v1.0 | M319：fresh-process Notepad 菜单→页面设置对话框→Esc 恢复复跑 3/3 strong（UIA +36、Esc 1 次、UIA 0/0、pd_restore 0.0011–0.0029、清理 3/3、trial_seconds 中位 8.04s；复现 M257）；下一步 M320 更新 M5 报告 |
