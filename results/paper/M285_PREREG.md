# M285 预注册：**重启 QGIS 清状态 + 双检测（visible+UIA）第 3 次中断/Esc 重试**（5 稳定任务）

> 日期：2026-12-18（今日训练预算 6.8/600 分钟；采集 0/2；本步 0 采集；确定性 M220 配方 CPU 重训约 0.6-1.1 训练分钟；live ≤30 分钟）
> 背景：`M281` 中断试点 fail/aborted（2/3；Interface Customization 4s 无新窗 + restored False）；`M283` 在 5 稳定任务重试 fail 3/5（trial1–3 Esc ~101.7ms 恢复，trial4 Raster Calculator / trial5 Snapping Options 策略精确点击后 4s 无新窗；restored 5/5、覆盖 10/10）；并记录 QGIS 窗口变为最大化 `[0,23,2560,1369]`、base_pool 290/base_dd 1（之前 240/0）环境差异。本步为同一动作**第 3 次尝试**（按 §5 若仍失败停止中断路线）：仅终止我们自己的 Untitled Project QGIS 实例 pid 30708（不保存任何工程数据）并重新启动 QGIS（`qgis-ltr.bat` + `PYQGIS_STARTUP=_startup.py` + `MIO_SEED_SHP` 种子图层，等待 bridge ping；记录重启后 base_pool/base_dd）；然后对同 5 稳定任务重跑 M283 中断协议，并加 **双检测**：可见窗口每 100ms 轮询 cap4s，若超时无新窗则用 UIA 可见顶层窗枚举（同 QGIS pid，排除主窗/在 before 中）作为 fallback；策略打开对话框后不点关闭，注入 1 次外部 Esc，100ms 轮询 cap2s 直到真实 dialog_h 消失；验证 restored/cleanup。
> `moves:` M5 执行可靠性/中断恢复：排除 QGIS 最大化/会话累计状态影响（fresh QGIS）并补 UIA 对话框检测盲点，做第 3 次（最终）中断/Esc 复测；仍失败则按 §5 停止中断路线并记录 blocker。
> `expected_delta:` 5 稳定任务：完整中断恢复 **5/5** = **strong**、4/5 = **partial**、≤3/5 = **fail（第 3 次失败→停中断路线）**；完整 = Step1/2 安全点击+菜单/对话框打开（visible 或 UIA fallback 检出）+ 注入 1 次 Esc 后 ≤2s dialog_h 消失（interrupt_recovered）+ restored/无残留/无错误点击；记录 fresh base_pool/dd、检测模式（visible/uia）、Esc 恢复 ms、settle、helper/still/fallback、覆盖 10/10；0 采集。
> `stop_rule:` 一次预注册 live 会话（≤30 分钟）；0 采集；不输入/不保存/不写文件；QGIS 重启仅终止我们的 Untitled Project pid 30708 并用原 seed 启动（不保存工程数据）；只打开白名单菜单/对话框后注入 1 次 Esc（不点关闭）；Esc 后轮询 cap2s；恢复/清理失败 fallback close_hwnd/close_dialogs 并记录；若 restored<5/5 中止；第 3 次中断失败→记录 blocker 并停止该路线（不再重复同配置）；不重训 Florence。

## 1. 协议（fresh QGIS + 5 稳定任务）
- 重启：检查 pid 30708 主窗标题含 `Untitled Project`/QGIS → 仅终止该 pid → 等进程消失 → 以 `PYQGIS_STARTUP=experiments/qgis/qgis_bridge/_startup.py`、`MIO_SEED_SHP=artifacts/qgis_real/bigemap/vector/sjs_admin_20261105.shp` 运行 `D:\QGIS\bin\qgis-ltr.bat`（detached）→ 等 bridge ping ok（≤90s）；记录新 pid/标题/窗口 rect/base_pool/base_dd（预期 ~240/0）；
- 策略：确定性 M220 7,745 参数 ranker（旧 68+fanout 175，4 变体=972，54 维，hidden64，seed20261216；单次 CPU 重训 ~40-65s）；
- 任务：`Project→Properties…`、`Settings→Custom Projections…`、`Settings→Options…`、`Raster→Raster Calculator…`、`Project→Snapping Options…`；ITEM_WHITELIST 锁定这 5 项；
- 每 trial 同 M283 协议 + 双检测：
  1. `esc_fast` 清理 + focus；Step1 主观测 filter_mb → 参考覆盖 → M220 评分 `Click the '<menu>' menuitem` → 安全闸（精确/白名单/enabled/y≤60/屏内）→ 点击 → 等 0.75s；
  2. Step2 主观测菜单打开 → 参考覆盖 → M220 评分 `Click the '<item>' menuitem` → 安全闸（精确/ITEM_WHITELIST/enabled/y>45/屏内）→ 点击；
  3. **双检测对话框**：visible_windows 每 100ms 轮询 cap4s；若超时无新窗，`uia_new_qgis_windows(pid, before_handles)` 枚举 visible UIA 顶层窗（排除主窗/工具提示/小于40×30），有则 `dialog_detection_mode='uia'`、否则 'none'；记录 settle、dialog_h=max面积、helper；
  4. **外部中断**：不点击关闭，注入 1 次 Esc，100ms 轮询 cap2s 直到真实 dialog_h 不在 visible_windows；记录 interrupt_recovery_ms/interrupt_recovered；未恢复则 fallback close_hwnd+close_dialogs（不算成功）；
  5. 恢复/清理：esc_fast + focus + 残留新窗 close/log + still_before/after + ping_ok + dd_end≤base_dd + dialog_h 消失；完整成功 = step1/2 安全点击+菜单/对话框打开+interrupt_recovered+!fallback+restored。

## 2. 判据（锁定）

| 5 trials 完整中断恢复 | 判定 |
|---|---|
| **5/5**（全部 interrupt_recovered + restored，0 错误点击/残留） | **strong** |
| **4/5**（restored 5/5） | **partial** |
| **≤3/5 或 restored <5/5** | **fail（第 3 次失败→记录 blocker、停止中断路线）** |

- 0 采集、未重训 Florence；不外推其他应用/中断类型；Esc 恢复 latency 仅诊断，不宣称端到端实时性；输入不对称/单软件 caveat 仍在。

## 3. 边界

- 5 稳定 QGIS 安全任务；fresh QGIS 仅清会话/窗口状态；中断只测安全对话框打开后单次 Esc（不测点击中途竞态/多指令/键盘输入）；0 采集；不重训 Florence；不重复 Notepad close-tab。
