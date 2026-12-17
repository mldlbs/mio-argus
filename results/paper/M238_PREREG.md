# M238 预注册：**6 步组合闭环**（两个安全对话框依次打开并 `取消` 关闭，同一 episode）

> 日期：2026-12-17（今日训练预算 7.8/600 分钟；采集 1/2；本步 0 采集；确定性 M220 配方 CPU 重训约 0.7 训练分钟；live ≤30 分钟）
> 背景：`M237` 4 步顺序闭环 5/5 strong（菜单 A→对话框→`取消`→另一菜单 B）；`M234`/`M235`/`M236` 本地化三步 14/15 strong（对话框 `取消`/`关闭`，窗口作用域）。本步把两个完整 dialog-cancel 子任务串联成 **6 步 episode**：菜单 A→菜单项 A 打开对话框 A→`取消`关闭 A→菜单 B→菜单项 B 打开对话框 B→`取消`关闭 B→主窗恢复；检验多步状态切换/候选池反复切换稳定性。
> `moves:` M5 多步闭环组合：从 4 步单对话框+菜单 B 扩展到 6 步双对话框组合，验证连续多子任务的顺序状态、窗口作用域与恢复稳定性。
> `expected_delta:` 5 个安全序列完整 6 步闭环 **≥4/5 = strong、3/5 = partial、≤2/5 = fail**；恢复必须 100%；记录每步选择/验证、每个对话框 hwnd/标题/按钮文本、`取消`候选 enabled、恢复；0 采集。
> `stop_rule:` 一次预注册 live 会话（≤30 分钟）；0 采集；确定性复用 M220 配方（不接触 live 标签）；仅 5 个安全序列；step1/step4 菜单栏区域过滤；step2/step5 2.5s 等待、白名单菜单项；step3/step6 对话框窗口作用域且仅点归一化文本 == `取消` 的按钮；失败才 fallback；恢复失败立即中止；若 ≤1/5 或恢复失败记 blocker；2/5 记录边界；不重训 Florence。

## 1. 5 个安全 6 步序列（两对话框均实测有 `取消` 按钮）

| # | Step1 菜单 A | Step2 菜单项 A（对话框 A） | Step4 菜单 B | Step5 菜单项 B（对话框 B） |
|---|---|---|---|---|
| 1 | Project | Properties…（Project Properties — CRS） | Settings | Interface Customization…（Interface Customization） |
| 2 | Layer | Embed Layers and Groups…（Select Layers and Groups to Embed） | Raster | Raster Calculator…（Raster Calculator） |
| 3 | Settings | Options…（Options — User Defined CRS） | Mesh | Mesh Calculator…（Mesh Calculator） |
| 4 | Settings | Custom Projections…（Options — User Defined CRS） | Layer | Embed Layers and Groups…（Select Layers and Groups to Embed） |
| 5 | Raster | Raster Calculator…（Raster Calculator） | Project | Properties…（Project Properties — CRS） |

- Step1：live 全池 → menubar 区域过滤（中心屏内 y<60）→ `Click the '<menuA>' menuitem` → 白名单菜单 + y≤60 → 点击，0.75s 后 y>50 MenuItem 数增加 ⇒ 菜单 A 打开；
- Step2：扩展池 → `Click the '<itemA>' menuitem` → 白名单 5 项且 y>45 → 点击，等待 2.5s → 新可见顶层窗口 A ⇒ 对话框 A 打开；保留进入 Step3；
- Step3：对 Step2 对话框 A hwnd 作用域 UIA 候选 → `Click the '取消' button` → 归一化==`取消` 且屏内 → 点击，等待 1.0s → 验证 dialog_hA 消失 ⇒ 对话框 A 取消关闭；失败 fallback；
- Step4：确认对话框 A 关闭且无 fallback 后 focus 主窗等待 0.35s → 重新 `qgis_observation` 全池 → menubar 区域过滤 → `Click the '<menuB>' menuitem` → 白名单 13 菜单+y≤60 → 点击，0.75s 后 y>50 MenuItem 增加 ⇒ 菜单 B 打开（保持打开进入 Step5）；
- **Step5**：立即重新观察含下拉项的扩展池 → `Click the '<itemB>' menuitem` → 白名单 5 项（itemA/B 合并）且 y>45 → 点击，等待 2.5s → 新可见顶层窗口 B ⇒ 对话框 B 打开（记录标题/hwnd）；保留进入 Step6；
- **Step6**：对对话框 B hwnd 作用域 UIA 候选 → `Click the '取消' button` → 归一化==`取消` 且屏内 → 点击，等待 1.0s → 验证 dialog_hB 消失 ⇒ 对话框 B 取消关闭；
- 收尾：Esc/close_dialogs，验证无遗留新窗口（A/B）、dropdown 回 baseline、bridge ping ok ⇒ restored（恢复失败立即中止）；
- **完整 6 步成功** = step1/2/3/4/5/6 每步选择正确+safe+验证（菜单A开/对话框A开/取消关A/菜单B开/对话框B开/取消关B）且无 fallback 且 restored。

## 2. 判据（锁定）

| 完整 6-step 成功（5 序列） | 判定 |
|---|---|
| **≥4/5（80%）** | strong |
| **3/5（60%）** | partial |
| **≤2/5** | fail（≤1/5 记 blocker） |

- 恢复必须 5/5 100%；报告每一步选择/验证、两对话框标题/hwnd、按钮文本、取消候选 enabled、qgis_windows、restore；0 采集、未重训 Florence；不外推跨软件/hard NL。

## 3. 边界

- 5 个序列均安全：两对话框均只点 `取消`（不保存/不载入/不改项目）；QGIS 单应用；菜单英文/按钮中文本地化沿用 M233-M237；
- 单 QGIS/5 序列/6 步；0 采集；live 标签不入训练；确定性重训 ~0.7 分钟；不重训 Florence。
