# M232 预注册：live QGIS **3 步闭环**（菜单 → 菜单项打开对话框 → 观察对话框控件 → 点击 Cancel 关闭）

> 日期：2026-12-17（今日训练预算 3.1/600 分钟；采集 1/2；本步 0 采集；确定性 M220 配方 CPU 重训约 0.5 训练分钟；live ≤30 分钟）
> 背景：`M229`/`M231` 已在两套各 7 个安全菜单→对话框两步任务上 **14/14 完整两步 strong**（step1 menubar 过滤、2.5s 等待、选择全对、对话框打开/恢复 100%）。下一步把闭环扩到 **3 个策略动作**：第 3 步在打开的对话框窗口候选池里选择 `Cancel` 按钮关闭（真实对话框交互，而非脚本 WM_CLOSE 关闭）。
> `moves:` M5 多步闭环深化：从“打开/关闭对话框”两步扩展到“菜单→菜单项→对话框内 Cancel 按钮”3 步；策略需在新窗口（对话框）UIA 候选池中重新观察与选择，推进真实多步桌面任务能力。
> `expected_delta:` 6 个安全对话框任务（Project→Properties…、Project→Snapping Options…、Settings→Keyboard Shortcuts…、Settings→Interface Customization…、Settings→Options…、Raster→Raster Calculator…）完整 **3 步闭环 ≥5/6 = strong、4/6 = partial、≤3/6 = fail**；恢复必须 100%；报告 step1/2/3 选择正确、菜单打开、对话框打开、Cancel 点击后对话框窗口消失验证、enabled 标志、窗口标题；0 采集。
> `stop_rule:` 一次预注册 live 会话（≤30 分钟）；0 采集；确定性复用 M220 配方（不接触 live 标签）；仅 6 个白名单安全任务、step3 仅允许点击文本为 `Cancel` 的白名单按钮；点击后验证对话框消失、主窗恢复；若 step3 失败/窗口未关先安全 fallback WM_CLOSE+close_dialogs；若 ≤1/6 或恢复失败记 blocker；2–3/6 记录边界；不重训 Florence。

## 1. 6 个任务与三步协议（锁定）

| # | Step1 | Step2 | 预期对话框窗口（Step2 验证） |
|---|---|---|---|
| 1 | Project | Properties… | Project Properties — CRS |
| 2 | Project | Snapping Options… | Project Snapping Settings |
| 3 | Settings | Keyboard Shortcuts… | Keyboard Shortcuts |
| 4 | Settings | Interface Customization… | Interface Customization |
| 5 | Settings | Options… | Options — User Defined CRS |
| 6 | Raster | Raster Calculator… | Raster Calculator |

- 策略：确定性 M220 重训 7,745 参数 ranker（旧 `cand_manifest` 68 可召回 + fanout 175 ×4 变体=972；54 维；hidden64；seed20261216；~30s CPU；无 live 标签）；
- **Step1**（同 M231）：live `qgis_observation` 全池 → 过滤到 menubar 区域（中心在屏幕内且 y<60）→ 指令 `Click the '<menu>' menuitem` → 白名单 13 菜单 + y≤60 → 点击 → 0.75s 后 y>50 MenuItem 数增加 ⇒ 菜单打开；菜单保持打开；
- **Step2**：扩展池（含下拉菜单项）→ 指令 `Click the '<item>' menuitem` → 白名单 6 菜单项且 y>45 → 记录目标候选 enabled/rect → 点击 → 等待 **2.5s** → 新可见顶层窗口（≥40×30 非 tooltip）⇒ 对话框打开（记录 hwnd/标题/尺寸）；**不再立刻脚本关闭对话框**，进入 Step3；
- **Step3（新）**：观察 **QGIS 进程所有可见顶层窗口（主窗+对话框）的 UIA 控件**（pywinauto UIA，控件类型 Button/CheckBox/ComboBox/Edit/RadioButton/TabItem/ToolButton/SplitButton；取 text/rect/enabled/control_type；dedupe），指令 `Click the 'Cancel' button`；安全闸仅允许 clean_text==`cancel` 的按钮且中心在屏幕内；记录候选池大小、目标 `Cancel` 候选 enabled 标志、top1 文本/rect/role；点击 top1 后等待 1.0s，验证 Step2 新窗口 hwnd 不再可见 ⇒ `dialog_closed_by_cancel=true`；
- 若 Step3 选择/点击失败或对话框未消失：记为 Step3 失败，随后用安全 fallback（WM_CLOSE + Esc + bridge close_dialogs）关闭并记录 `fallback_used=true`；
- 收尾：Esc 收菜单 + close_dialogs；验证无遗留新窗口、y>50 MenuItem 回 baseline、bridge ping ok ⇒ `restored=true`；恢复失败立即中止后续任务；
- **完整 3 步闭环成功** = step1 选择正确 & safe & 菜单打开 & step2 选择正确 & safe & 对话框打开 & step3 选择正确 & safe & `dialog_closed_by_cancel=true` & restored（且未用 fallback）。

## 2. 判据（锁定）

| 完整 3-step 闭环成功（6 任务） | 判定 |
|---|---|
| **≥5/6（≥83.3%）** | strong |
| **4/6（66.7%）** | partial |
| **≤3/6** | fail（≤1/6 记 blocker） |

- 恢复必须 100%（6/6），否则 fail/blocker 中止；报告每步选择/验证、Step3 候选池/目标 enabled/Cancel 文本 top1、新窗口标题；0 采集、未重训 Florence；不外推跨软件/hard NL。

## 3. 边界

- 6 个任务均为 M229 已验证安全对话框（只打开后 Cancel 取消，不点 OK/Apply、不改文件/项目）；
- Step3 候选来自 QGIS 进程可见窗口 UIA 控件；目标按钮文本假定英文 `Cancel`（QGIS 界面英文）；若某对话框按钮文本不同则按实记录 fail，不临时换任务；
- 单 QGIS/单布局/3 步；结果不外推跨软件或自然语言语义。
