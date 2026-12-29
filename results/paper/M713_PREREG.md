# M713 预注册（非画布通用 GUI live 闭环任务套件 v2：7 任务×3 trials 统一 scorecard，键盘+菜单入口；冻结 M220 7.7k ranker + 通用反馈；0 训练；桌面 live）

> 日期：2026-12-29（M710 套件 v1 5/5 任务 14/15；M711/M712 菜单驱动 2/2 任务 3/3；本步合并为统一套件 v2 可复现 scorecard）
> - `experiments/computer_use/m713_noncanvas_live_suite_v2.py`（0 训练；桌面探测失败 abort；冻结 M220 7.7k ranker + 通用 UIA/像素/文件/窗口反馈；复用已验证函数；仅自己进程/temp profile/scratch 清理；VLC 只 Cancel 不改配置）：
>   1. **Notepad++ Replace All 键盘入口**（`m706.live_npp`，3 trials）：可逆替换磁盘 NEW=2/OLD=0 且反向 equals_original。
>   2. **Notepad++ 菜单 Search→Replace 入口**（`m711.live_npp_menu`，3 trials）：菜单驱动可逆替换+磁盘恢复。
>   3. **VLC Preferences 键盘 Ctrl+P 取消**（`m708.live_vlc_prefs_cancel`，3 trials）：对话框严格恢复（closed + pd<0.05 + uia 0/0）。
>   4. **VLC 菜单 工具→偏好设置(P) Ctrl+P 取消**（`m712.live_vlc_menu_fixed`，3 trials）：菜单驱动对话框严格恢复。
>   5. **Firefox about:preferences 搜索恢复**（`m705.live_firefox_prefs`，3 trials）：Edit-only tracking 搜索→清除恢复（pd<0.05、nav 不变、removed 0、added≤2 记录）。
>   6. **Firefox about:addons 搜索恢复**（`m708.live_firefox_addons`，3 trials）：Edit-only ublock 搜索→清除恢复（pd<0.05、removed 0、nav 不变、added≤6 记录）。
>   7. **VS Code Save As 取消严格恢复**（`m705.live_vscode_strict`，3 trials）：基线稳定化→命令面板 Save As→Cancel→uia 0/0 + pd<0.05 + 文件未变。
>   8. 输出统一 scorecard `results/computer_use/m713_noncanvas_live_suite_v2.json`（每任务 success/3、restore 核对、错误、耗时；模型加载耗时；清理核对）+ MD；判据 `713-ok` = ≥6/7 任务 ≥2/3 成功且恢复核对通过；0 训练/0 采集；不宣称 10¹⁰。

## 1. 边界
- 仅 live 评估（0 训练/0 采集）；仅自己启动进程/临时 profile/scratch；VLC 只 Cancel 不改配置；不 kill explorer.exe；GIMP/QGIS 不触碰。

## 2. 判定
- **713-ok**：≥6/7 任务 ≥2/3 成功+恢复 + JSON/MD + check_status_numbers；**partial**：不足/桌面不可用。
