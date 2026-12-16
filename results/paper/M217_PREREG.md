# M217 预注册：新一次真实 QGIS **同屏多目标具名指令**采集（fanout，释放旧 fresh55 歧义瓶颈）

> 日期：2026-12-16（今日训练预算 104.1/600 分钟；采集预算 **0/2**；单次采集 ≤60 分钟）
> 背景：`M216` 端到端 Florence 路线在旧 fresh55 上 0/55 已关闭；旧 fresh55 全是 `Click the combobox`(43)/`Click the button`(12) 的歧义模板，且 combobox 目标只有 4 个重复顶部矩形。继续在同一歧义集上无法区分“模型不会定位”与“指令本身无信息”。
> 本步按 `M217` 做 **新真实 QGIS 采集**：用 `collect_fanout_qgis.py` 的**同屏多目标扇出**协议（同一截图配多个具名目标，排除布局捷径），从当前运行中的 QGIS 3.44.15（bridge ok、桌面 2560×1440 可用）采集**具名控件/菜单项**指令与目标矩形，生成全新、独立的真实 QGIS 数据；旧 fresh55 留作历史记录，不再当主评测。
> `moves:` 补 M5 真实 GUI 泛化与可证伪性所需的**无歧义具名指令真实数据集**（旧 55 行歧义集之外），为下一步把旧 fresh55 并入训练、在新具名集上诚实评测 10⁸ vs 8B 提供独立测试。
> `expected_delta:` 采集到 **≥80 行具名目标、≥8 张不同截图**（menubar + main_controls + ≥6 个菜单截图），且 **0 行**是 `Click the combobox/button` 通用模板；每行有可解析目标矩形（`meta.rect`/`params`）；产出固定目录与 manifest，行级/图像级与所有旧数据 resolve 后交集 = 0；下一步在此新集上给出学生/8B 首个具名指令基线（目标：学生 ≥20% partial，≥40% 且 >同集 8B strong）。
> `stop_rule:` 仅 **1 次**采集会话（今日 1/2），≤60 分钟；若脚本 2 次启动失败或 <30 行 / 或全为通用模板，则记录 blocker，不再重复启动，改查可用 UI 预训练模型或重定义任务；不改旧数据、不触碰 QGIS 文件、只开菜单后 Esc（脚本安全约束）。
> 成本：1 次采集会话（≤60 分钟，实际预计 2–5 分钟），0 训练分钟；产出写入 `artifacts/computer_use_inloop/fanout/<ts>/`（gitignored），结果记录在 `results/computer_use/`。

## 采集协议（锁定）

- 脚本：`experiments/computer_use/collect_fanout_qgis.py --max-menus 12 --max-items 12 --fullscreen`
  （最大化 QGIS 主窗口、截全屏 2560×1440、只点菜单栏打开下拉并枚举 `MenuItem`，不点下拉条目、每轮 Esc）。
- 图像与目标：
  1) `menubar.png`：菜单栏 N 个 `Click the '<name>' menu`；
  2) `main.png`：主界面具名控件（Button/CheckBox/ComboBox/Edit/RadioButton，文本非空且 4–40 字符）
     `Click the '<text>' <control_type>`；
  3) `menu_XX.png`：每个菜单下拉的 `Click the '<item>' menuitem`（最多 12 项）。
- 去重：同 (text, rect) 去重；只保留名称非空、rect 宽高≥阈值且落在窗口内。
- 后续转训练/评测格式：`instruction` 原样；目标矩形取 `meta.rect`（屏幕坐标 xyxy），点击点取 rect 中心；
  `screen` = 图像尺寸；与旧 890 条 demo / audit / m1d / fresh55 的图像 resolve 比对（新文件必须 0 交集）。
- 不做：不做闭环、不修改 QGIS 项目文件、不触发保存/导出、不打开文件、不采其他桌面窗口。

## 判据（锁定）

| 采集结果 | 判定 |
|---|---|
| ≥80 行具名、≥8 图、0 通用模板、与旧图 resolve 交集 0、每行 rect 有效 | **通过**：新集冻结为 `fanout_<ts>` 独立评测候选 |
| 30–79 行或 4–7 图但仍具名且 0 泄漏 | partial：记录可用子集与原因，下一步决定补采（≤2 次/天）或部分使用 |
| <30 行 / 脚本失败 / 或含通用模板为主 / 或图像泄漏 | fail：记录 blocker，不重复启动；转 UI 预训练模型/任务重定义 |
