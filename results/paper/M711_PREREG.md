# M711 预注册（菜单驱动多步 live 任务：Notepad++ 菜单 Search→Replace 可逆替换 / VLC 菜单 工具→首选项→Cancel 严格恢复；冻结 M220 7.7k ranker + 通用反馈；0 训练；3 trials/任务）

> 日期：2026-12-29（M710 套件 v1 5/5 任务 14/15 via 固定快捷键/输入；本步测试冻结 M220 ranker 菜单候选导航与多步菜单→对话框→恢复）
> - `experiments/computer_use/m711_menu_driven_live_tasks.py`（0 训练；桌面探测失败 abort；冻结 M220 ranker + 通用 UIA/像素/文件反馈；仅自己进程/temp profile/scratch 清理；VLC 只 Cancel 不改配置）：
>   1. **Notepad++ 菜单路径**（3 trials）：scratch 文件 3 行含 2 处 `M711_OLD`；`notepad++.exe -multiInst -nosession <file>`；聚焦后捕获主窗 UIA 候选找 `Search` MenuItem，M.click_text（冻结 ranker）点击（失败回退 rect 点击）→等待 0.6s 捕获弹出菜单候选找 `Replace`/`Replace...`/`替换` MenuItem→点击→等待 #32770 Replace 对话框→按 M706 按钮几何定位输入框粘贴 `M711_OLD`/`M711_NEW`→M.click_text 点 `Replace All`→Esc 关闭→Ctrl+S→磁盘验证 NEW=2/OLD=0→再次菜单 Search→Replace 反向替换 `M711_NEW`→`M711_OLD`→Ctrl+S→磁盘 equals_original；记录菜单候选文本/点击步骤。
>   2. **VLC 菜单路径**（3 trials）：启动 `vlc --no-video --no-playlist-autostart`；聚焦捕获主窗 UIA；找 `工具(S) Alt+S`/Tools MenuItem，M.click_text 点击→枚举新弹出菜单窗口（Qt5QWindowPopup* 或 proc pid 新窗口）捕获 UIA 候选找 `首选项`/`Preferences` MenuItem→M.click_text 点击→等待对话框（class Qt5QWindowIcon 标题非空）→捕获 UIA（~88）→M.click_text 点 `取消(C) Alt+C`/`取消`/`Cancel`/`关闭`→验证对话框关闭 + 主窗 pd<0.05、removed==0、added<=2（记录残差样本）。
>   3. 判定 `711-ok` = 2/2 任务均 ≥2/3 成功且恢复核对通过；否则 partial 并记录诊断；0 训练/0 采集；不宣称 10¹⁰。

## 1. 边界
- 仅 live 评估（0 训练/0 采集）；仅自己启动进程/临时 profile/scratch；VLC 只 Cancel；不 kill explorer.exe；GIMP/QGIS 不触碰。

## 2. 判定
- **711-ok**：2/2 任务 ≥2/3 成功+恢复 + JSON/MD + check_status_numbers；**partial**：不足/桌面不可用。
