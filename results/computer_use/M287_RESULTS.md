# M287 结果：fresh QGIS 上 3 个 checkable actions 可逆 toggle **6/6 strong**（状态翻转 + 二次点击恢复全部成功）

> 日期：2026-12-18　预注册：`M287_PREREG.md`（3 actions ×2 trials=6；6/6 strong、5/6 partial、≤4 fail；restored<6/6 中止）
> 成本：**0 采集**；确定性 M220 配方 CPU 重训 **43.6 秒**（计 0.7 训练分钟）；live 脚本 **1.51 分钟（90.6s）**；今日训练预算 **8.5/600 分钟**、采集 **0/2**。

---

## 1. 结果（fresh QGIS pid 10408，base_pool 238/dd0；M244 UIA-only 候选池 + M220 策略 + bridge checked 状态验证）

| Trial | Action | top1 / rect / 类型 | checked 基线→翻转→恢复 | restored | pd_after / pd_restore | symdiff after/restore | 完整成功 |
|---|---|---|---:|---:|---:|---:|---:|
| 1 | Show Map Tips | `Show Map Tips` `[1189,49,32,31]` QToolButton/CheckBox | **True→False→True** | True | 0.0948 / 0.0901 | 1 / 1 | **True** |
| 2 | Show Map Tips | 同上 | **True→False→True** | True | 0.0063 / 0.0002 | 0 / 0 | **True** |
| 3 | Show Unplaced Labels | `Show Unplaced Labels` `[835,88,32,31]` QToolButton/CheckBox | **False→True→False** | True | 0.0472 / 0.0444 | 1 / 1 | **True** |
| 4 | Show Unplaced Labels | 同上 | **False→True→False** | True | 0.0067 / 0.0008 | 0 / 0 | **True** |
| 5 | Filter Browser | `Filter Browser` `[54,146,24,23]` QToolButton/CheckBox | **False→True→False** | True | 0.3573 / 0.0149 | 31 / 0 | **True** |
| 6 | Filter Browser | 同上 | **False→True→False** | True | 0.3570 / 0.0012 | 31 / 0 | **True** |

- **预注册判定 strong**：6/6 完整成功、state_changed 6/6、restored 6/6、ping_ok 6/6；0 错误点击、0 残留；按 action 2/2、2/2、2/2。
- 所有首击/恢复次击 top1 精确命中对应 action（UIA-only 池），rect/类型一致；状态翻转由 bridge `checked` 独立验证：Show Map Tips 基线为 True（fresh QGIS seeded 状态）→ False → True；Show Unplaced Labels/Filter Browser False→True→False。
- 像素/结构恢复：部分首 trial（如 Filter Browser pd_after 0.3573/sym_after 31）反映面板/控件变化，二次点击后 checked 回基线，sym 全回 0；个别像素残余（0.0444/0.0901）未完全归零（不作为判定主判据，checked 为环境状态主验证；记录边界）。
- 0 采集、未重训 Florence；无输入/保存/写文件；fresh QGIS 仅状态翻转并全部恢复基线。

## 2. 边界

- 同 M245 3 个 checkable actions ×2 重复（fresh QGIS pid 10408）；只测 UIA-only 候选池 + bridge checked 状态验证；不改变策略/训练/live 标签；不主张像素严格归零（个别恢复后像素残差 0.0444/0.0901 已记录，checked 状态恢复 6/6）；单软件单机/精确可访问名 caveat 仍在；0 采集、未重训 Florence；中断路线仍停止。

## 3. 下一步（`M288`：更新 M5 报告 v1.17 纳入 M287 checkable 复测 strong 结果）

- 将 M287（fresh QGIS pid10408/base_pool238/dd0；3 actions ×2 =6/6 strong；Show Map Tips True→False→True、Show Unplaced/Filter False→True→False；checked 恢复 6/6、0 错误点击；pd/symdiff 记录及个别像素残差 caveat）追加进 `M5_REAL_GUI_REPORT.md`（v1.17；更新可逆状态 M5-5/M5-16 或复现/索引/变更记录）与 `READER_MAP.md` 第 8 节；0 训练/0 采集。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-18 | v1.0 | M287：fresh QGIS 上 M245 checkable actions 复测 6/6 strong（Show Map Tips True→False→True；Show Unplaced Labels/Filter Browser False→True→False；checked 恢复 6/6、0 错误点击、top1 精确；个别像素残差记录）；下一步 M288 更新 M5 报告 |
