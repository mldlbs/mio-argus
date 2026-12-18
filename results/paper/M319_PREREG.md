# M319 预注册：复跑 M257 fresh-process Notepad 菜单→页面设置对话框→Esc 恢复（3 trials，跨应用稳定性）

> 日期：2026-12-19（今日训练预算 1.5/600 分钟；采集 0/2；本步 0 采集；确定性 M220 配方 CPU 重训约 30-55s 计 0.5-1.0 训练分钟；live ≤30 分钟）
> 背景：`M257` 修正检测后 fresh-process Notepad 菜单→主窗内嵌页面设置对话框→Esc 恢复 3/3 strong（UIA +36 控件含 页面设置/确定/取消；Esc 1 次；UIA add/rem 0/0；pd_restore 0.0010–0.0019；清理 3/3）。本步在全新 Notepad 进程上复跑相同协议 3 trials，检验跨应用稳定性（同日 QGIS 线无新变化）。
> `moves:` M5 跨应用泛化稳定性：复跑 M257 Notepad 菜单→页面设置对话框→Esc 恢复 3 trials（fresh process），确认跨应用证据可复现。
> `expected_delta:` 3 trials：每 trial 新 Notepad 进程；UIA-only 候选池 + M220 策略；Step1 打开 `文件` 菜单验证、Step2 点击 `页面设置` → 主窗 UIA 新增对话框（含 页面设置/确定/取消）；Esc ≤2 次后 UIA add/rem=0/0 且 pd_restore <0.05；仅终止新 pid、清理 3/3；**strong=3/3 且 cleanup 3/3、partial=2/3、fail ≤1/3 或 cleanup<3**；0 采集。
> `stop_rule:` 一次预注册 live 会话（≤30 分钟）；0 采集；不输入文本/不点确定或应用/不保存/不写文件；仅操作本次新启 Notepad 进程并在每 trial 后终止；若 cleanup 失败立即中止；记录实际结果（不复跑循环）；不重训 Florence；不重复已停止的 close-tab/中断路线。

## 1. 协议（同 M257；3 trials；每个 trial 新 Notepad 进程）
- 确定性 M220 ranker（7,745 参数 CPU 重训，计 0.5-1.0 训练分钟）；
- 每 trial：启动 `notepad.exe` → 定位新窗口/focus → baseline UIA/截图 → Step1 策略点击 `文件` 菜单（验证菜单开：pd1 或 MenuItem 增加）→ Step2 找到 enabled `页面设置` MenuItem 并策略点击 → 等 1.2s 验证主窗 UIA 新增（`n_added>5` 且含 `页面设置` 或 `确定`+`取消`，或 pd2>0.05 且 n_added>0）→ 无条件 Esc ≤2 次，每次等 0.8s 检查 UIA add/rem=0/0 且 pd_restore<0.05 → 终止本次新 pid 并验证 remaining=[]；
- 记录 pd1/pd2/uia diff/Esc 次数/pd_restore/cleanup/trial_seconds。

## 2. 判据（锁定）

| 3 trials fresh-process Notepad 对话框+Esc | 判定 |
|---|---|
| **3/3** 完整成功且 cleanup 3/3 | **strong** |
| **2/3** 且 cleanup 3/3 | **partial** |
| **≤1/3 或 cleanup <3/3** | **fail（cleanup 失败中止）** |

- 0 采集、不重训 Florence；仅 Notepad 中文 UI 的打开安全对话框→Esc 取消（不改变应用状态）；不外推其他菜单项/语言/可逆状态改变；清理仅终止新 pid。

## 3. 边界
- 跨应用试点复现（Notepad，现代中文 UI）；不写文件/不保存/不输入文本；不触碰已有 Notepad 进程；0 采集；不重训 Florence。
