# M313 结果：最终截图前加 0.7s 重绘等待复跑 Temporal 三动作序列 **4/4 步骤成功但像素判定 partial**（final pd 最大 0.2831，2/4 >0.05）

> 日期：2026-12-19　预注册：`M313_PREREG.md`（2 seq×2=4 trials/24 步；strong=4/4 且 final pd 全 ≤0.05；partial=4/4 但任一 >0.05；fail<4/4）
> 成本：**0 采集**；确定性 M220 配方 CPU 重训 **约 30s**（计 0.5 训练分钟；今日预算 0.5/600，采集 0/2）；live 总 **72.2 秒**。

---

## 1. 结果（fresh QGIS pid 10408，base_pool 238/dd0；M307 协议 + 最后一步后 0.7s settle 再截 final；2 seq×2）

| Trial | 序列 | 步/restored | final pd | final symdiff | 完整成功 |
|---|---|---|---:|---:|---:|
| 1 | 正向 `[T,T,M,M,U,U]` | 6/6 步 checked、restored True | 0.0058 | 0 | **True** |
| 2 | 正向 | 6/6、restored True | **0.2831** | 0 | **True** |
| 3 | 反向 `[U,U,M,M,T,T]` | 6/6、restored True | 0.0016 | 0 | **True** |
| 4 | 反向 | 6/6、restored True | **0.1696** | 0 | **True** |

- **预注册判定 partial**：4/4 完整成功（24/24 步 checked、restored 4/4、recovery 0、ping 4/4、0 错误点击），但 **all_final_pd_le_0_05=false**（2/4 final pd >0.05，max 0.2831）→ 不满足 strong 像素条件。
- `trial_seconds` 中位 **7.28s**（6.78–8.85；比 M307 5.17s 多约 0.7s settle + 重绘），step_wait 24 步中位 **63.12ms**（43.23–89.06）；final symdiff 全 0。
- **解释**：0.7s 等待消除了 13 级别的大残差（M309 trial9 13.097 → 本步 max 0.2831），与 M311 的 Temporal 面板关闭动画结论一致；但序列多次切换后仍有 0.17–0.28 的小像素差（2/4）在 0.7s 后存在——可能是 MapTips/overlay 或面板/工具栏重绘的更长尾残差，**不属于**单一 Temporal 关闭动画的 0.5s 窗口；不主张序列后像素严格恢复。checked/UIA 状态恢复仍 4/4。
- 0 采集、未重训 Florence；无输入/保存/写文件；QGIS 状态回基线。

## 2. 边界

- fresh QGIS pid 10408；2 seq×2=4 trials；仅 3 actions（Temporal/MapTips/Unplaced）；像素差 2/4 >0.05（0.1696/0.2831），checked/symdiff 恢复 4/4；trial_seconds 含 0.7s settle、截图/UIA/esc/focus 成本（非端到端实时性）；0 采集；不重训 Florence；中断路线仍停止。

## 3. 下一步（`M314`：更新 M5 报告 v1.30 纳入 M313 partial 结果）

- 将 M313（4/4 步骤成功、restored 4/4、recovery 0、final pd 0.2831 max、2/4 >0.05 → **partial**；0.7s settle 消除 13 级残差但小残差仍存）更新进 `M5_REAL_GUI_REPORT.md`（v1.30；修订 M311/M309 像素 caveat 的适用范围）与 `READER_MAP.md`；0 训练/0 采集。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-19 | v1.0 | M313：0.7s settle 后 Temporal 三动作序列 4/4 步骤成功（24/24 步、restored 4/4、recovery 0）但 final pd 0.0016/0.0058/0.1696/0.2831（2/4 >0.05）→ partial；0.7s 消除 13 级残差但小残差仍存；下一步 M314 更新 M5 报告 |
