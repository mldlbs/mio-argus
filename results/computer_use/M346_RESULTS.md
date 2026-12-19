# M346 结果：Sprint1 QGIS 像素缩放任务批 **fail（仪器阻塞：模态 Save Project 对话框拦截滚轮；30/30 未达目标；但 30/30 基线恢复成功）**

> 日期：2026-12-19　预注册：`M346_PREREG.md`（30 tasks；strong 30/30 且恢复 30/30；partial 24–29；fail <24 或恢复失败）
> 成本：**0 训练、1 次采集（失败批次；采集预算 1/2）**；live ~2 分钟；今日训练预算 **4.0/600 分钟**。

---

## 1. 结果

| 项 | 值 |
|---|---|
| QGIS | 原 pid 10408 桥不可用（进程已退出）→ 按 `_startup.py` + seed shp 重启 **fresh QGIS pid 7508**（桥 ping OK；canvas 1956×1241；provinces visible/2 features） |
| 任务批 | 30 tasks（factor 0.75/0.80/0.85/0.90/0.95 各 6；oracle dose cap 15/step ≤6 步） |
| 目标达成 | **0/30 成功**；每 task 6/6 步后 scale 仍为 318,059.20（`scale_before==scale_after`，动作无效果） |
| 基线恢复 | **30/30 restored=True**（`set_extent` 精确恢复） |
| 数据 | 180 张画布截图（全为未缩放画面，**无效训练数据**，保存在 `artifacts/computer_use/m5v/sprint1/`） |
| 清理 | QGIS 仍在运行（新 pid 7508）；无其他残留 |
| **预注册判定** | **fail**（succ 0 < 24；按 stop_rule 记录失败） |

- **仪器原因（诊断发现）**：运行后检查前景窗显示 **`Save Project` 模态对话框**（pid 7508，Qt51513QWindowIcon），QGIS 主窗标题带 `*`（已修改）；模态对话框拦截了所有 `pyautogui.scroll`，导致 30 tasks 全部 no-op；此前 fresh QGIS 初始 canvas 读为 318059/extent [115.123,39.401,117.802,41.100]，之后出现 Save Project 对话框（Esc 后前景 QGIS 主窗、provinces 图层仍在但 extent 变成世界范围 scale 674673）。模态对话框为何弹出未完全定位（可能与启动/项目 modified 有关，记录为仪器 blocker）。
- 0 训练；采集计 1 次（失败批次）；未点 UI 控件/未输入/未写用户文件；QGIS 状态目前=标题 `Untitled Project — QGIS`（无 `*`）、extent 世界范围、provinces visible/2 features。

## 2. 边界

- 本批**没有取得任何缩放控制或训练数据证据**；任务机制/验证器本身未被证伪（set_extent 恢复 30/30 正常，bridge scale 读取正常）；失败归因于模态对话框拦截输入。

## 3. 下一步（`M347`：M346 重试一次，加入模态对话框防护与滚轮预检）

- 写 M347 预注册：
  1. 启动前/开始时调用 bridge `close_dialogs`；win32gui 检查 QGIS 进程是否仍有 Save/Close 等模态窗；若有，发送 Esc/取消并用 `close_dialogs`，确认前景窗口标题为非对话框的主窗（`Untitled Project — QGIS` 或 `QGIS`）；
  2. 用 `set_extent` 显式设 canonical 基线 extent [115.12303460969052,39.40101687960277,117.80195459767994,41.09967699481202]，读取基线 scale（应≈318,059.20）；
  3. **预检**：左键单击画布中心确保焦点（Pan Map 工具单击无副作用），`scroll(+3)`，读 scale 应变化（factor ≈0.975±0.01）；若不变则检查前景窗口/对话框并重试一次；仍不变则 abort（不跑 30 任务）；
  4. 预检后 `set_extent` 恢复基线；再按 M346 协议跑 30 tasks（factor 0.75–0.95 ×6；oracle dose cap 15/step ≤6 步；截图存 `artifacts/computer_use/m5v/sprint1/` 覆盖旧无效图；终局 ±3%；set_extent 恢复）；
  5. 判据同 M346：strong 30/30 & restored 30/30；partial 24–29；fail <24 或恢复失败；若预检失败则记 fail/blocker（不再重复同配置）。
- 采集计数：本批若运行计第 2 次采集（≤2/天）；0 训练。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-19 | v1.0 | M346：QGIS 重启 pid 7508 后运行 30-task 批 fail（0/30；scroll 全 no-op，Save Project 模态对话框拦截；set_extent 恢复 30/30；180 张无效截图；仪器阻塞）；采集 1/2；下一步 M347 加模态防护+预检后重试一次 |
