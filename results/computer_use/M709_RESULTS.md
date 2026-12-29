# M709 结果：VS Code Settings 搜索+恢复第 3 次修正 **partial（0/3 恢复成功，172.3s，0 训练/0 采集）**——搜索步骤 3/3 成功（Ctrl+F `word wrap` 命中 10 条 wrap 文本，pd 2.09），但清除后与设置页基线比较：pd_restore 0.4006/0.4002/0.4014、added 12/removed 10（设置列表虚拟化/滚动位置差异：`Exclude files matching **/.git` 等 files.exclude 项与 `Editor Word Wrap...` 项重新渲染）→ 同一任务第 3 次失败，按 §5 **放弃 VS Code Settings 搜索恢复任务族**

> 日期：2026-12-29（M708 以设置页打开后基线比较修复尝试；预注册 `M709_PREREG.md`；冻结 M220 7.7k ranker rows=243 variants=972 加载 55.9s）
> 成本：0 训练/0 采集；live 172.3s；桌面 OK；临时进程/profile 清理。

## 1. 结果（`experiments/computer_use/m709_vscode_settings_restore.py` → `results/computer_use/m709_vscode_settings_restore.json`）
| Trial | 设置页基线候选 | word wrap 命中 | pd_after | pd_restore | added/removed | 成功 |
|---|---:|---:|---:|---:|---:|---|
| 1 | 118 | 10 | 2.09025 | 0.40064 | 12 / 10 | False |
| 2 | 118 | 10 | 2.09266 | 0.40016 | 12 / 10 | False |
| 3 | 118 | 10 | 2.09006 | 0.40139 | 12 / 10 | False |
- 搜索效果：清除后 UIA 残差样本显示设置列表重新渲染（`Exclude files matching **/.git`、`**/.DS_Store`、`**/.hg`、`Chat ... Agent Max Requests.`、`Editor Word Wrap. Language-specific default values exist...` 等）——Ctrl+A Backspace 已清除搜索框文本，但页面停留在搜索后的滚动/虚拟化布局，与基线不同；`pd_restore 0.40` 远超 0.05 阈值。
- 结论：VS Code Settings 搜索功能 3/3 成功（10 条 wrap 命中，pd 2.09）；恢复判定因页面虚拟化/滚动状态差异失败 3/3（M707/M708/M709 连续 3 次）→ 按 §5 **放弃该任务族**，不再重复；已有 round-2 成功任务为 VLC Preferences 取消严格恢复 3/3（M708）与 Firefox about:addons 搜索 2/3（M708）。
- 诚实边界：partial；不改 M708 已得结论；不宣称 screenshot-only 通用 GUI 已解或 10¹⁰。

## 2. 下一步（M710，0 训练；live 桌面评估；预注册）
- **非画布通用 GUI live 闭环任务套件 v1（consolidate + 可复现 scorecard）**：把已验证成功的 5 个冻结 M220 7.7k ranker + 通用反馈任务族统一跑一遍（每任务 3 trials，单次 live 会话）：
  1. Notepad++ Replace All 可逆（scratch 2×M706_OLD→替换→磁盘 NEW=2/OLD=0→反向恢复逐字节；复用 M706 live_npp）；
  2. VLC Preferences 取消严格恢复（Ctrl+P→`简明偏好设置`→M220 Cancel→closed+pd<0.05+uia 0/0；复用 M708 live_vlc_prefs_cancel）；
  3. Firefox about:preferences 搜索恢复（Edit-only `tracking`→track 命中→清除 pd<0.05+nav 不变+动态残差≤2 记录；复用 M705 live_firefox_prefs）；
  4. Firefox about:addons 搜索恢复（Edit-only `ublock`→UI 变化→清除 pd<0.05+removed 0+nav 不变+动态 chrome 残差≤6 记录；复用 M708 live_firefox_addons）；
  5. VS Code Save As 取消严格恢复（基线 UIA 稳定化→命令面板 Save As→M220 Cancel→uia 0/0+pd<0.05+文件未变；复用 M705 live_vscode_strict）。
  - 输出统一 scorecard `m710_noncanvas_live_suite.json`（每任务 success/3、restore 核对、耗时、总成功数）+ MD；判据 `710-ok` = ≥4/5 任务 ≥2/3 成功且恢复核对通过；0 训练/0 采集；清理所有临时进程/profile/scratch。

## 3. 变更记录
| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-29 | v1.0 | M709：VS Code Settings 搜索+恢复第 3 次 **partial 0/3**（搜索 3/3 命中 10 条 wrap 文本 pd 2.09；清除后设置列表虚拟化/滚动差异 pd_r 0.40、added 12/removed 10；第 3 次失败按 §5 放弃该任务族；172.3s 0 训练/0 采集；下一步 M710 五任务 live 套件 v1） |
