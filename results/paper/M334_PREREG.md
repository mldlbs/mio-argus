# M334 预注册：M5-T1 阶段 1 零样本基线——4 个 checkable 动作（含 Filter Browser）8 步正/反向序列（2 seq×3=6 trials/48 步）

> 日期：2026-12-19（今日训练预算 4.0/600 分钟；采集 0/2；本步 0 采集；确定性 M220 配方 CPU 重训约 30–55s 计 0.5–1.0 训练分钟；live ≤30 分钟；fresh QGIS pid 10408 running，base_pool 238/dd0）
> 背景：2026-12-19 训练目标重评估（`M5_TRAINING_GOAL_REASSESSMENT.md`）将 **M5-T1** 定为新的能力训练目标：从 3 动作/6 步扩到 **4 个 checkable 动作（新增 `Filter Browser`）/8 步正反向序列**，检验 7,745 参数 M220 + 环境反馈的零样本泛化；阶段 1 先做零样本基线，只有出现缺口才启动阶段 2 采集/训练。
> `moves:` M5-T1（G7）真实 GUI 目标/长序列状态控制泛化：4 动作 8 步正/反向序列零样本能力基线（长 8 步 + 新动作 Filter Browser）。
> `expected_delta:` 2 seq×3=6 trials/48 步：每步 checked 命中预期、restored 6/6、recovery 0、0 错误点击、ping 6/6；**strong=6/6 trials 且 48/48 步 checked & restored 6/6 & recovery 0；partial=5/6；fail≤4/6**；记录 trial_seconds/step_wait_ms/obs_ms/score_ms/active_ms 与 final pd/symdiff；0 采集。
> `stop_rule:` 一次预注册 live 会话（≤30 分钟）；0 采集；不输入/不保存/不写文件；仅白名单 Temporal Controller / Show Map Tips / Show Unplaced Labels / Filter Browser；每步 100ms 轮询 checked cap2s；每 trial baseline 恢复，失败立即中止；记录实际结果不重试循环；不重训 Florence。

## 1. 协议（fresh QGIS pid 10408；2 seq×3=6 trials/48 步）
- 确定性 M220 ranker（7,745 参数，旧 68+fanout 175 行、972 变体、54 维、hidden64、seed20261216；CPU 重训 ~30–55s，计 0.5–1.0 训练分钟；无 live 标签）；
- 序列（每 trial 8 步）：
  1. 正向 `[Temporal Controller, Temporal Controller, Show Map Tips, Show Map Tips, Show Unplaced Labels, Show Unplaced Labels, Filter Browser, Filter Browser]`；
  2. 反向 `[Filter Browser, Filter Browser, Show Unplaced Labels, Show Unplaced Labels, Show Map Tips, Show Map Tips, Temporal Controller, Temporal Controller]`；
  每序列 ×3 trials；
- 每 trial：esc/focus → baseline checked（4 动作）→ 每步 `M244.capture_uia`（全池 UIA）计时 obs_ms → `M245.score_click_action` 计时 score_ms/点击 → 100ms 轮询 `checked_of` cap2s 直到 expected（记录 wait_ms）→ 轨迹；recovery max1/action 兜底不计成功；最终 baseline checked 全恢复 + ping + final 截图 pd/symdiff；restored=False 立即中止；
- 次要诊断（不参与判定）：每 trial 末尾只读计时一次受限 Button+CheckBox 捕获构建 `restricted_cache_build_ms` 并记录，作为摊销成本参考。

## 2. 判据（锁定）

| 6 trials 4 动作 8 步正/反向序列 | 判定 |
|---|---|
| **6/6**（48/48 步 + restored 6/6 + recovery 0） | **strong** |
| **5/6**（restored 6/6） | **partial** |
| **≤4/6 或 restored <6/6** | **fail（或中止 blocker）** |

- 0 采集、不重训 Florence；fresh QGIS pid 10408/base_pool238/dd0；以 bridge checked 为主验证；像素/symdiff 仅记录不主张严格归零；trial_seconds 含截图/UIA/esc/focus 等成本，非端到端实时性；仅 4 个 checkable 动作/2 序列，不外推任意长序列/其他动作/软件。

## 3. 边界
- 仅 4 个 checkable 动作（Temporal/MapTips/Unplaced/Filter）正向/反向 `[A,A,B,B,C,C,D,D]`；只翻转/恢复安全 UI 状态，不改项目数据/不保存；fresh QGIS pid 10408；0 采集；不重训 Florence。
