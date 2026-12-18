# M315 结果：2.0s settle 复跑 Temporal 三动作序列仍 **partial**（4/4 步骤成功但 final pd 0.0004–0.1582，2/4 >0.05）

> 日期：2026-12-19　预注册：`M315_PREREG.md`（M313 同协议 settle 0.7s→2.0s；4 trials/24 步；strong=4/4 且 final pd 全 ≤0.05；partial=4/4 但任一 >0.05；fail<4/4）
> 成本：**0 采集**；确定性 M220 配方 CPU 重训 **31.6 秒**（计 0.5 训练分钟；今日预算 1.0/600，采集 0/2）；live 总 **73.1 秒**。

---

## 1. 结果（fresh QGIS pid 10408，base_pool 238/dd0；M313 协议 + 2.0s settle 后截 final；2 seq×2=4 trials）

| Trial | 序列 | 步/restored | final pd | final symdiff | 完整成功 |
|---|---|---|---:|---:|---:|
| 1 | 正向 `[T,T,M,M,U,U]` | 6/6 步、restored True | 0.0538 | 0 | **True** |
| 2 | 正向 | 6/6、restored True | **0.1582** | 0 | **True** |
| 3 | 反向 `[U,U,M,M,T,T]` | 6/6、restored True | 0.0081 | 0 | **True** |
| 4 | 反向 | 6/6、restored True | 0.0004 | 0 | **True** |

- **预注册判定 partial**：4/4 完整成功（24/24 步 checked、restored 4/4、recovery 0、ping 4/4、0 错误点击），但 **all_final_pd_le_0_05=false**（2/4 >0.05，max 0.1582）→ 不满足 strong。
- `trial_seconds` 中位 **7.79s**（7.69–7.89；含 2.0s settle），step_wait 24 步中位 **66.26ms**（41.31–89.55）；final symdiff 全 0。
- **与 M313 对比**：0.7s settle max 0.2831 → 2.0s settle max 0.1582（仍 2/4 >0.05，trial1 0.0538 贴线、trial2 0.1582）。延迟到 2.0s 并未使全部 trial 回落 ≤0.05；小残差（约 0.05–0.28）表现为**部分 trial 的持续微小像素差**（checked/symdiff 已恢复 4/4），非 0.5s 关闭动画长尾；具体来源（MapTips/overlay/工具栏或渲染缓存）未定位。
- **路线判定**：settle 延长路线（M313 0.7s partial、M315 2.0s partial）连续 2 次未达 strong 像素判据 → 按 §5 停止该路线，不重复第三次同判据配置；状态恢复与步级 checked 仍 4/4，像素严格归零主张明确放弃。
- 0 采集、未重训 Florence；无输入/保存/写文件；QGIS 状态回基线。

## 2. 边界

- fresh QGIS pid 10408；2 seq×2=4 trials；仅 3 actions（Temporal/MapTips/Unplaced）；final pd 0.0538/0.1582 >0.05（2/4）→ partial；trial_seconds 含 2.0s settle 与截图/UIA/esc/focus 成本（非端到端实时性）；0 采集；不重训 Florence；中断路线仍停止。

## 3. 下一步（`M316`：更新 M5 报告 v1.31 纳入 M315 partial 并记录 settle 路线 blocker）

- 将 M315（4/4 步骤/restored、final pd 0.0004–0.1582、2/4 >0.05 → partial；0.7s 与 2.0s 均 partial → settle 延伸路线停止记录 blocker）更新进 `M5_REAL_GUI_REPORT.md`（v1.31）与 `READER_MAP.md`；0 训练/0 采集。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-19 | v1.0 | M315：2.0s settle Temporal 三动作序列 4/4 步/restored、final pd 0.0538/0.1582/0.0081/0.0004（2/4 >0.05）→ partial；0.7s/2.0s 连续 partial，settle 延伸路线停止并记 blocker；下一步 M316 更新 M5 报告 v1.31 |
