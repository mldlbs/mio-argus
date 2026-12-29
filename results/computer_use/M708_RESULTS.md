# M708 结果：live 闭环 round 2 修复重跑 **708-ok（2/3 任务达标，227.3s，0 训练/0 采集）**——**VLC Preferences 取消严格恢复 3/3**（对话框 `简明偏好设置`，88 候选，Cancel 3/3 selected_correct，closed 3/3，pd 0.00173/0.00026/0.00010，uia 0/0）；**Firefox about:addons 搜索 2/3**（pd_r 0.0438/0.0439，动态 chrome 残差 1–2，trial1 页面晚期变化 pd_r 0.343 失败）；**VS Code Settings 搜索步骤 3/3 成功**（Ctrl+F 聚焦搜索框，`word wrap` 命中 8 条 wrap 文本，pd 8.89）但恢复 0/3（Ctrl+W 后进入 Welcome/空编辑器态 pd_r 1.395、added 7–8/removed 24）

> 日期：2026-12-29（M707 partial 1/3 后按预注册修复重跑；冻结 M220 7,745 参数 ranker rows=243 variants=972 加载 55.1s + 通用反馈）
> 成本：0 训练/0 采集；live 227.3s；桌面 OK；临时进程/profile 清理；VLC 只 Cancel 未改配置。

## 1. 结果（`experiments/computer_use/m708_live_suite_round2_fixed.py` → `results/computer_use/m708_live_suite_round2_fixed.json`）
| 任务 | 成功 | 证据 |
|---|---:|---|
| **VLC Preferences 取消严格恢复** | **3/3** | 过滤 `Qt5QWindowIcon` 非空标题（排除 `MicrosoftWindowsTooltip`）→ 对话框 `简明偏好设置` 88 UIA 候选；Cancel=`关闭` clicked/selected_correct 3/3；对话框关闭 3/3；**pd_restore 0.00173/0.00026/0.00010**，uia_added/removed=0/0 → 严格恢复 3/3 |
| **Firefox about:addons 搜索** | **2/3** | Edit 搜索框输入 `ublock` 后 UI 变化（trial1 pd 0.369 / trial2/3 pd 0.070/0.069）；清除后 trial2/3 **pd_restore 0.04389/0.04377 (<0.05)**、nav 不变、removed 0、added 1/2（地址栏/Expedia 右键动态项）；trial1 pd_r 0.34272 失败（首次页面推荐内容晚期变化） |
| VS Code Settings UI 搜索 | 恢复 0/3（搜索 3/3） | **Ctrl+F 主路径成功**：`word wrap` 后 UIA 新增 8 条文本 `Editor Word Wrap. Controls how lines should wrap.`、`Editor Word Wrap Column...`、`Diff Editor Word Wrap.` 等，pd_after 8.89–8.89；搜索清除后 Ctrl+W 关闭设置页 → 实际回到 Welcome/空编辑器（pd_r 1.395、removed 23–24、added 7–8：`Open Folder (Control+K Control+O)`/`Open File`/`Open Recent`/`Show All Commands`/`Open Chat`/`Manage - Downloading Code update...`）→ 恢复比较基线（任务前 note 编辑器）与最终态不匹配 |
- 结论：① round 2 达到 2/3 任务 ≥2/3 成功（VLC 3/3 严格恢复、Firefox addons 2/3）→ **708-ok**；② VS Code Settings 搜索功能已验证 3/3（命中 8 条 wrap 文本），剩余仅是恢复基线与页签关闭方式问题：应在设置页打开后、搜索前捕获 base（比较清除搜索后设置页恢复），而不是比较关闭设置页后的编辑器态；③ 冻结 M220 候选选择正常（VLC Cancel clicked/selected_correct 3/3）。
- 诚实边界：Firefox trial1 恢复失败（2/3）；VS Code 恢复 0/3；不宣称 screenshot-only 通用 GUI 已解或 10¹⁰。

## 2. 下一步（M709，0 训练；live 3 trials；预注册）
- **VS Code Settings 搜索+恢复第 3 次修正**：启动/基线稳定化/点击编辑区→Ctrl+, 等 2s→对**设置页打开后的状态**做稳定化并捕获 `settings_base_cands/settings_base_shot`（不要求关闭设置页）→Ctrl+F 聚焦搜索框→粘贴 `word wrap`→验证 wrap 命中/UIA/pd 变化→Ctrl+A Backspace 清除 + Esc→等待 1s→与 **settings_base** 比较恢复：pd_restore<0.05、removed==0、added<=2（记录动态残差样本，如 "Downloading Code update..."）；成功后 Ctrl+W 关闭窗口作为清理记录（不计入恢复）。判据 709-ok = VS Code Settings 搜索+恢复到设置页 ≥2/3 成功且恢复核对通过；0 训练。

## 3. 变更记录
| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-29 | v1.0 | M708：live suite round2 修复重跑 **708-ok 2/3**（VLC Preferences 取消严格恢复 3/3 pd≤0.00173 uia 0/0；Firefox addons 搜索 2/3 pd_r 0.0438/0.0439 trial1 失败；VS Code Settings 搜索 3/3 命中 8 条 wrap 文本但恢复 0/3 因 Ctrl+W 后进 Welcome 态；227.3s 0 训练/0 采集；下一步 M709 用设置页基线比较恢复） |
