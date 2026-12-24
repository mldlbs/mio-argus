# M544 结果：H' Phase-1 采集脚本准备 **544-prep-ok**——m544 脚本编译 + dry-run 4 应用各 20 任务（seed60，GIMP holdout 标记）全部校验通过；帧计划（pre/target_template/post/no-op/undo）+ 通用像素 helper 写入；0 训练/0 采集/0 推理/不启动应用

> 日期：2026-12-24（今日训练 0/600 分钟；采集 0、cap null）　预注册：`M544_PREREG.md`（544-prep-ok = 编译 + dry-run 任务生成 + 帧计划/schema 检查通过且 check_status_numbers 通过）
> 成本：**0 训练、0 采集、0 推理、0 应用启动**（只写脚本 + dry-run 任务规划）。

---

## 1. 完成内容（`experiments/computer_use/m544_phase1_collect_prep.py`）

- **dry-run 任务生成**（seed=60，20 tasks/app，排除各应用既有 manifest (start,target) 对；GIMP 标 `holdout_app=true`；validation_errors=[]，prep_ok=true）：

| 应用 | n | holdout_app | 单位 | 每键步长 | start 范围 | target 范围 | 示例 task1 (start→target) |
|---|---:|---|---|---:|---|---|---|
| Inkscape v7 | 20 | false | svg_units | 2.0 | 16–196 | 10–210 | 94→66 |
| Scribus v1 | 20 | false | pt | 1.0 | 24–216 | 12–236 | 102→88 |
| Blender v1 | 20 | false | units | 1.0 | −6–6 | −8–8 | −2→−5 |
| GIMP v1（留出） | 20 | **true** | px | 1.0 | 24–196 | 12–216 | 102→88 |

- **帧计划 schema**（每任务，M545 采集时执行）：`pre.png`（动作前）、`target_template.png`（对象置于目标位置后截屏；仅采集初始化，策略输入只给图不给数字 x）、`stepXX_post.png`（每一步动作后）、`noop_01.png`（未变化对照）、`undo.png`（反向动作结果）。
- **通用像素 helper（只用截图，不调用每应用 headless oracle）**：`generic_success(current_png, target_template_png, tol_norm_width=0.02)`（M542 通用饱和前景中心匹配，阈值校准留待 M545）、`generic_diff(png_a, png_b)`（平均绝对像素差）。
- 产物：`results/computer_use/m544_phase1_plan_dry.json`（含 4 应用 80 任务计划与帧 schema）。
- 未实现/未执行应用启动与采集（按 stop_rule）；判定 **544-prep-ok**：`python -m py_compile` 通过、dry-run 输出 `prep_ok=true`、`check_status_numbers` 通过。

## 2. 边界

- 仅脚本准备/dry-run；不启动任何应用、0 采集、0 训练、0 推理；数值 start/target 仅用于采集初始化与离线审计，策略输入/反馈约定只用截图；M545 采集需单独预注册并按防抖动/预算执行（单次≤90min、采集 cap null、QGIS canonical 保持、仅清理自有 pid）。

## 3. 下一步（`M545`：Phase-1 采集执行（先 Scribus 20 任务，1 次采集会话）；0 训练）

- 预注册草案：从既有 `m404_scribus_v1_collection.py` 适配 `m545_phase1_scribus_collect.py`：同一 seed60 20 任务（start 24–216，target 12–236，GIMP 不参与）；每任务采集 `pre.png`、`target_template.png`（用现有 SLA 生成器在 target_x 位置生成并截图，仅采集用）、每步 `stepXX_post.png`、`noop_01.png`（同状态重复截图）、`undo.png`（反向动作后截图）；保存 manifest 含帧路径与 x 仅审计；只记录通用像素判定校准统计（对象检测/差分/undo 可逆性/错误目标模板假阳性）；**545-collect-ok = Scribus 20/20 有效 + 所需 5 类帧齐全且唯一 + 无残留 pid + QGIS canonical ok**；1 次采集会话 ≤30 分钟；0 训练；若失败按 §5 记录并拆分；随后 M546 采集其余训练应用（Inkscape/Blender）+ 留出 GIMP。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-24 | v1.0 | M544：H' Phase-1 采集脚本准备 **544-prep-ok**（编译+dry-run 4 应用各 20 任务通过、GIMP holdout 标记、帧 schema、通用像素 helper；0 训练/0 采集/不启动应用） |
