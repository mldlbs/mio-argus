# M233 结果（任务/本地化口径失败，仪器已修好）：3 步闭环 0/6——窗口枚举已包含 QDialog，但对话框标准按钮实际是**中文**（`取消`/`确定`/`关闭`），预注册英文 `Cancel` 无候选

> 日期：2026-12-17　预注册：`M233_PREREG.md`（6 任务；strong ≥5/6、partial 4/6、fail ≤3/6；≤1/6 blocker）
> 成本：**0 采集**；确定性 M220 配方 CPU 重训 **38.5 秒**（计 0.6 训练分钟）；live 脚本 **2.38 分钟**；今日训练预算 **5.3/600 分钟**、采集 **1/2**。

---

## 1. 仪器修复成功（窗口枚举现在包含对话框）

- `M233` 用 `win32gui.EnumWindows + GetWindowThreadProcessId == QGIS pid` + per-hwnd `Desktop(backend='uia').window(handle)`（失败回退 `Application.connect`），step3 `qgis_windows` 现在同时包含主窗+打开的 QDialog；例如：
  - `Project Properties — CRS` `[240,255,873,880]` + `Untitled Project — QGIS`；候选 232
  - `Project Snapping Settings` `[825,656,992,80]`；候选 187
  - `Keyboard Shortcuts` `[1080,524,401,343]`；候选 186
  - `Interface Customization` `[1020,492,519,409]`；候选 217
  - `Options — User Defined CRS` `[886,133,1045,773]`；候选 217
- 所有 step3 按钮文本已记录，证实**标准按钮是中文**：`取消`（Cancel，enabled=True）、`确定`（OK）、`关闭`（Close）、`帮助`、`应用`、`重置` 等（QGIS 菜单/工具栏文本是英文，但 Qt 对话框标准按钮跟随中文本地化）。

## 2. 结果：0/6（原因 = 英文指令 vs 本地化按钮 + 无 Cancel 对话框中）

| 指标 | 结果 |
|---|---:|
| 完整 3 步成功 | **0/6 = 0%** |
| Step1 菜单选择 / 打开 | 6/6 / 5/6（Raster→Raster Calculator 菜单打开 false） |
| Step2 选择 / 对话框打开 | 5/6 / 5/6（均正确；标题见上） |
| Step3 top1 `Cancel` 匹配 | **0/6**（`target_candidates=[]`；top1 多为 `Cartography` / 主窗控件；safe_cancel 拦截未点击） |
| 恢复 | **6/6**（fallback WM_CLOSE/close_dialogs，bridge ping ok，无遗留窗口） |

- 逐任务按钮事实：
  - `Project Properties — CRS`：有 **`取消`**（enabled=True）；
  - `Project Snapping Settings`：按钮只有 `关闭`/`All Layers`/`Vertex`/`Allow Overlap`，**没有 Cancel/取消**；
  - `Keyboard Shortcuts`：按钮有 `关闭`/`Set None`/`Set Default`/`Load…`/`Save…`/`帮助`，**没有 Cancel/取消**；
  - `Interface Customization`：有 **`取消`**（enabled=True）；
  - `Options — User Defined CRS`：有 **`取消`**（enabled=True）；
  - `Raster Calculator`：本轮 step1 菜单打开 false，未见对话框；
- 预注册 stop rule 触发（≤1/6）→ 记 **blocker（任务/本地化口径：英文 Cancel 假设与本桌面 Qt 中文按钮不符；且部分对话框无 Cancel）**；0 错误点击，6/6 恢复；step1/2 选择 5/6+5/6 与之前一致（第 6 例 step1 Raster 菜单打开失败待复测）。

## 3. 判定与边界

- **仪器已修好**：step3 现在真实看到打开的 QDialog 及其 UIA 控件与按钮文本；本轮 0/6 不是“模型不会点取消”，而是 **步骤3指令 `Click the 'Cancel' button` 在本机 UI 实际文本为 `取消`（或对话框只有 `关闭`）**，词面策略无候选匹配（safe_cancel 拦截）；
- 需要把 step3 任务定义改为**本地化真实标签**（`取消`）并只选有 `取消` 按钮的对话框；不修改策略/不训练新模型先验证；
- 0 采集、未重训 Florence；live 标签未进入训练；0.6 训练分钟已计。

## 4. 下一步（`M234`，本地化 step3 任务重测）

- 用同一修复版窗口枚举（win32gui hwnd + per-hwnd UIA），**任务改为 5 个有实际 `取消`（Cancel）按钮的安全对话框任务**：
  1. Project → Properties…（Project Properties — CRS，有 取消）
  2. Settings → Custom Projections…（Options — User Defined CRS，有 取消）
  3. Settings → Interface Customization…（有 取消）
  4. Settings → Options…（有 取消）
  5. Raster → Raster Calculator…（预期有 取消；若菜单打开仍 false 记录）
- Step3 指令改为实际 UI 文本：**`Click the '取消' button`**（或与 M220 同格式 `Click the '取消' button`；安全白名单：去 `&` 后 clean_text == `取消`）；记录按钮文本/候选/enabled；点击后 1.0s 验证对话框 hwnd 消失；其余步骤同 M229/M231（step1 menubar 过滤、2.5s step2 等待、恢复检查）；
- 判据：完整 3 步闭环 **≥4/5 = strong、3/5 = partial、≤2/5 = fail**；恢复必须 100%；若 ≤1/5 或恢复失败记 blocker；0 采集、live ≤30 分钟、确定性 M220 重训 ~1 分钟；不重训 Florence。

## 5. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-17 | v1.0 | M233：窗口枚举修复成功（step3 看到 QDialog 按钮文本：取消/确定/关闭/帮助）；但英文 `Cancel` 匹配不到本地化 `取消`，且部分对话框无 Cancel，0/6 为任务/本地化口径失败；soft blockers记录；下一歩 M234 用 5 个有 `取消` 按钮的对话框 + 中文实际标签指令 `Click the '取消' button` 重测 |
