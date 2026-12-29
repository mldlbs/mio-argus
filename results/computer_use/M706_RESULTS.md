# M706 结果：Notepad++ Replace All 可逆文件反馈闭环 live 任务 **706-ok（3/3 成功，89.8s，0 训练/0 采集）**——Replace 对话框（#32770, 33 UIA 候选）几何定位输入框 + 冻结 M220 7.7k ranker 点 `Replace All`（双向 clicked/selected_correct 3/3）；正向磁盘验证 **M706_NEW=2 / M706_OLD=0**（3/3）；反向替换后磁盘内容与原文逐字节一致（3/3）

> 日期：2026-12-29（M705 2/3 live 任务 3/3 成功后扩展编辑类文件反馈闭环；预注册 `M706_PREREG.md`；冻结 M220 7,745 参数 ranker rows=243 variants=972 加载 41.6s + 通用 UIA/文件反馈）
> 成本：0 训练/0 采集；live 89.8s（每 trial ~16s）；桌面探测 OK；仅自己 NPP 进程/scratch 文件清理（scratch 已删除）。

## 1. 结果（`experiments/computer_use/m706_notepadpp_replace_closedloop.py` → `results/computer_use/m706_notepadpp_replace_closedloop.json`）
| Trial | 正向（对话框+Click） | 磁盘正向 | 反向（对话框+Click） | 磁盘恢复 | 秒 |
|---|---|---|---|---|---:|
| 1 | Replace #32770，33 候选，Replace All [1419,660,137,23]；clicked/selected_correct=True | NEW=2, OLD=0, len 54 | 同对话框，clicked/selected_correct=True | OLD=2, NEW=0, **equals_original=True** | 16.12 |
| 2 | 同上 | NEW=2, OLD=0, len 54 | 同上 | **equals_original=True** | 16.01 |
| 3 | 同上 | NEW=2, OLD=0, len 54 | 同上 | **equals_original=True** | 16.03 |
- 汇总：**3/3 成功**（forward_ok 3/3、restore_ok 3/3、errors 全 None）；无消息框；正文/替换输入框通过对话框按钮几何推算点击（x=Replace All.x−230，y=Find Next/Replace 行中心）；`Ctrl+S` 后读磁盘验证。
- 结论：新增**编辑类文件反馈可逆闭环** live 任务族 3/3 成功：冻结 7.7k UIA 排序器在对话框按钮选择上 3/3 双向正确，通用文件反馈闭环（替换→保存→磁盘验证→反向替换→逐字节恢复）成立；与 M705（Firefox 设置搜索 3/3、VS Code Save As 严格恢复 3/3）一起构成 3 个新 live 任务族真实成功证据。
- 诚实边界：输入框坐标由按钮几何推算（非纯 UIA Edit 识别）；不宣称 screenshot-only 通用 GUI 已解或 10¹⁰。

## 2. 下一步（M707，0 训练；live 桌面 3 trials/任务；预注册）
- **live 闭环任务族扩展 round 2（三应用/新页面动作 + 通用反馈）**：
  1. **VS Code Settings UI 搜索**：Ctrl+, 打开设置页（UIA 114 控件）；Edit-only 定位设置搜索框（宽>180 顶部 Edit），输入 `word wrap`，验证 UIA 新增/含 wrap 结果文本与像素变化；清除/Esc；恢复判据视觉 pd<0.05 + 导航/基线稳定化后 UIA 残差记录。
  2. **Firefox about:addons 搜索**：临时 profile 启动 about:addons（UIA 71 控件）；定位搜索框（Edit），输入 `ublock`（或 `adblock`），验证结果文本/像素变化（无网离线可能显示"未找到"也算 UI 响应）；清除恢复。
  3. **VLC Preferences 对话框取消严格恢复**：启动 VLC 临时（不改用户配置，直接 Cancel 不 Apply）；Ctrl+P 打开首选项（UIA 87 控件），M.click_text（冻结 M220 ranker）点 `取消/Cancel` 按钮；验证对话框关闭、UIA/pixel 严格恢复（pd<0.05, uia_added/removed=0 或记录残差）。
- 判据 `707-ok` = ≥2/3 任务 ≥2/3 成功且恢复核对通过；0 训练；仅自己进程/temp profile 清理；不触碰 explorer/GIMP/QGIS。

## 3. 变更记录
| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-29 | v1.0 | M706：Notepad++ Replace All 可逆闭环 **706-ok 3/3**（对话框 #32770/33 候选，M220 Replace All 双向 selected_correct 3/3；磁盘正向 NEW=2/OLD=0 3/3、反向 equals_original 3/3；89.8s 0 训练/0 采集；下一步 M707 VS Code Settings 搜索 / Firefox about:addons 搜索 / VLC Preferences 取消严格恢复） |
