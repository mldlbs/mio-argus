# M709 预注册（VS Code Settings 搜索+恢复第 3 次修正：以设置页打开后稳定状态为恢复基线；冻结 M220 7.7k ranker + 通用反馈；0 训练；3 trials）

> 日期：2026-12-29（M708：VS Code Settings 搜索 Ctrl+F 3/3 成功（8 条 wrap 命中）但清除后按 Ctrl+W 进 Welcome 态导致恢复 0/3；本步改为设置页基线恢复，不再关闭设置页做恢复判定）
> - `experiments/computer_use/m709_vscode_settings_restore.py`（0 训练；桌面探测失败 abort；冻结 M220 7.7k ranker + 通用 UIA/像素反馈；仅自己 vscode 进程/temp profile 清理）：
>   1. 启动 vscode temp user-data-dir + scratch note → 聚焦/最大化 → 客户区相对点击编辑区 → Ctrl+, 等 2s 打开设置页。
>   2. **设置页基线**：对设置页 UIA 完整 (text,rect) 集合做稳定化（连续 3 次相同或最多 20 轮×0.8s），捕获 `settings_base_cands / settings_base_shot / settings_base_keys`（不要求关闭设置页）。
>   3. Ctrl+F 聚焦设置搜索框 → 粘贴 `word wrap` → 等 1.8s → 捕获 after：验证 wrap 命中（Editor Word Wrap... 等）/UIA 变化/pd_after>0.01；清除 Ctrl+A Backspace → 等 1.0s → 稳定化残差（相对 settings_base，最多 12 轮×0.8s）→ 捕获 restored：恢复判据 `pd_restore<0.05` 且 `removed==0` 且 `added<=2`（记录残差样本如 Downloading Code update...）；success = typed_effect 且 restored（如设置页未打开则记录 error）。
>   4. 结束清理：关闭自己 vscode 进程树/temp profile；输出 JSON/MD；判定 `709-ok` = ≥2/3 trial 成功且恢复核对通过；否则 partial；0 训练/0 采集；不宣称 10¹⁰。

## 1. 边界
- 仅 live 评估（0 训练/0 采集）；仅自己进程/temp profile；不触碰 explorer/GIMP/QGIS。

## 2. 判定
- **709-ok**：≥2/3 成功+恢复 + JSON/MD + check_status_numbers；**partial**：不足/桌面不可用。
