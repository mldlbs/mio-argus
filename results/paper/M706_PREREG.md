# M706 预注册（Notepad++ Replace All 可逆文件反馈闭环 live 任务；冻结 M220 7.7k UIA ranker + 通用文件/UIA 反馈；0 训练；3 trials）

> 日期：2026-12-29（M705 2/3 live 新任务 3/3 成功；本步新增编辑类文件反馈闭环任务族：正反向 Replace All + 磁盘验证可逆恢复）
> - `experiments/computer_use/m706_notepadpp_replace_closedloop.py`（0 训练；桌面探测失败 abort；冻结 M220 ranker + 通用反馈；仅自己 NPP 进程/temp scratch 清理）：
>   1. 每 trial 写 scratch 文件 `m706_t{trial}.txt` 原文 3 行含 2 处 `M706_OLD`；`notepad++.exe -multiInst -nosession <file>` 启动；等待 class `Notepad++` 窗口→聚焦/最大化。
>   2. **正向**：Ctrl+H → 等待新对话框窗口（`M.hwnds_for(proc.pid)` exclude main，超时 4s）→ 捕获对话框 UIA 候选，找 `Replace All`/`Replace`/`Find Next` 按钮；按按钮几何推算两行输入框中心（x = Replace All.x−220，y 分别取 Find Next/Replace 按钮行中心），点击第一行粘贴 `M706_OLD`、第二行粘贴 `M706_NEW`；`M.click_text`（冻结 M220 ranker）点击 `Replace All` 按钮；处理可能的新消息框（Enter/OK）；Esc 关闭替换框；主窗 Ctrl+S 保存；**读取磁盘文件验证** `M706_NEW` 次数=2 且 `M706_OLD` 次数=0。
>   3. **反向（可逆恢复）**：再次 Ctrl+H → 同样方式输入 find=`M706_NEW`、replace=`M706_OLD` → M.click_text 点 `Replace All` → 消息框处理 → Esc → Ctrl+S → 读取磁盘文件验证内容与 trial 原文逐字节一致。
>   4. 记录每 trial：dialog hwnd/title/候选数、按钮 rect/文本、M220 clicked/selected_correct、消息框、前向文件验证、反向恢复、trial 秒；关闭自己 NPP 进程树；清理 scratch 文件；输出 JSON/MD；判据 `706-ok` = ≥2/3 trial 前向+反向磁盘验证成功且反向恢复 3/3（或≥2/3）；不宣称 10¹⁰。

## 1. 边界
- 仅 live 评估（0 训练/0 采集）；仅自己启动 NPP/scratch 文件；不触碰 explorer/GIMP/QGIS。

## 2. 判定
- **706-ok**：≥2/3 trial 正向+反向验证成功 + JSON/MD + check_status_numbers；**partial**：不足或桌面不可用。
