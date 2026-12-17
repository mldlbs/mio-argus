# M270 结果：M264 协议泛化到 5 个新安全 QGIS 任务 **失败 1/5**（step1/2 5/5 成功；新对话框按钮多为 `关闭` 而非 `取消`，Plugins 弹出 `Fetching repositories` 瞬态空按钮窗）

> 日期：2026-12-18　预注册：`M270_PREREG.md`（5 新任务；5/5 + 活跃中位 ≤25.575ms = strong；<5/5 = fail）
> 成本：**0 采集**；确定性 M220 配方 CPU 重训 **38.6 秒**（计 0.6 训练分钟）；live 脚本 **1.74 分钟**；今日训练预算 **1.7/600 分钟**、采集 **0/2**。

---

## 1. 结果（5 新任务；QGIS 3.44.15 pid 30708；step1/2 无 bridge UIA MenuItem-only；step3 Button-only + 固定指令 `取消`；修正 dialog_h 关闭判据）

| 新任务 | Step1 菜单 | Step2 菜单项/对话框 | Step3 Button-only 池与结果 | closed | 恢复 | 完整成功 |
|---|---|---|---|---|---|---|
| Project→`Snapping Options…` | 5/5 中 ✅（`Project`） | ✅ `Snapping Options…` → `Project Snapping Settings` | Button-only 池 3：`关闭`(en)、`All Layers`(dis)、`Vertex`(dis)；**无 `取消`** → top1 `Vertex` 安全闸拒绝不点击 → fallback | False→fallback | ✅ | **False** |
| Settings→`Keyboard Shortcuts…` | ✅ | ✅ → `Keyboard Shortcuts` | Button-only 池 7：`关闭`/`Set None`/`Set Default`/`Load…`/`Save…`/`帮助`；**无 `取消`** → top1 `Save…` 拒绝 → fallback | False→fallback | ✅ | **False** |
| Plugins→`Manage and Install Plugins…` | ✅ | ✅ → `Fetching repositories`（网络进度窗） | Button-only 池 **0**（wrap 147.5ms 后无 Button；仍在拉取中）→ 空池不点击 → fallback | False→fallback | ✅ | **False** |
| Processing→`History…` | ✅ | ✅ → `Processing History` | Button-only 池 5：`关闭`/`帮助`/`Clear`/`Save As…`；**无 `取消`** → top1 `Clear` 拒绝 → fallback | False→fallback | ✅ | **False** |
| Layer→`Embed Layers and Groups…` | ✅ | ✅ → `Select Layers and Groups to Embed` | Button-only 池 5：`关闭`/`…`/`确定`(dis)/`取消`/`帮助`；top1 **`取消`** `[1303,826,80,20]` 点击 → 关闭 | ✅ | ✅ | **True** |

**汇总**：
- 完整 3 步闭环 **1/5 = 20%（fail）**；Step1 菜单选择/打开 **5/5**；Step2 菜单项/对话框打开 **5/5**；Step3 `取消` 正确选择/关闭 **1/5**；恢复/清理 **5/5**（fallback 关闭其余 4 窗）；0 错误点击（安全闸拒绝非白名单/错误文本，无越权点击）。
- 15 步活跃中位 **26.02ms**（obs 25.20 + score 0.87；p25–p75 19.02–30.88；min–max 10.93–148.02）；按步骤中位 menu_open 19.65 / dialog_open 30.42 / cancel_close 18.60ms；比值 98.29× vs screenshot-only、3,226.5× vs teacher；**但此延迟仅作诊断，不构成成功主张**（完整仅 1/5）。
- 覆盖参考：15 检查中 11 top1 一致/目标存在（step1/2 10/10 全过；step3 仅 Embed 1/1 有 `取消`；其余 4 个对话框实际按钮词/瞬态窗口不含 `取消`，按预注册记失败）。
- helper_new_windows 本轮 5/5 空；still_before/after_cleanup 5/5 空；restored 5/5。

## 2. 判定与边界

- **失败原因（泛化边界，非观测延迟）**：新任务对话框标准关闭按钮多为本地化 **`关闭`**（Snapping/Keyboard/History）而非旧 5 任务的 `取消`；固定指令 `取消` 在这些对话框无候选、安全闸拒绝点击→fallback。Plugins 任务弹出瞬态 `Fetching repositories`（网络/加载进度窗，Button-only 池为空），不适合作为稳定安全任务。
- **成立**：M264 的观测/关闭判据在 5 个新任务的 step1/2 均 5/5 成功（菜单打开、对话框检测、关闭后恢复 5/5、无残留/无错误点击），说明观测泛化基本成立；但**闭环成功不成立（1/5 fail）**，因步骤 3 按钮词/瞬态窗未泛化。
- **不主张**：M264 协议已泛化到新任务（fail）；不把 26.02ms 延迟当成功 cost 结果；0 采集、未重训 Florence。

## 3. 下一步（`M271`：泛化修正——对话框本地化关闭按钮 `关闭`/`取消` 自动选择 + 去掉不稳定的 Plugins/Fetching 任务）

- 预注册 M271：在 **4 个新安全任务**（Snapping Options、Keyboard Shortcuts、Processing History、Embed Layers and Groups；排除 Plugins 因 Fetching repositories 外部网络瞬态）上复测 M264 观测协议，step3 改为：Button-only 池中查找 enabled 且归一化文本 ∈ {`取消`,`关闭`} 的按钮（优先 `取消`，否则 `关闭`），用实际发现的按钮文本生成指令 `Click the '<text>' button` 再评分/安全闸/点击；其余（step1/2 无 bridge UIA MenuItem-only、修正 dialog_h 关闭判据、helper 清理、fallback）不变；
- 判据：4/4 完整成功 + 恢复 4/4 + 12 步（4 tasks×3）活跃中位 **≤25.575ms** = **strong**；4/4 且 25.575<中位<30.26ms = **partial**；<4/4 或中位≥30.26ms = **fail**；0 采集、确定性重训 ~0.6 分钟；若仍 <4/4 记失败并停止该配置（不重复 3 次）；不重训 Florence。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-18 | v1.0 | M270：M264 协议泛化 5 新任务 fail 1/5（step1/2 5/5、恢复 5/5；3 对话框按钮为 `关闭` 无 `取消`、Plugins `Fetching repositories` 空按钮池；0 错误点击；活跃中位 26.02ms 仅诊断）；下一步 M271 泛化本地化关闭按钮 {取消,关闭} 并排除不稳定 Plugins 任务（4 新任务） |
