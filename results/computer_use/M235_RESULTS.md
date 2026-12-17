# M235 结果：新 6 个安全对话框本地化 3 步闭环 **5/6 = 83.3%（strong）**；唯一失败是 Plugin Manager 进度窗只有 `关闭` 无 `取消`

> 日期：2026-12-17　预注册：`M235_PREREG.md`（6 新任务；strong ≥5/6、partial 4/6、fail ≤3/6；恢复 100%）
> 成本：**0 采集**；确定性 M220 配方 CPU 重训 **32.3 秒**（计 0.5 训练分钟）；live 脚本 **2.33 分钟**；今日训练预算 **6.4/600 分钟**、采集 **1/2**。

---

## 1. 结果（6 个新任务，3 步，本地化 `Click the '取消' button`）

| 指标 | 结果 |
|---|---:|
| 完整 3 步闭环成功 | **5/6 = 83.33%（strong）** |
| Step1 菜单选择 / 打开 | 6/6 / 6/6 |
| Step2 菜单项选择 / 对话框打开 | 6/6 / 6/6 |
| Step3 `取消` 选择 / 点击关闭窗口 | 5/6 / 5/6 |
| 恢复（bridge ping ok、无遗留） | **6/6** |

**成功 5（3 步均成功、未用 fallback）**：
1. Layer → Embed Layers and Groups… → `Select Layers and Groups to Embed` → `取消` 关闭
2. Mesh → Mesh Calculator… → `Mesh Calculator` → `取消` 关闭
3. Project → Open… → `Open Project`（文件对话框）→ `取消` 关闭（未打开文件）
4. Project → Save As… → `Save Project As`（文件对话框）→ `取消` 关闭（未保存）
5. Layer → Add from Layer Definition File… → `Add Layer Definition File`（文件对话框）→ `取消` 关闭（未载入）

**唯一失败 1（口径/按钮文本，不是误点）**：
- Plugins → Manage and Install Plugins… → 新窗口 `Fetching repositories`；按钮文本实测只有 **`关闭`（Close）与 `Abort Fetching`**，**没有 `取消`**；step3 `取消` 候选为 0 → 模型 top1=`Cartography` 被 safe_cancel 拦截（未点击）→ fallback WM_CLOSE 安全关闭并恢复；
- 其余 5 个对话框均有 `取消`（enabled=True），模型 exact/角色特征正确选中并点击关闭。

## 2. 判定与边界

- 预注册判定 **strong（5/6，≥5/6）**；新任务类型（含 3 个文件对话框、Mesh Calculator、Embed Layers）均 3 步成功，支持本地化 UIA 3 步闭环在不同菜单/对话框类型上泛化；
- 结合 M234（5/5 strong）：本地化 3 步共 **10/11 成功**；唯一失败是 Plugin Manager 进度窗没有 Cancel 按钮（只有 `关闭`/`Abort Fetching`），非策略选择错误；0 错误点击；
- 边界：仍有 QGIS 单应用/菜单英文+Qt 中文按钮本地化/精确可访问名；文件对话框未载入/未保存任何文件；0 采集、未重训 Florence；live 标签未进入训练。

## 3. 下一步（`M236`，dialog-window 作用域 + `关闭` 按钮任务）

- 解决 M235 残留并利用环境窗口作用域：step3 候选**只从 Step2 打开的那个对话框窗口 hwnd**（per-hwnd UIA）内取，避免主窗与对话框同名 `关闭` 冲突；测试无 `取消` 但实际有 `关闭` 的安全对话框（4 个）：
  - Project → Snapping Options…（`Project Snapping Settings`，按钮 `关闭`）
  - Settings → Keyboard Shortcuts…（`Keyboard Shortcuts`，按钮 `关闭`）
  - Plugins → Manage and Install Plugins…（`Fetching repositories`，按钮 `关闭`/`Abort Fetching`）
  - Processing → History…（`Processing History`，预期 `关闭`）
- Step3 指令：**`Click the '关闭' button`**（归一化后 == `关闭`）；点击后 1.0s 验证对话框 hwnd 消失；fallback 仅在失败时；步骤1/2 同 M229/M231（menubar 过滤、2.5s 等待）；确定性 M220 重训 0.5 分钟；
- 判据：4 个任务完整 3 步闭环 **≥3/4 = strong、2/4 = partial、≤1/4 = fail**；恢复必须 100%；记录各对话框按钮文本确认 `关闭`、qgis_windows、step3 选择/关闭验证；0 采集、≤30 分钟；若 ≤1/4 或恢复失败记 blocker；不重训 Florence。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-17 | v1.0 | M235：6 新任务本地化 3 步 5/6=83.3% strong（Embed/MeshCalc/Open/SaveAs/AddLayerDef 全成功；Plugins 仅因 Fetching repositories 无 `取消` 只有 `关闭` 失败，safe 未点击，restore 6/6）；下一歩 M236 dialog-window scoped step3 + `Click the '关闭' button` 4 个任务 |
