# M710 预注册（非画布通用 GUI live 闭环任务套件 v1：5 任务×3 trials 统一 scorecard；冻结 M220 7.7k ranker + 通用反馈；0 训练；桌面 live）

> 日期：2026-12-29（M705/M706/M708 已分别验证 5 个 live 任务族；M709 放弃 VS Code Settings；本步统一跑一遍可复现总套件）
> - `experiments/computer_use/m710_noncanvas_live_suite_v1.py`（0 训练；桌面探测失败 abort；冻结 M220 7.7k ranker + 通用 UIA/像素/文件/窗口反馈；复用已验证函数；仅自己进程/temp profile/scratch 清理）：
>   1. **Notepad++ Replace All 可逆**（`m706.live_npp`，3 trials）：scratch 2×M706_OLD→Replace All→磁盘 NEW=2/OLD=0→反向替换→磁盘逐字节恢复。
>   2. **VLC Preferences 取消严格恢复**（`m708.live_vlc_prefs_cancel`，3 trials）：过滤 Qt5QWindowIcon 非空标题→`简明偏好设置`→M220 Cancel→closed + pd<0.05 + uia 0/0。
>   3. **Firefox about:preferences 搜索恢复**（`m705.live_firefox_prefs`，3 trials）：Edit-only `tracking`→命中/UI 变化→清除 pd_restore<0.05、nav 不变、removed 0、added≤2 记录动态残差。
>   4. **Firefox about:addons 搜索恢复**（`m708.live_firefox_addons`，3 trials）：Edit-only `ublock`→UI 变化→清除 pd_restore<0.05、removed 0、nav 不变、added≤6 记录动态 chrome 残差。
>   5. **VS Code Save As 取消严格恢复**（`m705.live_vscode_strict`，3 trials）：基线 UIA 稳定化→命令面板 Save As→#32770→M220 Cancel→任务后稳定化→uia 0/0 + pd<0.05 + 文件未变。
>   6. 输出统一 scorecard `results/computer_use/m710_noncanvas_live_suite.json`（每任务 success/3、restore 核对、错误、耗时；总达标任务数；模型加载耗时；清理核对）+ MD；判据 `710-ok` = ≥4/5 任务 ≥2/3 成功且恢复核对通过；0 训练/0 采集；不宣称 10¹⁰。

## 1. 边界
- 仅 live 评估（0 训练/0 采集）；仅自己启动进程/临时 profile/scratch；VLC 只 Cancel 不改配置；不 kill explorer.exe；GIMP/QGIS 不触碰。

## 2. 判定
- **710-ok**：≥4/5 任务 ≥2/3 成功+恢复 + JSON/MD + check_status_numbers；**partial**：不足/桌面不可用。
