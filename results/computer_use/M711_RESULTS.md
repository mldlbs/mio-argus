# M711 结果：菜单驱动多步 live 任务 **partial（1/2 任务达标，121.8s，0 训练/0 采集）**——**Notepad++ 菜单 Search→Replace... 可逆替换 3/3**（菜单弹出候选 `Replace...\tCtrl+H`，M220 菜单点击/Replace All selected_correct 3/3，磁盘正向 NEW=2/OLD=0、反向 equals_original 3/3，每 trial 20.72–20.74s）；**VLC 菜单 工具→偏好设置 0/3**：菜单栏 `工具(S) Alt+S` clicked/selected_correct 3/3 且弹出菜单已捕获（`Qt5QWindowPopupDropShadowSaveBits`，10 项），但首选项菜单项实际文本是 **`偏好设置(P) Ctrl+P`** 而非 `首选项`/`Preferences` 导致匹配失败

> 日期：2026-12-29（M710 套件 v1 5/5 后测试菜单驱动任务；预注册 `M711_PREREG.md`；冻结 M220 7.7k ranker rows=243 variants=972 加载 43.3s + 通用反馈）
> 成本：0 训练/0 采集；live 121.8s；桌面 OK；临时进程/profile/scratch 清理。

## 1. 结果（`experiments/computer_use/m711_menu_driven_live_tasks.py` → `results/computer_use/m711_menu_driven_live_tasks.json`）
| 任务 | 成功 | 证据/诊断 |
|---|---:|---|
| **Notepad++ 菜单 Search→Replace 可逆** | **3/3** | 主窗 UIA 找 `Search` MenuItem → M220 点击 → 弹出菜单候选 `Replace...\tCtrl+H` → 点击 → #32770 Replace 对话框（按钮几何输入 `M711_OLD`→`M711_NEW`）→ Replace All → Esc → Ctrl+S；**磁盘 NEW=2/OLD=0 3/3**；再次菜单 Search→Replace 反向替换 → 磁盘 **equals_original 3/3**（len 54）；trial 20.72/20.74/20.73s |
| VLC 菜单 工具→首选项→Cancel | 0/3 | 主窗 `工具(S) Alt+S` clicked/selected_correct 3/3；弹出菜单窗口 class `Qt5QWindowPopupDropShadowSaveBits` 10 项全部捕获：`效果及滤镜(E) Ctrl+E`、`轨道同步(T) Alt+T`、`媒体信息(I) Ctrl+I`、`编解码器信息(C) Ctrl+J`、`VLM 配置(V) Ctrl+Shift+W`、`节目指南`、`消息(M) Ctrl+M`、`插件及扩展(G) Alt+G`、`自定义界面(Z)... Alt+Z`、**`偏好设置(P) Ctrl+P`**；因代码只查 `首选项`/`Preferences` 未匹配 `偏好设置` → `preferences_menu_item_not_found`（非能力边界，纯标签匹配遗漏） |
- 结论：冻结 M220 7.7k ranker 菜单候选导航在 Notepad++ 上 3/3 成功（菜单点击 + 对话框 + 可逆文件反馈完整闭环）；VLC 菜单弹出项正确暴露、唯一问题是中文本地化标签 `偏好设置(P)` 未在匹配词表里（把 `偏好设置` 加入匹配即可）。
- 诚实边界：partial 1/2；不宣称 10¹⁰。

## 2. 下一步（M712，0 训练；live 3 trials；预注册）
- **VLC 菜单 工具→偏好设置(P) Ctrl+P→Cancel 严格恢复（修正标签匹配）**：同 M711 流程但 popup 候选匹配标签扩展为 `偏好设置(P) Ctrl+P`/`偏好设置`/`首选项`/`Preferences`（MenuItem）→M220 点击→等待对话框 class Qt5QWindowIcon 标题非空（排除 tooltip）→捕获 UIA（~88）→M.click_text 点 `取消(C) Alt+C`/`取消`/`Cancel`/`关闭`→验证对话框关闭 + 主窗 pd<0.05、removed==0、added<=2（记录残差）；3 trials；判据 `712-ok` = ≥2/3 成功且严格恢复；0 训练/0 采集。

## 3. 变更记录
| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-29 | v1.0 | M711：菜单驱动多步 live **partial 1/2**（NPP 菜单 Search→Replace 可逆 3/3 磁盘 NEW=2/OLD=0 且 equals_original；VLC 菜 单 工具→偏好设置 0/3 因标签实际为 `偏好设置(P) Ctrl+P` 未匹配；121.8s 0 训练/0 采集；下一步 M712 修正标签） |
