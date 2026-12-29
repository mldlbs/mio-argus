# M707 预注册（live 闭环任务族 round 2：VS Code Settings 搜索 / Firefox about:addons 搜索 / VLC Preferences 取消严格恢复；冻结 M220 7.7k ranker + 通用反馈；0 训练；3 trials/任务）

> 日期：2026-12-29（M705 2/3 + M706 3/3 新 live 任务成功后继续扩展 app/页面任务族）
> - `experiments/computer_use/m707_live_suite_round2.py`（0 训练；桌面探测失败 abort；冻结 M220 ranker + 通用 UIA/像素/窗口反馈；仅自己进程/temp profile 清理；VLC 不改用户配置、只 Cancel）：
>   1. **VS Code Settings UI 搜索**：临时 user-data-dir + scratch note 启动→聚焦/客户区相对点击编辑区→**基线 UIA 稳定化**（完整集合连续 3 次相同，≤20 轮×0.8s）→base/base_shot→Ctrl+, 打开设置页→UIA 直接枚举 Edit 控件（含空文本，`win.descendants(control_type='Edit')`，宽>180/顶部）定位搜索框→M.click_text([cand]) 或直接点击→粘贴 `word wrap`→验证 UIA 变化/含 wrap 或自动换行文本/像素变化→Ctrl+A Backspace 清除→Ctrl+W 关闭设置页→稳定化→恢复判据 pd<0.05、removed==0、added<=2（记录残差样本）。
>   2. **Firefox about:addons 搜索**：临时 profile（同 M696 user.js）启动 `about:addons`；聚焦/等 3s；base/base_shot；Edit 控件（含空文本）定位搜索框→点击→粘贴 `ublock`→验证 UI 响应（新增文本/含 ublock 或 no results/未找到，或像素变化）→清除+Esc→等 1s→恢复判据 pd<0.05、removed==0、导航 TabItem 集合不变、added<=2（记录残差）。
>   3. **VLC Preferences 取消严格恢复**：启动 `vlc.exe --no-video --no-playlist-autostart`（不修改用户配置；只 Cancel）；聚焦/等 1s；base/base_shot；Ctrl+P 等首选项对话框（新窗口）→捕获对话框 UIA 候选（~87）→M.click_text 冻结 ranker 点 `取消/Cancel`（失败直接点击 rect）→等 1s→验证对话框关闭 + 主窗 UIA/像素恢复（pd<0.05、removed==0、added<=2 记录样本）。
>   4. 判定 `707-ok` = ≥2/3 任务 ≥2/3 成功且恢复核对通过；0 训练/0 采集；不宣称 10¹⁰。

## 1. 边界
- 仅 live 评估（0 训练/0 采集）；仅自己启动进程/临时 profile；VLC 只 Cancel 不改配置；不 kill explorer.exe；GIMP/QGIS 不触碰。

## 2. 判定
- **707-ok**：≥2/3 任务 ≥2/3 成功+恢复 + JSON/MD + check_status_numbers；**partial**：不足/桌面不可用。
