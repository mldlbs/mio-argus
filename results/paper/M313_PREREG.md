# M313 预注册：序列最终截图前加 **0.7s 重绘等待** 复跑 M307 Temporal 三动作序列（2 seq×2=4 trials/24 步）

> 日期：2026-12-19（今日训练预算 0/600 分钟；采集 0/2；本步 0 采集；确定性 M220 配方 CPU 重训约 30s 计 0.5 训练分钟；live ≤30 分钟；fresh QGIS pid 10408 running，base_pool 238/dd0）
> 背景：`M311` 诊断显示 Temporal 面板关闭后 +0.05/0.2s pd≈0.17，+0.5s 起回落至 0.0015–0.0051（animation-timing）；`M309` trial9 final pd 13.097 归因为关闭动画过渡帧。本步在 M307 协议（正向 `[T,T,M,M,U,U]`、反向 `[U,U,M,M,T,T]`，2 seq×2=4 trials/24 步）的最后一步后、最终截图前加入 **0.7s 重绘等待**，检验序列内 final pd 是否全部回落 ≤0.05（验证动画解释）。
> `moves:` M5 证据闭环：在序列最终截图前加 0.7s 重绘等待复跑 M307，检验 M311 动画解释在序列内成立（final pd 全部 ≤0.05）。
> `expected_delta:` 4 trials/24 步：步骤 checked 命中预期、restored 4/4、recovery 0；final pd（0.7s 等待后）全部 ≤0.05 且 symdiff ≤1；**verdict strong = 4/4 且全部 final pd ≤0.05；partial = 4/4 但任一 final pd >0.05；fail = <4/4 或 restored<4**；记录 trial_seconds/wait/pd 曲线；0 采集。
> `stop_rule:` 一次预注册 live 会话（≤30 分钟）；0 采集；不输入/不保存/不写文件；仅白名单 Temporal Controller / Show Map Tips / Show Unplaced Labels；每步 100ms 轮询 cap2s；每 trial 最终 checked 回基线，恢复失败立即中止；记录实际结果不重试循环；不重训 Florence；不重复中断路线。

## 1. 协议（M307 同协议 + 0.7s settle；fresh QGIS pid 10408）
- 确定性 M220 ranker（~30s CPU 重训，计 0.5 训练分钟）；
- 序列：正向 `[T,T,M,M,U,U]`、反向 `[U,U,M,M,T,T]`，每序列 ×2 =4 trials/24 步；
- 每 trial：esc/focus → baseline checked/截图/UIA → 每步 score_click_action → 100ms 轮询 checked cap2s → 记录 wait；恢复（如有）→ **sleep 0.7s** → 最终截图/checked/UIA/ping；记录 final pd、final symdiff、restored、trial_seconds。

## 2. 判据（锁定）
- **strong**：4/4 完整成功（24/24 步 + restored 4/4 + 未用 recovery）且 **全部 final pd ≤ 0.05**；
- **partial**：4/4 完整成功但任一 final pd > 0.05（像素残差仍在，动画解释不完整）；
- **fail**：<4/4 或 restored <4。

## 3. 边界
- 只验证 Temporal 三动作序列 4 trials；仅 fresh QGIS pid 10408；只翻转/恢复安全 UI 状态；0 采集；不重训 Florence；不主张瞬时像素严格归零。
