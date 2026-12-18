# M301 预注册：fresh QGIS `Temporal Controller` 事件轮询两步序列 **3× 重复（12 trials / 48 步）** 稳定性验证

> 日期：2026-12-18（今日训练预算 11.7/600 分钟；采集 0/2；本步 0 采集；确定性 M220 配方 CPU 重训约 0.5-1.0 训练分钟；live ≤30 分钟；fresh QGIS pid 10408 running，base_pool 238/dd0）
> 背景：`M299` 在 fresh QGIS 上测 `Temporal Controller → Show Map Tips` 与 `Temporal Controller → Show Unplaced Labels` 两个 pair（每 pair×3=6 trials/24 步，事件轮询 checked 100ms cap2s）：6/6 strong、24/24 步 checked（Temporal 面板 False→True→False 正常翻转/关闭）、restored 6/6、recovery 0、trial_seconds 中位 3.94s（3.79–3.95）、step_wait 中位 60.18ms、final pd 0.0014–0.0908、symdiff {0,1}。本步对每 pair 重复 6 次（2 pairs ×6 = **12 trials/48 步**，单次 M220 重训）检验 Temporal Controller 序列与面板开关/恢复稳定性；协议/动作/判据同 M299。
> `moves:` M5 状态控制序列稳健性：3× 重复 M299 Temporal Controller 事件轮询两步序列（12 trials/48 steps），验证 48/48 步 checked、restored 12/12、recovery 0。
> `expected_delta:` 2 pairs（Temporal→MapTips、Temporal→Unplaced）×6=12 trials/48 步：完整成功 = 每步正确选中/安全/点击 + 轮询 checked == expected（含 Temporal panel）+ 最终 baseline checked 全恢复 + ping + 未用 recovery；**12/12 = strong、11/12 = partial、≤10/12 = fail**；restored 必须 12/12；记录每步 wait_ms/checked、trial_seconds、final pd/symdiff；0 采集。
> `stop_rule:` 一次预注册 live 会话（≤30 分钟）；0 采集；不输入/不保存/不写文件；仅白名单 Temporal Controller / Show Map Tips / Show Unplaced Labels；每步 100ms 轮询 cap2s；每 trial 最终 checked 必须回基线，恢复失败立即中止；若 <11/12 或 restored<12 记 fail/blocker（不重复同配置 3 次）；不重训 Florence；不重复已停止的中断路线。

## 1. 协议（2 pairs ×6 =12 trials/48 步；fresh QGIS pid 10408）
- 策略：确定性 M220 7,745 参数 ranker（旧 68+fanout 175，4 变体=972，54 维，hidden64，seed20261216；单次 CPU 重训 ~30-55s；无 live 标签）；
- 序列（每 trial `[A,A,B,B]`，4 步）：
  1. `["Temporal Controller","Temporal Controller","Show Map Tips","Show Map Tips"]`；
  2. `["Temporal Controller","Temporal Controller","Show Unplaced Labels","Show Unplaced Labels"]`；
  每 pair ×6 trials；
- 每 trial 同 M299：Esc/focus、baseline bridge checked、M244 UIA-only 池/截图；每步 M245.score_click_action → 100ms 轮询 checked cap2s 命中 expected；记录 wait_ms/轨迹；recovery max1 兜底不计成功；最终 baseline checked 全恢复 + ping + final pd/symdiff；restored=False 立即中止；汇总 wait_ms/trial_seconds/pd/symdiff。

## 2. 判据（锁定）

| 12 trials 完整两步可逆序列 | 判定 |
|---|---|
| **12/12**（48/48 步 + restored 12/12，未用 recovery） | **strong** |
| **11/12**（restored 12/12） | **partial** |
| **≤10/12 或 restored <12/12** | **fail（或 restore 失败 blocker）** |

- 0 采集、未重训 Florence；不外推其他 actions/软件；fresh QGIS pid10408/base_pool238/dd0；UIA-only 候选池 + bridge checked 主验证；wait/trial_seconds 记录；像素/symdiff 仅记录不主张严格归零；0 采集、不重训 Florence。

## 3. 边界

- `Temporal Controller`/`Show Map Tips`/`Show Unplaced Labels` 2 pairs `[A,A,B,B]` ×6 在 fresh QGIS；只翻转/恢复安全 UI 状态（含 Temporal 面板开关），不改项目数据/不保存；0 采集；不重训 Florence；不重复已停止的中断路线。
