# M234 结果：本地化 `取消` 3 步闭环 **5/5 = 100%（strong）**——菜单→对话框→对话框内点 `取消` 关闭

> 日期：2026-12-17　预注册：`M234_PREREG.md`（5 个有 `取消` 按钮的任务；strong ≥4/5、partial 3/5、fail ≤2/5；恢复 100%）
> 成本：**0 采集**；确定性 M220 配方 CPU 重训 **48.7 秒**（计 0.6 训练分钟）；live 脚本 **2.5 分钟**；今日训练预算 **5.9/600 分钟**、采集 **1/2**。

---

## 1. 结果（5 任务 3 步，修复版 win32gui+per-hwnd UIA 观测，指令 `Click the '取消' button`）

| 指标 | M233（英文 Cancel 假设） | **M234（本地化 取消）** |
|---|---:|---:|
| 完整 3 步闭环成功 | 0/6（任务口径失败） | **5/5 = 100%（strong）** |
| Step1 菜单选择 / 打开 | 6/6 / 5/6 | **5/5 / 5/5** |
| Step2 菜单项选择 / 对话框打开 | 5/6 / 5/6 | **5/5 / 5/5** |
| Step3 `取消` 选择 / 对话框关闭 | 0/6 | **5/5 / 5/5** |
| 恢复（bridge ping ok、无遗留） | 6/6 | **5/5** |

- 逐任务（完整 3 步均成功，未用 fallback）：
  1. Project → Properties… → `Project Properties — CRS` → 对话框按钮 `关闭/确定/取消/帮助/应用` → 点击 **`取消`**（enabled=True）→ 窗口关闭
  2. Settings → Custom Projections… → `Options — User Defined CRS` → 有 `取消`（enabled=True）→ 窗口关闭
  3. Settings → Interface Customization… → `Interface Customization` → 有 `取消`（enabled=True）→ 窗口关闭
  4. Settings → Options… → `Options — User Defined CRS` → 有 `取消`（enabled=True）→ 窗口关闭
  5. Raster → Raster Calculator… → `Raster Calculator` → 有 `取消`（enabled=True）→ 窗口关闭（step1 本轮菜单打开恢复正常）
- 窗口观测确认：step3 `qgis_windows` 同时包含主窗+打开对话框（per-hwnd UIA wrapper 生效）；所有 step3 top1 均为 `取消`，点击后对话框 hwnd 消失；
- 现场状态：5/5 restored（无遗留窗口、dropdown 回 baseline、bridge ping ok、close_dialogs closed=0）；0 错误点击。

## 2. 判定与边界

- 预注册判定 **strong（5/5 = 100%）**；确认本地化真实标签下，环境反馈小策略（7,745 参数，确定性 M220 配方重训）可在真实对话框窗口 UIA 候选池中选中 `取消` 并完成 3 步闭环；
- 与 M229/M231（两步 14/14 strong）合计：真实 QGIS 多步环境反馈闭环已从 2 步推进到 **3 步（含对话框内 UIA 按钮点击与窗口关闭验证）**；
- 边界：QGIS 菜单/工具栏英文但 Qt 标准按钮中文本地化（M233 发现）；本步仅 5 个安全对话框 + 实际 `取消` 标签；不是 hard NL 语义（M225-M228 blockers 记录）、非跨软件；0 采集、未重训 Florence；live 标签未进入训练；确定性重训 0.6 训练分钟已计。

## 3. 下一步（`M235`）

- 3 步闭环 **新任务泛化**：用同一本地化协议在另一组安全对话框任务上重测（例如 M229/M231 未用于 M234 的安全对话框：Layer→Embed Layers and Groups…、Layer→Georeferencer…、Raster→Align Rasters…、Mesh→Mesh Calculator…、Processing→Model Designer…、Processing→History…、Settings→Style Manager…；先确认实际 `取消`/`关闭` 按钮文本，若对话框无 `取消` 则按实际标准按钮文本如 `关闭` 任务化并在预注册锁定）；
- 若保留同 M234 标准：在这些新对话框上 step3 指令为实际 `取消`（或 `关闭` 若只有关闭按钮），测试完整 3 步闭环 ≥5/6 strong；
- 0 采集、live ≤30 分钟、确定性 M220 重训 0.6 分钟；不重训 Florence、不重复 hard NL。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-17 | v1.0 | M234：修复版观测 + 本地化 `Click the '取消' button` 3 步闭环 5/5=100% strong（菜单 5/5、对话框 5/5、取消选择 5/5、窗口关闭 5/5、恢复 5/5；0 fallback）；下一步 M235 新对话框任务 3 步泛化 |
