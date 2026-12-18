# M321 预注册：Notepad fresh-process `编辑→转到` 对话框恢复泛化（Esc 主路径 vs `取消` 按钮兜底；3 trials）

> 日期：2026-12-19（今日训练预算 2.0/600 分钟；采集 0/2；本步 0 采集；确定性 M220 配方 CPU 重训约 30-55s 计 0.5-1.0 训练分钟；live ≤30 分钟）
> 背景：`M257`/`M319` 已验证 Notepad `文件→页面设置` 主窗内嵌对话框→Esc 1 次恢复 3/3 strong。但空文档中 `编辑→查找/替换` 菜单项 disabled；`编辑→转到` enabled 且打开安全导航对话框（只读，不点转到/不移动光标）。本步检验另一菜单对话框的 Esc 恢复是否同样成立，并在 Esc 无效时用安全 `取消` 按钮兜底恢复（不输入文本、不执行转到）。
> `moves:` M5 跨任务/跨对话框泛化：将 Notepad 菜单→对话框→恢复从 `文件→页面设置` 扩展到 `编辑→转到`（3 fresh-process trials；检验 Esc 普适性与取消按钮兜底）。
> `expected_delta:` 每 trial 新 Notepad 进程：Step1 `编辑` menu 打开；Step2 `转到` enabled MenuItem 被策略 top1 点击；对话框出现（主窗全量 UIA 新增 >5 含 `转到`/`行号`/`取消`，或 pd2>0.05 且 UIA 新增）；Step3 无条件 Esc ≤2 次检查 UIA add/rem=0/0 且 pd_restore<0.05；若 Esc 未恢复则策略点击安全 `取消` 按钮并检查恢复；清理仅新 pid；**strong=3/3 均由 Esc 恢复；partial=3/3 恢复但 ≥1 需取消兜底（Esc 未恢复）；fail=<3/3 恢复/清理失败**；0 采集。
> `stop_rule:` 一次预注册 live 会话（≤30 分钟）；0 采集；不输入文本/不点转到或确定/不移动光标/不保存/不写文件；仅操作本次新启 Notepad 进程并终止；cleanup 失败立即中止；记录实际结果不重跑循环；不重训 Florence；不重复已停止的 close-tab/中断路线。

## 1. 协议（同 M257/M319 结构；3 trials；每 trial 新 Notepad 进程）
- 确定性 M220 ranker（7,745 参数 CPU 重训，计 0.5-1.0 训练分钟）；
- 每 trial：`notepad.exe` 新进程 → 定位/聚焦 → baseline full UIA + 截图 → Step1 `M251.score_click_target(..., "编辑", "menuitem")` 验证菜单打开（pd1>0.05 或 n_menu 增加）→ Step2 在菜单候选中找 enabled MenuItem `转到`，`score_click_target(..., "转到", "menuitem")` → 等 1.2s，计算 pd2 与主窗 full UIA diff（`M256.uia_all`），dialog_appeared = (n_added>5 且新增含 `行号`/`转到`/`取消`) 或 (pd2>0.05 且 n_added>0) → Step3 Esc ≤2 次，每次等 0.8s 检查 UIA add/rem=0/0 且 pd_restore<0.05 → 若仍未恢复，Step4 `score_click_target(..., "取消", "button")` 点击安全取消按钮（不点转到）→ 等 0.8s 检查 UIA 0/0 且 pd<0.05 → 仅终止新 pid，remaining=[]。

## 2. 判据（锁定）

| 3 trials `编辑→转到` 对话框出现与恢复 | 判定 |
|---|---|
| **3/3** 恢复且全部为 Esc 恢复，cleanup 3/3 | **strong** |
| **3/3** 恢复（deadline 含安全 `取消` 兜底），cleanup 3/3，但 ≥1 trial Esc ≤2 未恢复 | **partial** |
| **<3/3** 对话框出现/恢复 或 cleanup<3/3 | **fail（cleanup 失败中止）** |

- 0 采集、不重训 Florence；只打开导航对话框并取消，不输入/不执行转到/不改文件；不外推其他菜单/应用/语言；Esc 普适性未通过时如实记录边界。

## 3. 边界
- Notepad 中文 UI `编辑→转到`；只读导航对话框（不输入行号/不点转到/不改变文档状态）；0 采集；不重训 Florence；可逆状态改变仍以 QGIS 为准。
