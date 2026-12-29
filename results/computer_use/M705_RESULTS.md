# M705 结果：live 新应用任务第 3 次尝试 **705-ok（2/3 任务各 3/3 成功，241.9s，0 训练/0 采集）**——Firefox about:preferences 搜索 3/3（tracking 命中 3–4 条、视觉恢复 pd 0.0023–0.0030、导航不变、UIA 动态残差 1–2 记录）；VS Code Save As 取消严格恢复 3/3（基线稳定化 8–10 轮→base 75 候选，dialog Cancel 3/3，**uia_added/removed=0/0、pd 0.0013–0.0023、文件未变**）；Impress 仍 0/3（模板模态框不在 enum_visible 新窗口列表，需从主窗 UIA 树点关闭；按 §5 连续 3 次失败放弃该任务族）

> 日期：2026-12-29（M703/M704 后第 3 次尝试；预注册 `M705_PREREG.md`；冻结 M220 7,745 参数 ranker rows=243 variants=972 加载 42.6s + 通用反馈）
> 成本：0 训练/0 采集；live 241.9s；桌面探测 OK；临时进程/profile 清理；未触碰 explorer/GIMP/QGIS。

## 1. 结果（`experiments/computer_use/m705_live_newapps_third.py` → `results/computer_use/m705_live_newapps_third.json`）
| 任务 | 成功 | 证据 |
|---|---:|---|
| **Firefox about:preferences 搜索框** | **3/3** | Edit-only 候选 rect [316,149,604,32]；输入 `tracking` 命中 3–4 条 track 文本（Enhanced Tracking Protection 等），UIA 60→74、pd_after 3.75–3.83；清除+Esc 后 **pd_restore 0.00225/0.00227/0.00304 (<0.05)**、nav 标签集合不变 True、restore_uia_removed=0、restore_uia_added=1/1/2（动态残差样本 `Search with Google or enter address`、`Open context menu for Expedia`）→ 恢复判据通过 |
| **VS Code Save As 取消严格恢复** | **3/3** | 先在任务前做**基线 UIA 稳定化**（polls 10/9/8，base_stable=True，base 75 候选含异步 Chat/Copilot 面板）；命令面板 Save As 3/3 弹 #32770；Cancel clicked/selected_correct 3/3；对话框关闭 3/3；任务后稳定化；**uia_added=0/removed=0、pd_restore 0.00233/0.00226/0.00128、file_unchanged 3/3** → 严格恢复成功 |
| LibreOffice Impress | 0/3 | 保存 .odp 3/3（6436B）但 content 无 marker；`template_dialog=None`（枚举新窗口未发现 `选择模板` 模态框）→ 根因：模板对话框嵌在主窗 UIA 树（诊断 134 候选含 `关闭(C)`/`基于模板新建(B)`），enum_visible 不单列；按 §5（同一任务第 3 次失败）**放弃该任务族**，不再重复 |
- 结论：① 通用 live 闭环在新任务族上得到**真实 3/3 成功**：Firefox 设置搜索（输入→UIA/像素验证→清除视觉恢复）与 VS Code Save As 取消严格恢复（基线稳定化解决 Electron 异步树 → 严格 0/0 残差）；② 关键通用反馈发现：Electron 应用需任务前 UIA **基线稳定化**（等异步面板加载）才能做严格恢复判定；Firefox 视觉+导航恢复足以判定，UIA 动态元素如地址栏提示需容差记录；③ Impress 模板模态框属 UIA/模态弹窗自动化边界，记录并按 §5 放弃；④ 冻结 M220 7.7k ranker 候选选择正常（3/3/3）。
- 诚实边界：Firefox 恢复为视觉+导航+容差残差（非严格 UIA 0/0）；不宣称 screenshot-only 通用 GUI 已解或 10¹⁰。

## 2. 下一步（M706，0 训练；live 桌面评估 3 trials；预注册）
- **Notepad++ Replace 对话框闭环任务（新任务族，冻结 M220 ranker + 通用文件/UIA 反馈）**：启动 NPP `-multiInst -nosession` + scratch 文件（3 行含 2 处 `M706_OLD`）；Ctrl+H 打开替换对话框（UIA 52 控件）；粘贴 find=`M706_OLD`；Tab 到 replace 框粘贴 `M706_NEW`；M.click_text（冻结 ranker）点 `全部替换(All)` 按钮（或 UIA 候选匹配）；处理可能的替换计数提示框；**文件反馈**：读取磁盘文件验证 `M706_NEW` 出现 2 次且 `M706_OLD` 0 次；然后反向再替换（find=`M706_NEW`→replace=`M706_OLD`，Replace All）或 Ctrl+Z，验证文件恢复原内容（可逆闭环）；关闭自己 NPP 进程，清理临时文件；3 trials；判据 ≥2/3 成功且文件恢复 3/3。
- 若成功 → 非画布 live 任务族再 +1（编辑类文件反馈闭环），并考虑纳入可重复任务套件；若失败记录诊断。

## 3. 变更记录
| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-29 | v1.0 | M705：live 新应用任务第 3 次 **705-ok**（2/3 任务各 3/3：Firefox prefs 搜索 3/3 视觉恢复 pd 0.0023–0.0030/动态残差 1–2；VS Code Save As 取消严格恢复 3/3 uia 0/0 pd≤0.0023 基线稳定化 8–10 轮；Impress 模板模态框边界按 §5 放弃；241.9s 0 训练/0 采集；下一步 M706 Notepad++ Replace 可逆文件反馈闭环） |
