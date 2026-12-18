# M315 预注册：最终截图前加 **2.0s 重绘等待** 复跑 M313 Temporal 三动作序列（2 seq×2=4 trials/24 步）

> 日期：2026-12-19（今日训练预算 0.5/600 分钟；采集 0/2；本步 0 采集；确定性 M220 配方 CPU 重训约 30s 计 0.5 训练分钟；live ≤30 分钟；fresh QGIS pid 10408 running，base_pool 238/dd0）
> 背景：`M313` 0.7s settle 后 4/4 步骤成功、restored 4/4、final symdiff 全 0，但 final pd 0.0058/0.2831/0.0016/0.1696（2/4 >0.05）→ partial；0.7s 消除 13 级残差但 0.17–0.28 小残差仍存。本步将 settle 延长至 **2.0s** 复跑同协议，检验小残差是否为更长尾重绘/提示，还是持续存在。
> `moves:` M5 证据细化：将最终截图前 settle 从 0.7s 延长到 2.0s 复跑 Temporal 三动作序列，区分小残差为长尾重绘 vs 持续微小差异。
> `expected_delta:` 4 trials/24 步：步骤 checked 命中预期、restored 4/4、recovery 0；记录 2.0s 后 final pd/symdiff；**strong = 4/4 且全部 final pd ≤0.05；partial = 4/4 但任一 >0.05；fail = <4/4 或 restored<4**；0 采集。
> `stop_rule:` 一次预注册 live 会话（≤30 分钟）；0 采集；不输入/不保存/不写文件；仅白名单 Temporal Controller / Show Map Tips / Show Unplaced Labels；每步 100ms 轮询 cap2s；每 trial 最终 checked 回基线，恢复失败立即中止；记录实际结果不重试循环；不重训 Florence；不重复中断路线。

## 1. 协议（M313 同协议，settle 2.0s；fresh QGIS pid 10408）
- 确定性 M220 ranker（~30s CPU 重训，计 0.5 训练分钟）；
- 序列：正向 `[T,T,M,M,U,U]`、反向 `[U,U,M,M,T,T]`，每序列 ×2 =4 trials/24 步；
- 每 trial：esc/focus → baseline checked/截图/UIA → 每步 score_click_action → 100ms 轮询 checked cap2s → 记录 wait；恢复（如有）→ **sleep 2.0s** → 最终截图/checked/UIA/ping；记录 final pd、final symdiff、restored、trial_seconds。

## 2. 判据（锁定）
- **strong**：4/4 完整成功（24/24 步 + restored 4/4 + 未用 recovery）且 **全部 final pd ≤ 0.05**；
- **partial**：4/4 完整成功但任一 final pd > 0.05；
- **fail**：<4/4 或 restored <4。

## 3. 边界
- 只验证 Temporal 三动作序列 4 trials；仅 fresh QGIS pid 10408；只翻转/恢复安全 UI 状态；0 采集；不重训 Florence；不主张像素严格归零。
