# M712 预注册（VLC 菜单 工具→偏好设置(P) Ctrl+P→Cancel 严格恢复——修正中文标签匹配；冻结 M220 7.7k ranker + 通用反馈；0 训练；3 trials）

> 日期：2026-12-29（M711：VLC `工具(S) Alt+S` 3/3 clicked、弹出菜单 10 项已捕获，唯首选项标签为 `偏好设置(P) Ctrl+P` 未匹配；本步修正）
> - `experiments/computer_use/m712_vlc_menu_preferences.py`（0 训练；桌面探测失败 abort；冻结 M220 7.7k ranker + 通用反馈；仅自己 VLC 进程清理；只 Cancel 不改配置）：
>   1. 启动 `vlc.exe --no-video --no-playlist-autostart`→聚焦/等 1s→主窗 base UIA/截图。
>   2. 主窗 UIA 找 `工具(S) Alt+S`/Tools MenuItem → M.click_text 点击（回退 rect）→枚举新弹出窗口（class 含 Qt5QWindowPopup，按 hwnd 去重）捕获 UIA 候选。
>   3. popup 候选匹配菜单项文本含 `偏好设置`/`首选项`/`Preferences`（MenuItem）→M.click_text 点击 → 等待 ≤6s 对话框 class Qt5QWindowIcon != main、可见、标题非空（排除 tooltip）。
>   4. 捕获对话框 UIA（~88）→M.click_text 冻结 ranker 点 `取消(C) Alt+C`/`取消(C)`/`取消`/`Cancel`/`关闭`/`Close`（Button；失败回退 rect）→验证对话框关闭 + 主窗 pd_restore<0.05、uia removed==0、added<=2（记录残差样本）；success = clicked/selected_correct 且 restored。
>   5. 输出 `results/computer_use/m712_vlc_menu_preferences.json` + MD；判定 `712-ok` = ≥2/3 成功且严格恢复；0 训练/0 采集；不宣称 10¹⁰。

## 1. 边界
- 仅 live 评估（0 训练/0 采集）；仅自己进程；VLC 只 Cancel 不改配置；不触碰 explorer/GIMP/QGIS。

## 2. 判定
- **712-ok**：≥2/3 成功+严格恢复 + JSON/MD + check_status_numbers；**partial**：不足/桌面不可用。
