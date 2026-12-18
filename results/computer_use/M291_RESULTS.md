# M291 结果：fresh QGIS 两步动作顺序可逆序列 **3× 重复 18/18 strong**（72/72 步成功、restored 18/18、recovery 0、final symdiff 全 0）

> 日期：2026-12-18　预注册：`M291_PREREG.md`（3 pairs ×6=18 trials/72 步；18/18 strong、17/18 partial、≤16 fail；restored<18 中止）
> 成本：**0 采集**；确定性 M220 配方 CPU 重训 **28.8 秒**（计 0.5 训练分钟）；live 脚本 **2.97 分钟（178.1s）**；今日训练预算 **9.6/600 分钟**、采集 **0/2**。

---

## 1. 结果（fresh QGIS pid 10408，base_pool 238/dd0；UIA-only M244 池 + M220 策略 + bridge checked 每步验证；每 trial 顺序 `[A,A,B,B]`，3 pairs ×6 trials）

| Pair/Sequence | 重复 | 完整成功 | checked 轨迹（每 trial 4 步） |
|---|---:|---:|---|
| seq1 `MapTips→MapTips→Unplaced→Unplaced` | 6 | **6/6** | True→False→True（MapTips）→False→True（Unplaced） |
| seq2 `Unplaced→Unplaced→Filter→Filter` | 6 | **6/6** | False→True→False（Unplaced）→True→False（Filter） |
| seq3 `MapTips→MapTips→Filter→Filter` | 6 | **6/6** | True→False→True（MapTips）→False→True→False（Filter） |
| **合计** | **18** | **18/18 strong** | **72/72 步 selected/safe/clicked/checked 预期命中** |

- **预注册判定 strong**：18/18 完整成功、restored 18/18、recovery_used 全 False、ping 18/18、final symdiff 全 0；按 sequence 6/6、6/6、6/6。
- 最终像素：final pd 18 值为 0.0003–0.0556（最大 trial1 0.0556，其余多数 <0.005）；symdiff 全 0；trial_seconds **7.72–7.86s**（中位 7.77s；含固定 1.0s waits），total 178.1s。
- 每步 top1 精确命中对应 action（rect `[1189,49,32,31]` / `[835,88,32,31]` / `[54,146,24,23]`，QToolButton/CheckBox）；0 错误点击；fresh QGIS 状态全部回基线；0 采集、未重训 Florence。

## 2. 边界

- fresh QGIS pid 10408/base_pool 238/dd0；仅 3 个 checkable actions 的 3 pairs `[A,A,B,B]` ×6，非任意状态序列；以 bridge checked 为主验证（max final pd 0.0556 已记录，不主张像素严格归零）；固定 1.0s waits 未事件优化；UIA-only 候选池 + M220 策略；单软件单机/精确可访问名 caveat 仍在；0 采集、未重训 Florence；中断路线仍停止。

## 3. 下一步（`M292`：更新 M5 报告 v1.19 纳入 M291 3× 顺序序列复现 strong 结果）

- 将 M291（18/18 strong、72/72 步 checked 轨迹、restored 18/18、recovery 0、final symdiff 全 0、final pd 0.0003–0.0556、trial_seconds 7.72–7.86s）追加进 `M5_REAL_GUI_REPORT.md`（v1.19；扩展 M5-5/顺序控制稳定性/复现/索引/变更记录）与 `READER_MAP.md` 第 8 节；0 训练/0 采集。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-18 | v1.0 | M291：M289 顺序序列 3× 重复 18/18 strong（72/72 步成功、restored 18/18、recovery 0、final symdiff 0、final pd 0.0003–0.0556、trial_seconds 7.72–7.86s）；下一步 M292 更新 M5 报告 |
