# M303 预注册：三动作正/反向序列改 **事件轮询 checked** 重试（fresh QGIS；2 seq ×3 =6 trials/36 步）

> 日期：2026-12-18（今日训练预算 12.2/600 分钟；采集 0/2；本步 0 采集；确定性 M220 配方 CPU 重训约 0.5-1.0 训练分钟；live ≤30 分钟；fresh QGIS pid 10408 running，base_pool 238/dd0）
> 背景：`M293` 用固定 1.0s sleep 测三动作正/反向序列 fail 4/6：正向 1/3（trial2/3 Step1 `Show Map Tips` top1/安全/clicked 但 1.0s 后 checked 仍 True→1/6 步 break），反向 3/3；restored 6/6、recovery 0。`M295/M297/M299/M301` 显示事件轮询 checked（100ms cap2s）可稳定处理 MapTips/Unplaced/Filter/Temporal 两步序列（6/6、18/18、6/6、12/12 strong）。本步把 M293 三动作正/反向序列改为**事件轮询 checked** 重试（第 2 次三动作尝试）：正向 `[MapTips,MapTips,Unplaced,Unplaced,Filter,Filter]`、反向 `[Filter,Filter,Unplaced,Unplaced,MapTips,MapTips]`，每 ×3=6 trials/36 步；每步点击后 100ms 轮询 `checked_of` cap2s 直到 expected；其余同 M293；检验 M293 首步未翻转是否延迟/时序问题。
> `moves:` M5 状态控制序列稳健性：三动作序列改事件轮询重试（第 2 次尝试），判断 M293 固定 1.0s 等待是否是失败原因；若仍失败记录第 2 次失败与边界，不宣称三动作序列。
> `expected_delta:` 6 trials ×6 步：完整成功 = 每步正确选中/安全/点击 + 轮询 cap2s 内 checked == expected + 最终 baseline checked 全恢复 + ping + 未用 recovery；**6/6 = strong、5/6 = partial、≤4/6 = fail**；restored 必须 6/6；记录每步 wait_ms/trial_seconds、checked 轨迹、final pd/symdiff；0 采集。
> `stop_rule:` 一次预注册 live 会话（≤30 分钟）；0 采集；不输入/不保存/不写文件；仅白名单 3 个 checkable actions；每步 100ms 轮询 cap2s；每 trial 最终 checked 必须回基线，恢复失败立即中止；若 <5/6 或 restored<6 记 fail/blocker（第 2 次三动作失败；不重复同配置 3 次）；不重训 Florence；不重复中断路线。

## 1. 协议（2 seq ×3 =6 trials/36 步；fresh QGIS pid 10408）
- 策略：确定性 M220 7,745 参数 ranker（旧 68+fanout 175，4 变体=972，54 维，hidden64，seed20261216；单次 CPU 重训 ~30-55s；无 live 标签）；
- 序列同 M293：正向 `MapTips→MapTips→Unplaced→Unplaced→Filter→Filter`、反向 `Filter→Filter→Unplaced→Unplaced→MapTips→MapTips`，每 ×3；
- 每 trial：Esc/focus、baseline checked、M244 UIA-only 池/截图；每步 `M245.score_click_action`（M220 精确/安全/点击）→ 100ms 轮询 `checked_of` cap2s 直到 expected（记录 wait_ms）→ 记录轨迹；recovery max1/action 兜底不计成功；最终 baseline checked 全恢复 + ping + final pd/symdiff；restored=False 立即中止；汇总 wait/trial_seconds。

## 2. 判据（锁定）

| 6 trials 完整三动作顺序可逆序列 | 判定 |
|---|---|
| **6/6**（36/36 步 + restored 6/6，未用 recovery） | **strong** |
| **5/6**（restored 6/6） | **partial** |
| **≤4/6 或 restored <6/6** | **fail（或 restore 失败 blocker；第 2 次三动作失败）** |

- 0 采集、未重训 Florence；不外推其他 actions/软件；fresh QGIS pid10408/base_pool238/dd0；以 bridge checked 主验证；像素/symdiff 仅记录不主张严格归零；固定 1s recovery fallback 未正常使用；0 采集、不重训 Florence。

## 3. 边界

- 3 个 checkable actions 正向/反向 `[A,A,B,B,C,C]` ×3 在 fresh QGIS；仅将每步固定 1.0s sleep 改为 100ms checked 轮询 cap2s；只翻转/恢复安全 UI 状态，不改项目数据/不保存；0 采集；不重训 Florence；不重复已停止的中断路线。
