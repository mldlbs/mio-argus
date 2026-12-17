# M239 预注册：6 步双对话框组合 **新 6 个安全序列**（含文件对话框 Open/Save As/Add Layer Definition File）

> 日期：2026-12-17（今日训练预算 10.1/600 分钟；采集 1/2；本步 0 采集；确定性 M220 配方 CPU 重训约 0.7-1 训练分钟；live ≤30 分钟）
> 背景：`M238` 在 5 个安全序列上 6 步双对话框组合闭环 **5/5=100% strong**（菜单 A→对话框 A→`取消`→菜单 B→对话框 B→`取消`，每步 5/5、恢复 5/5、0 fallback）。本步用 **6 个新组合**（含 3 个文件对话框任务：Project→Open…、Project→Save As…、Layer→Add from Layer Definition File…）测试六步组合泛化。
> `moves:` M5 多步组合泛化：从 M238 的 5 个序列扩展到 6 个新组合（跨更多菜单/文件对话框类型），检验六步双对话框闭环的稳定性与泛化。
> `expected_delta:` 6 个新序列完整 6 步闭环 **≥5/6 = strong、4/6 = partial、≤3/6 = fail**；恢复必须 100%；记录每一步选择/验证、两对话框标题/hwnd、按钮文本、`取消` enabled、qgis_windows、恢复；0 采集。
> `stop_rule:` 一次预注册 live 会话（≤30 分钟）；0 采集；确定性复用 M220 配方（不接触 live 标签）；仅 6 个安全序列；step1/step4 菜单栏区域过滤；step2/step5 2.5s 等待、白名单菜单项；step3/step6 对话框窗口作用域且仅点归一化文本 == `取消` 的按钮；失败才 fallback；恢复失败立即中止；若 ≤1/6 或恢复失败记 blocker；2–3/6 记录边界；不重训 Florence。

## 1. 6 个新安全 6 步序列（所有对话框均来自 M235/M234 实测有 `取消`）

| # | Step1 菜单 A | Step2 菜单项 A（对话框 A） | Step4 菜单 B | Step5 菜单项 B（对话框 B） |
|---|---|---|---|---|
| 1 | Project | Open…（Open Project 文件对话框） | Layer | Embed Layers and Groups…（Select Layers and Groups to Embed） |
| 2 | Project | Save As…（Save Project As 文件对话框） | Mesh | Mesh Calculator… |
| 3 | Layer | Add from Layer Definition File…（文件对话框） | Raster | Raster Calculator… |
| 4 | Settings | Interface Customization… | Project | Open…（文件对话框） |
| 5 | Mesh | Mesh Calculator… | Settings | Options…（Options — User Defined CRS） |
| 6 | Layer | Embed Layers and Groups… | Project | Save As…（文件对话框） |

- Step1：live 全池 → menubar 区域过滤（中心屏内 y<60）→ `Click the '<menuA>' menuitem` → 白名单菜单 + y≤60 → 点击，0.75s 后 y>50 MenuItem 增加 ⇒ 菜单 A 打开；
- Step2：扩展池 → `Click the '<itemA>' menuitem` → 白名单 6 项且 y>45 → 点击，等待 2.5s → 新可见顶层窗口 A（记录标题/hwnd）⇒ 对话框 A 打开；保留进入 Step3；
- Step3：对话框 A hwnd 作用域 UIA 候选 → `Click the '取消' button` → 归一化==`取消` 且屏内 → 点击，等待 1.0s → 验证 dialog_hA 消失；失败 fallback；
- Step4：确认对话框 A 关闭且无 fallback → focus 主窗等待 0.35s → `qgis_observation` 全池 → menubar 区域过滤 → `Click the '<menuB>' menuitem` → 白名单菜单+y≤60 → 点击，0.75s 后 y>50 MenuItem 增加 ⇒ 菜单 B 打开；
- Step5：扩展池 → `Click the '<itemB>' menuitem` → 白名单 6 项（itemA/B 合并）且 y>45 → 点击，等待 2.5s → 新可见顶层窗口 B ⇒ 对话框 B 打开；
- Step6：对话框 B hwnd 作用域 UIA 候选 → `Click the '取消' button` → 归一化==`取消` 且屏内 → 点击，等待 1.0s → 验证 dialog_hB 消失；
- 收尾 Esc/close_dialogs，验证无遗留新窗口（A/B）、dropdown 回 baseline、bridge ping ok ⇒ restored；恢复失败立即中止；
- **完整 6 步成功** = 6 步每步选择正确+safe+验证（菜单打开/对话框打开/取消关闭）×2 且无 fallback 且 restored。

## 2. 判据（锁定）

| 完整 6-step 成功（6 序列） | 判定 |
|---|---|
| **≥5/6（≥83.3%）** | strong |
| **4/6（66.7%）** | partial |
| **≤3/6** | fail（≤1/6 记 blocker） |

- 恢复必须 6/6 100%；报告每步选择/验证、对话框标题/hwnd、按钮文本、取消候选 enabled、qgis_windows、restore；0 采集、未重训 Florence；不外推跨软件/hard NL。

## 3. 边界

- 6 个序列均安全：文件对话框与设置对话框只点 `取消`（未打开/未保存/未载入任何文件，不改项目）；QGIS 单应用；菜单英文/按钮中文沿用 M233-M238；
- 单 QGIS/6 序列/6 步；0 采集；live 标签不入训练；确定性重训 ~0.7-1 分钟；不重训 Florence。
