# M236 结果：对话框窗口作用域 step3 + 本地化 `Click the '关闭' button` **4/4 = 100%（strong）**；修复 M235 Plugin 残留与重名 `关闭` 歧义

> 日期：2026-12-17　预注册：`M236_PREREG.md`（4 个无 `取消` 安全对话框；dialog-window scoped step3；strong ≥3/4、partial 2/4、fail ≤1/4；恢复 100%）
> 成本：**0 采集**；确定性 M220 配方 CPU 重训 **41.3 秒**（计 0.7 训练分钟）；live 脚本 **1.97 分钟**；今日训练预算 **7.1/600 分钟**、采集 **1/2**。

---

## 1. 结果（4 任务，3 步，step3 候选仅来自打开的对话框 hwnd，指令 `Click the '关闭' button`）

| 指标 | 结果 |
|---|---:|
| 完整 3 步闭环成功 | **4/4 = 100%（strong）** |
| Step1 菜单选择 / 打开 | 4/4 / 4/4 |
| Step2 菜单项选择 / 对话框打开 | 4/4 / 4/4 |
| Step3 `关闭` 选择 / 对话框 hwnd 关闭 | **4/4 / 4/4** |
| 恢复（bridge ping ok、无遗留） | **4/4** |

逐任务（全部成功、未用 fallback；step3 作用域窗口与候选数）：
1. Project → Snapping Options… → `Project Snapping Settings`（作用域候选 11，top1=`关闭`，点击后 hwnd 消失）
2. Settings → Keyboard Shortcuts… → `Keyboard Shortcuts`（候选 21，top1=`关闭`）
3. Plugins → Manage and Install Plugins… → `Fetching repositories`（候选 5，top1=`关闭`；**修复 M235 唯一失败**）
4. Processing → History… → `Processing History`（候选 16，top1=`关闭`）

- 每任务 `qgis_windows` 作用域只含打开的对话框（主窗被过滤掉，避免主窗与对话框同名 `关闭` 冲突）；按钮文本均有 `关闭`（enabled=True），点击后该 hwnd 不再可见；4/4 restored，无错误点击，0 fallback。

## 2. 判定与边界

- 预注册判定 **strong（4/4 = 100%）**；结合 M234（5/5）与 M235（5/6，failure 已在此修复），本地化 3 步闭环在 15 个安全对话框任务上达 **14/15 成功**（唯一失败后已用窗口作用域+`关闭`修复）；
- 方法增量：**Step3 候选按环境窗口句柄作用域化**（只读打开对话框的 UIA 控件），消除主窗同名按钮冲突，并支持无 `取消` 只有 `关闭`/`Abort Fetching` 的对话框；仍用确定性 M220 7,745 参数策略（不改模型/不接触 live 标签）；
- 边界：QGIS 单应用、安全打开/关闭对话框（未载入/保存文件、不改项目）；精确可访问名+本地化按钮模板；0 采集、未重训 Florence；hard NL 语义 blockers（M225-M228）仍记录。

## 3. 下一步（`M237`）

- 推进到 **4 步顺序闭环**：在同一安全环境中组合“打开对话框 → 点 `取消` 关闭 → 继续打开另一菜单”，检验策略在前一步状态变化/窗口关闭后继续选择（动态候选池顺序依赖）：
  - 5 个安全 task 序列（step1 菜单 A → step2 菜单项打开对话框 → step3 本地化 `取消` 关闭 → step4 打开菜单 B 并验证下拉打开 → Esc 恢复）：
    1. Project→Properties… → 取消 → Settings 菜单
    2. Project→Snapping Options… → 取消 → Layer 菜单
    3. Settings→Interface Customization… → 取消 → Raster 菜单
    4. Settings→Options… → 取消 → Project 菜单
    5. Raster→Raster Calculator… → 取消 → Settings 菜单
- 判据：5 个任务完整 4 步闭环 **≥4/5 = strong、3/5 = partial、≤2/5 = fail**；恢复必须 100%；记录每一步选择/菜单/对话框/取消关闭/step4 菜单打开的验证与窗口 hwnd；0 采集、live ≤30 分钟、确定性 M220 重训 0.7 分钟；若 ≤1/5 或恢复失败记 blocker；不重训 Florence。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-17 | v1.0 | M236：dialog-window scoped step3 + `Click the '关闭' button` 4/4=100% strong（Snapping/Keyboard Shortcuts/Plugins Fetching repositories/Processing History；候选仅对话框 hwnd，top1 全为 `关闭`，关闭+恢复 4/4，0 fallback）；下一歩 M237 4 步顺序闭环（打开对话框→取消→再开另一菜单） |
