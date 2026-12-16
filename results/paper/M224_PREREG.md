# M224 预注册：live QGIS **两步状态依赖闭环**（打开菜单 → 重取候选池 → 选择菜单项 → 打开/关闭对话框）

> 日期：2026-12-17（今日训练预算 0/600 分钟→本步复用 M220 配方确定性 CPU 重训约 0.5 分钟；采集 1/2；本步 0 采集；live ≤30 分钟）
> 背景：`M218` 同集环境反馈排序 97.71%，`M219` live 单步精确菜单闭环 12/13，`M220` live 单步对话框 10/10（精确+改写），`M223` 同集 8B 29.14% vs 环境反馈 97.71%。下一步缺口是**多步、状态依赖、候选池在步骤间变化**：打开菜单后下拉菜单项才进入候选池，策略必须重新观察并选择第二步目标。
> `moves:` M5 真实 GUI 多步闭环：把单步环境反馈策略扩展到 2 步状态依赖任务（步骤1 点开菜单并验证下拉出现；步骤2 在扩展后的候选池里选安全菜单项，验证对话框打开并关闭恢复）。
> `expected_delta:` 7 个安全 2-step 任务（14 步）上：完整 2 步闭环 **≥6/7（85.7%）= strong**；**5/7（71.4%）= partial**；≤4/7 = fail（若 ≤2/7 或恢复失败记 blocker）。同时报告 step1 菜单打开/选择正确、step2 对话框打开/选择正确、lexical2 基线、失败分类；恢复必须 100%。
> `stop_rule:` 一次预注册 live 会话（≤30 分钟）；0 采集；仅使用 M220 旧+fanout 训练配方确定性重训（不接触本轮 live 标签）；仅点击白名单菜单栏名与白名单安全菜单项，点击后验证新顶层对话框并关闭恢复；若完整 2 步 ≤2/7 或任何恢复失败记录 blocker、不重复同配置；不重训 Florence。

## 1. 7 个安全 2-step 任务（菜单名 → 安全菜单项；均为「打开对话框后关闭/取消」）

| # | 菜单（menubar 指令） | 菜单项（step2 指令） | 预期对话框/窗口 |
|---|---|---|---|
| 1 | `Click the 'Project' menuitem` | `Click the 'Properties…' menuitem` | Project Properties |
| 2 | `Click the 'Project' menuitem` | `Click the 'Snapping Options…' menuitem` | Snapping Options |
| 3 | `Click the 'Settings' menuitem` | `Click the 'Custom Projections…' menuitem` | Custom Projections |
| 4 | `Click the 'Settings' menuitem` | `Click the 'Keyboard Shortcuts…' menuitem` | Keyboard Shortcuts |
| 5 | `Click the 'Settings' menuitem` | `Click the 'Interface Customization…' menuitem` | Interface Customization |
| 6 | `Click the 'Settings' menuitem` | `Click the 'Options…' menuitem` | Options |
| 7 | `Click the 'Raster' menuitem` | `Click the 'Raster Calculator…' menuitem` | Raster Calculator |

- 任务清单来自 M217/M222 fanout 中已见的安全菜单项文本；若运行中菜单项缺失/不可用，如实记 step2 fail，不临时换任务；
- 每步前从 live 候选池（M220 同款 `qgis_observation` + dedupe，约 191 个 + 菜单项）重取候选；策略用 M220 重训的 7,745 参数 ranker（旧 68 可召回 + fanout 175 + 4 变体 = 972，seed20261216，CPU 约 32s，**0 live 标签**）；同时报告 lexical2 选择；

## 2. 闭环步骤与独立验证（锁定）

1. **Step 1**：清空旧菜单（Esc），取候选池，指令 `Click the '<menu>' menuitem`；安全闸：top-1 必须文本在 13 个菜单栏名白名单且中心 y≤60；点击后 0.7s 验证：UIA 候选池中 y>50 的 `MenuItem` 数相对 before 增加 ≥1（下拉菜单打开）；菜单保持打开进入 step2；
2. **Step 2**：立即重新取 live 候选池（含刚打开的下拉菜单项）；指令 `Click the '<item>' menuitem`；安全闸：top-1 文本必须在 7 个白名单菜单项内且 rect 中心 y>45（防点到未知/危险动作），否则不点击记 fail；点击后 1.1s 观察可见顶层窗口集合，出现新的可见顶层窗口（≥40×30、非 tooltip）⇒ `dialog_opened=true`；记录标题；
3. 关闭：对每个新窗口 `WM_CLOSE`（必要时 Esc / bridge `close_dialogs`）；再按 Esc 收菜单；验证新窗口无残留、y>50 MenuItem 数回 baseline、bridge ping ok ⇒ `restored=true`；
4. **完整 2 步闭环成功** = step1 菜单选择正确 且 菜单打开验证 且 step2 菜单项选择正确 且 安全闸通过 且 对话框打开验证 且 恢复成功；
5. 任何任务恢复失败即中止后续任务（保证 QGIS 安全）。

## 3. 判据（锁定）

| 7 个任务的完整 2-step 闭环成功 | 判定 |
|---|---|
| **≥6/7（≥85.7%）** | **strong** |
| **5/7（71.4%）** | partial |
| **≤4/7** | fail（≤2/7 时按 stop rule 记 blocker） |

- 恢复必须 100%（7/7 `restored=true`），否则 fail/blocker 并立即停止；
- 每一步同时记录 lexical2 top-1 是否正确，作为小模型 vs 词面基线对照；
- 0 采集、0 新数据；0 Florence 重训；本轮 live 标签不进入训练。

## 4. 边界

- 任务均为 QGIS 主菜单安全项（只打开项目/设置/栅格计算器类对话框并取消/关闭，不点 OK/Apply、不改文件/项目）；单应用/单布局；
- 7 个任务、14 步、菜单仅 3 个（Project/Settings/Raster）；指令为可访问名精确模板；与自然语言深层改写/跨软件不同；
- 小模型仅 7,745 参数（但本轮含 32s 确定性 CPU 重训，计入约 0.5 分钟训练预算）；结果不外推。
