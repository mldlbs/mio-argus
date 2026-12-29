# M712 结果：VLC 菜单 工具→偏好设置→Cancel 严格恢复 **712-ok（3/3 成功，67.5s，0 训练/0 采集）**——`工具(S) Alt+S` clicked/selected_correct 3/3 → 弹出菜单项 `偏好设置(P) Ctrl+P` clicked/selected_correct 3/3 → 对话框 `简明偏好设置`（class Qt5QWindowIcon，88 UIA 候选）→ Cancel `关闭` selected 3/3 → closed 3/3 + **pd_restore 0.03278/0.03260/0.03249 (<0.05)、uia_added/removed=0/0**

> 日期：2026-12-29（M711：VLC 菜单弹出项实际为 `偏好设置(P) Ctrl+P` 未匹配；本步加入标签匹配后重跑；预注册 `M712_PREREG.md`；冻结 M220 7.7k ranker 加载 42.7s + 通用反馈）
> 成本：0 训练/0 采集；live 67.5s（每 trial 8.6/8.09/8.07s）；桌面 OK；仅自己 VLC 进程清理；只 Cancel 未改配置。

## 1. 结果（`experiments/computer_use/m712_vlc_menu_preferences.py` → `results/computer_use/m712_vlc_menu_preferences.json`）
| Trial | 菜单路径（M220） | 对话框 | Cancel（M220） | 严格恢复 | 秒 |
|---|---|---|---|---|---:|
| 1 | 工具(S) clicked=True selected=True → 偏好设置(P) Ctrl+P [284,261,250,23] clicked=True selected=True | `简明偏好设置` Qt5QWindowIcon，88 候选 | `关闭` [1634,316,47,30] selected=True | closed=True，pd 0.03278，uia 0/0，restored=True | 8.60 |
| 2 | 同上 | 同上 | 同上 | closed=True，pd 0.03260，uia 0/0，restored=True | 8.09 |
| 3 | 同上 | 同上 | 同上 | closed=True，pd 0.03249，uia 0/0，restored=True | 8.07 |
- 汇总：**3/3 成功**（errors 全 None；pd_restore 全 <0.05；uia 全 0/0）。
- 结论：冻结 M220 7,745 参数 ranker 完成 VLC **菜单驱动多步导航**（菜单栏→弹出菜单项→对话框→Cancel）3/3 并严格恢复（uia 0/0、pd≤0.0328）；与 M711 Notepad++ 菜单 Search→Replace 可逆 3/3 一起，菜单驱动多步 live 任务族全部验证（1/2→2/2 达标）。
- 诚实边界：pd_restore 0.032 高于 M708 键盘路径 0.001–0.002（可能菜单高亮/窗口动画残差），但仍 <0.05 且 UIA 0/0；不宣称 10¹⁰。

## 2. 下一步（M713，0 训练；live 桌面；预注册）
- **非画布 live 闭环任务套件 v2（7 任务×3 trials 统一 scorecard，包含键盘与菜单两条入口）**：合并套件 v1 5 任务（NPP Replace All 可逆；VLC Preferences 取消；Firefox prefs 搜索；Firefox addons 搜索；VS Code Save As 严格恢复）+ 菜单驱动 2 任务（NPP 菜单 Search→Replace 可逆；VLC 菜单 工具→偏好设置→Cancel 严格恢复），全部冻结 M220 7.7k ranker + 通用反馈；判据 `713-ok` = ≥6/7 任务 ≥2/3 成功且恢复核对通过；0 训练/0 采集；清理所有临时进程/profile/scratch。

## 3. 变更记录
| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-29 | v1.0 | M712：VLC 菜单 工具→偏好设置→Cancel 严格恢复 **712-ok 3/3**（菜单/弹出项/对话框/Cancel 均 M220 selected 3/3，closed 3/3，pd_restore 0.0328/0.0326/0.0325，uia 0/0；67.5s 0 训练/0 采集；下一步 M713 七任务 live 套件 v2） |
