# M230 预注册：**新菜单/新任务**两步状态依赖闭环泛化（7 个安全任务；同 M229 协议）

> 日期：2026-12-17（今日训练预算 2.1/600 分钟；采集 1/2；本步 0 采集；确定性 M220 配方 CPU 重训约 0.5 训练分钟；live ≤30 分钟）
> 背景：`M229` 在同 7 个安全菜单→对话框任务上（3 菜单 Project/Settings/Raster，2.5s 等待）达 **7/7=100% strong**（选择 14/14、菜单 7/7、对话框 7/7、恢复 7/7），并确认 M224 两失败是 lazy dialog。本步用**新 7 个安全任务/新菜单**检验两步闭环策略泛化（Plugins/Layer/Raster/Mesh/Processing），同策略配方、同安全闸、同 2.5s 等待。
> `moves:` M5 多步闭环泛化：从 M229 的 3 菜单/7 任务扩到 5 个新菜单下的 7 个新安全任务，检验环境反馈多步策略不依赖单一菜单集合。
> `expected_delta:` 新 7 任务原始完整 2 步闭环：**≥6/7 = strong、5/7 = partial、≤4/7 = fail**；恢复必须 100%；记录每任务 step2 目标候选 enabled 标志、新窗口标题、选择/对话框/恢复细分；与 M229 7/7 对照。
> `stop_rule:` 一次预注册 live 会话（≤30 分钟）；0 采集；确定性复用 M220 配方（旧 68+fanout 175，不接触 live 标签）；仅白名单 7 新安全任务；点击后 2.5s 验证新顶层窗口并关闭恢复；若 ≤2/7 或恢复失败记 blocker；若 3–5/7 记录边界并按 enabled/窗口分类区分环境项与策略错误（不重复同配置、不重训 Florence）。

## 1. 7 个新安全任务（菜单 → 菜单项；均来自旧 fanout 菜单项文本）

| # | 菜单 | 菜单项 | 预期动作（打开后安全关闭/取消） |
|---|---|---|---|
| 1 | Plugins | `Manage and Install Plugins…` | 插件管理对话框 |
| 2 | Layer | `Embed Layers and Groups…` | Embed Layers and Groups 对话框 |
| 3 | Layer | `Georeferencer…` | Georeferencer 窗口 |
| 4 | Raster | `Align Rasters…` | Align Rasters 对话框 |
| 5 | Mesh | `Mesh Calculator…` | Mesh Calculator 对话框 |
| 6 | Processing | `Model Designer…` | Graphical Modeler 窗口 |
| 7 | Processing | `History…` | Processing History 对话框 |

- 指令：step1 `Click the '<menu>' menuitem`；step2 `Click the '<item>' menuitem`；
- 策略：M220 确定性重训 7,745 参数 ranker（54 维特征，hidden64，seed20261216；旧 68+fanout 175，4 变体=972；CPU ~30s；无 live 标签）；每步 live `qgis_observation`+dedupe 候选池重取（当前 main state 约 235 候选）；
- Step1 安全闸：菜单名白名单（13 menubar 名）且中心 y≤60；0.75s 后 UIA y>50 MenuItem 数增加 ⇒ 菜单打开；保持打开；
- Step2 安全闸：目标菜单项文本在 7 项白名单且中心 y>45；记录所有 clean_text==item 候选的 enabled/rect/kind/class 与 top-1 enabled；点击后等待 **2.5s**，出现新可见顶层窗口（≥40×30 非 tooltip）⇒ dialog_opened；记录标题/尺寸/class；
- 关闭：新窗口 WM_CLOSE（必要时 Esc / bridge close_dialogs），Esc 收菜单；验证无残留新窗口、dropdown 回 baseline、bridge ping ok ⇒ restored；
- 完整 2 步成功 = step1 选择正确 & safe & 菜单打开 & step2 选择正确 & safe & 对话框打开 & restored；恢复失败立即停止后续任务；enabled=false 照常点击/记录，不换任务。

## 2. 判据（锁定）

| 新 7 任务完整 2-step 成功 | 判定 |
|---|---|
| **≥6/7（≥85.7%）** | strong（泛化到新菜单/任务成立） |
| **5/7（71.4%）** | partial |
| **≤4/7** | fail（≤2/7 记 blocker） |

- 恢复必须 100%（7/7），否则 fail/blocker 中止；
- 报告：step1/step2 选择正确数、菜单打开数、对话框打开数、新窗口标题、enabled 标志、失败分类（disabled/no-op vs 无窗口 vs 选择错）；0 采集、未重训 Florence；不重复 hard NL 同配置。

## 3. 边界

- 新任务集 7 个（菜单 5 个：Plugins/Layer/Raster/Mesh/Processing），但仍是 QGIS 单应用/安全打开-关闭对话框、精确可访问名模板；部分菜单项可能打开 dock/窗口而非 modal（由实际新窗口判定）；
- 与 M229 同协议、同模型配方；0 新数据；单轮 ≤30min；结果不外推跨软件或自然语言 hard paraphrase。
