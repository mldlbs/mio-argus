# M247 结果：跨应用 Notepad 菜单试点——**选择/菜单打开 6/6**，但 Esc 像素恢复 5/6，按预注册严格判 fail（恢复失败中止）

> 日期：2026-12-17　预注册：`M247_PREREG.md`（3 中文菜单 ×2 trials=6；strong ≥5/6 且恢复 6/6；恢复必须 6/6）
> 成本：**0 采集**；确定性 M220 配方 CPU 重训 **44.2 秒**（计 0.7 训练分钟）；live 脚本 **1.36 分钟**；今日训练预算 **16.2/600 分钟**、采集 **1/2**；新启动 Notepad 进程已终止（未触碰已有进程；未输入/保存文件）。

---

## 1. 结果（Windows 现代 Notepad 中文 UI；UIA-only 候选池；菜单文本 `文件`/`编辑`/`查看`）

| 指标 | 结果 |
|---|---:|
| top1 选择正确（精确中文可访问名） | **6/6** |
| safe/clicked | 6/6 / 6/6 |
| 菜单弹出验证（pixel diff>0.05 且 UIA MenuItem 增加） | **6/6**（4→17/19/8） |
| Esc 后 UIA MenuItem 回基线（4） | 6/6 |
| Esc 后像素恢复（pd_restore<0.05） | **5/6** |
| 完整 trial 成功（选择+打开+像素恢复） | **5/6** |
| 严格判定（需恢复 6/6） | **fail**（restore failed on trial6，按 stop rule 中止） |

- 逐 trial：
  - 文件 #1/#2：top1 `文件`（UIA MenuBarItem/MenuItem `[140,172,48,32]`）；pd_after 0.4029/0.4324；MenuItem 4→17→4；pd_restore 0.0036/0.0003 → OK；
  - 编辑 #1/#2：top1 `编辑` `[196,172,48,32]`；pd_after 0.3972/0.3896；MenuItem 4→19→4；pd_restore 0.0075/0.0022 → OK；
  - 查看 #1：top1 `查看` `[252,172,48,32]`；pd_after 0.1566；MenuItem 4→8→4；pd_restore 0.0085 → OK；
  - **查看 #2**：top1 正确/clicked/菜单弹出（pd_after 0.6023，MenuItem 4→8），Esc 后 UIA MenuItem 回到 4，但 **像素 pd_restore=0.7621（>0.05）** → `restored=False`、`full_success=False`；按预注册立即中止；未继续其他 trials。
- 观测/评分：每 trial UIA 观测 ~277–341ms（Notepad 窗口较小但 UIA 树更新），模型评分 ~1.4–2.0ms；0 错误点击；结束清理：`terminate_new_notepad` 只终止本次新 pid（32352）；无遗留 Notepad 进程。

## 2. 判定与边界

- **跨应用选中/打开能力成立**：未在 Notepad 训练过的 7,745 参数策略在 UIA-only 新应用候选池中，6/6 正确选中精确中文可访问名（文件/编辑/查看）并成功弹出菜单（UIA 新增菜单项 + 像素变化）；显示策略的词面/角色/几何特征不依赖 QGIS 特定坐标即可在新应用菜单上工作；
- **严格判 fail 的原因**：trial6 像素恢复失败（虽然 UIA MenuItem 计数恢复为 4，说明菜单已关闭，但全屏像素与基线差 0.7621，疑为焦点/窗口/其他屏幕区域变化未被控制）；按预注册恢复必须 6/6，不能宣称 strong；
- 边界：现代 Notepad 中文菜单/3 菜单/6 trials；仅打开菜单后 Esc，不选择子项/不输入/不保存；精确可访问名，不是跨语言语义翻译；0 采集、未重训 Florence。

## 3. 下一步（`M248`：fresh-process 隔离的跨应用 Notepad 菜单试点）

- 解决 M247 跨 trial 屏幕恢复不稳：改为**每个 trial 启动一个全新 Notepad 进程**，只做一次菜单打开验证（每 trial：启动空白 Notepad → UIA-only 候选池评分/点击 → 验证菜单弹出（UIA MenuItem 增加 + 像素差）→ 终止该新进程（不保存/不输入）→ 确认无新 Notepad 进程）；3 菜单 ×2 trials=6（`文件`/`编辑`/`查看`）；
- 判据：6 trials 菜单选择+打开验证成功 **≥5/6 = strong、4/6 = partial、≤3/6 = fail**；**恢复** = 该 trial 新启动的 Notepad 进程已终止且窗口消失（6/6 必须）；不要求跨 trial 像素基线恢复；0 采集、live ≤30 分钟、确定性 M220 重训 ~0.7 分钟；若 ≤3/6 或进程清理失败记 blocker；不重训 Florence。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-17 | v1.0 | M247 跨应用 Notepad 试点：选择/菜单打开 6/6（文件/编辑/查看精确中文可访问名；MenuItem 4→17/19/8）；Esc 像素恢复 5/6，trial6 UIA 菜单回 4 但像素差 0.7621 → 按严格恢复 6/6 判 fail 并中止；无残留进程/无文件修改；下一步 M248 fresh Notepad per trial 隔离重试 |
