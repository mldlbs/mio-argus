# M237 预注册：**4 步顺序闭环**（菜单→对话框→`取消`关闭→再打开另一个菜单并验证）

> 日期：2026-12-17（今日训练预算 7.1/600 分钟；采集 1/2；本步 0 采集；确定性 M220 配方 CPU 重训约 0.7 训练分钟；live ≤30 分钟）
> 背景：`M229`/`M231` 两步 14/14 strong；`M234`/`M235`/`M236` 本地化 3 步共 14/15 strong（Dialog Cancel/Close，含窗口作用域）。本步检验 **4 步顺序依赖**：策略在对话框被 `取消` 关闭、窗口/候选池回到主界面后，继续选择另一个菜单并打开（动态状态恢复 + 继续操作）。
> `moves:` M5 多步闭环深度：从 3 步“打开→对话框→取消”扩展到 4 步“打开→对话框→取消→再开另一菜单”，检验顺序状态转换和恢复后继续选择能力。
> `expected_delta:` 5 个安全序列完整 4 步闭环（step1 菜单 A 打开 → step2 菜单项打开对话框 → step3 `取消` 关闭对话框 → step4 菜单 B 打开并验证下拉）**≥4/5 = strong、3/5 = partial、≤2/5 = fail**；恢复必须 100%；记录每一步选择/验证、对话框 hwnd/标题、取消按钮文本/enabled、step4 菜单打开验证；0 采集。
> `stop_rule:` 一次预注册 live 会话（≤30 分钟）；0 采集；确定性复用 M220 配方（不接触 live 标签）；仅 5 个安全序列；step1/step4 菜单栏区域过滤；step3 对话框窗口作用域 + 仅点归一化文本 `取消` 的按钮；step2 2.5s 等待；失败才 fallback；恢复失败立即中止；若 ≤1/5 或恢复失败记 blocker；2/5 记录边界；不重训 Florence。

## 1. 5 个安全 4 步序列（step1-3 同 M234，step4 新菜单 B）

| # | Step1 菜单 A | Step2 菜单项（打开对话框） | Step3 本地化按钮 | Step4 菜单 B |
|---|---|---|---|---|
| 1 | Project | Properties…（Project Properties — CRS） | `取消` | Settings |
| 2 | Layer | Embed Layers and Groups…（Select Layers and Groups to Embed） | `取消` | Project |
| 3 | Settings | Interface Customization…（Interface Customization） | `取消` | Raster |
| 4 | Settings | Options…（Options — User Defined CRS） | `取消` | Layer |
| 5 | Raster | Raster Calculator…（Raster Calculator） | `取消` | Settings |

- 策略：M220 确定性重训 7,745 参数 ranker（旧 68+fanout 175，4 变体=972，54 维，hidden64，seed20261216，CPU ~30-50s；无 live 标签）；
- Step1：live 全池 → menubar 区域过滤（中心屏内且 y<60）→ 指令 `Click the '<menuA>' menuitem` → 白名单菜单 + y≤60 → 点击，0.75s 后 y>50 MenuItem 数增加 ⇒ 菜单 A 打开；
- Step2：扩展池 → `Click the '<item>' menuitem` → 白名单 5 项且 y>45 → 记录目标 enabled → 点击，等待 2.5s → 新可见顶层窗口 ⇒ 对话框打开；保留对话框进入 Step3；
- Step3：对 Step2 对话框 hwnd（per-hwnd UIA，win32gui 枚举 QGIS pid 可见窗口）作用域构建候选池 → 指令 `Click the '取消' button` → 归一化文本==`取消` 且屏内 → 点击 → 等待 1.0s → 验证 `dialog_h` 不再可见 ⇒ `dialog_closed_by_cancel=true`；失败才 fallback；
- **Step4**：确认对话框已关闭后 focus 主窗并等待 0.3s；重新 `qgis_observation` 取主窗全池 → 过滤到 menubar 区域（中心屏内 y<60）→ 指令 `Click the '<menuB>' menuitem` → 白名单 13 菜单 + y≤60 → 点击，0.75s 后 y>50 MenuItem 数增加 ⇒ 菜单 B 打开；随后 Esc 收菜单、close_dialogs；
- 收尾验证无遗留新窗口、dropdown 回 baseline、bridge ping ok ⇒ restored；恢复失败立即中止；
- **完整 4 步成功** = step1 正确+safe+菜单打开 & step2 正确+safe+对话框打开 & step3 正确+safe+取消关闭且未用 fallback & step4 正确+safe+菜单 B 打开 & restored。

## 2. 判据（锁定）

| 完整 4-step 成功（5 序列） | 判定 |
|---|---|
| **≥4/5（80%）** | strong |
| **3/5（60%）** | partial |
| **≤2/5** | fail（≤1/5 记 blocker） |

- 恢复必须 5/5 100%；报告每步选择/验证、step3 按钮文本/取消候选/enabled/qgis_windows、step4 菜单 B 打开验证、新窗口标题、restore；0 采集、未重训 Florence；不外推跨软件/hard NL。

## 3. 边界

- 5 个序列均安全（打开对话框后点 `取消`，不改文件/项目；step4 仅打开菜单后 Esc）；QGIS 单应用；菜单英文/按钮中文本地化沿用 M233-M236；
- 单 QGIS/5 序列/4 步；0 采集；live 标签不入训练；确定性重训 ~0.7 分钟；不重训 Florence。
