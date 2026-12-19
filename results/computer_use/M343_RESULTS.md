# M343 结果：非地图原生 + Electron 隔离候选只读探针 **probe-ok（4 个渲染测量）**——VS Code 隔离 / Scribus / KiCad / FreeCAD；Inkscape/Blender/GIMP 启动窗偏屏待修

> 日期：2026-12-19　预注册：`M343_PREREG.md`（probe-ok = ≥4 个应用窗口渲染测量成功并排序；0 训练/0 采集）
> 成本：**0 训练、0 采集**（~25s）；今日训练预算 **4.0/600 分钟**、采集 **0/2**。

---

## 1. 结果（win32gui 物理窗口 + 截窗渲染 + UIA 2 层具名；每 app 仅空文档/隔离 profile；全部 remaining=[]）

| 候选（类别） | 启动 s | 窗口 rect / title 摘要 | 渲染 mean/std/颜色 | UIA 具名（2 层） | 终局 verifier | 状态/备注 |
|---|---:|---|---|---:|---|---|
| **VS Code（Electron 隔离）** | 1.2 | [552,270,1456,908] | std **34.54** / **1,154 色** | 1（浅层；DOM 可能更深，但策略按像素-only） | scratch workspace 文件 / 隔离 CDP | **窗口渲染成功**；临时 `--user-data-dir`/`--extensions-dir` + `artifacts/computer_use/m5v/vscode_scratch`，无个人 profile |
| **Scribus 1.6.6（DTP）** | 0.3 | [1030,519,500,401] 启动窗 | std 43.2 / 17 色 | 0 | SLA XML（对象/坐标） | 启动窗渲染；需进入新文档主窗后评估画布 |
| **KiCad 10.0（EDA）** | 0.9 | [932,465,696,462] 配置窗 | std 44.27 / 29 色 | 9 | `.kicad_sch/.kicad_pcb` s-expr | 配置窗渲染；需项目文档 |
| **FreeCAD 26.3（CAD）** | 1.5 | [1040,610,480,220] 启动窗 | std 40.5 / 17 色 | 0 | FCStd / Python API | 启动小窗渲染；主窗待进入 |
| Inkscape 1.4（矢量） | 1.81 | [819,1869,752,293] 偏屏 | 未截到（offscreen） | 0 | SVG / `--query-all` | 窗口 y>1440 偏屏，需修启动/窗口位置 |
| Blender 5.3（3D） | 0.6 | [227,1432,1936,1168] 偏屏 | 未截到（offscreen） | 4 | bpy / .blend | 同上 |
| GIMP 3.2（位图） | 0.9 | [770,1726,849,580] 偏屏 | 未截到（offscreen） | 0 | XCF / PNG | 同上 |
| Obsidian（Electron） | — | `C:\Users\gf191\AppData\Local\Programs\Obsidian\Obsidian.exe` | — | — | `.canvas` JSON / `.md` | **仅定位未启动**（避免碰个人 vault/config；需临时 APPDATA/vault 隔离协议） |

- **预注册判定 probe-ok**：`measured_rendered=4`（VS Code_isolated、Scribus、KiCad、FreeCAD）；全部关闭且无残留。
- **推荐顺序**：
  1. **VS Code（Electron 隔离，最易形成可判终局）**：已渲染 1456×908（std 34.54/1,154 色），隔离 profile + scratch 文件即可验证“像素操作→文件内容改变”（例如在临时文件中点击编辑区输入 token→Ctrl+S→读文件），策略只给像素、验证器只读文件，符合“不依赖 UIA 的应用（像素为主）”；下一步 M344 标定。
  2. **Scribus**：启动窗渲染但需创建/打开文档进入主画布，SLA XML 终局验证清晰；后续标定。
  3. **KiCad / FreeCAD**：均需进入项目/文档后测画布与文件验证；后续候选。
  4. Inkscape/Blender/GIMP：窗口偏屏（y>1440）导致未截到，需修窗口位置（win32gui MoveWindow/最大化/等待）后再评；不据此排除。
  5. Obsidian：已定位 exe；需临时 APPDATA/vault 隔离协议，暂缓。

## 2. 边界

- 只读/空文档/隔离 profile 启动与关闭；未编辑/保存任何文件（VS Code scratch 为空目录）；未登录/联网/触碰个人配置或用户数据；Inkscape/Blender/GIMP 渲染未测得；0 训练/0 采集；不宣称任务/策略成立。

## 3. 下一步（`M344`：VS Code 隔离 Electron 像素动作→文件终局验证标定）

- 写 M344 预注册：用临时 `--user-data-dir`/`--extensions-dir` 启动 VS Code 打开 `artifacts/computer_use/m5v/vscode_scratch/m344_note.txt`（空/初始内容）；找窗 focus 等 3s、渲染校验；像素点击编辑区中心→输入固定 token（如 `M5V_OK`）→Ctrl+S 等 1s；读取该文件验证内容包含 token（文件必须变更）；关闭/终止仅本次启动 pid（保留/清理临时 profile）；判据 calibration-ok = 渲染成功且文件内容从基线变为含 token；partial/fail 记录；0 训练/0 采集。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-19 | v1.0 | M343：非地图原生+Electron 隔离探针 probe-ok（VS Code 隔离 1456×908 std 34.54/1154 色、Scribus/KiCad/FreeCAD 启动窗渲染；Inkscape/Blender/GIMP 偏屏；Obsidian exe 定位未启动）；0 训练/0 采集；下一步 M344 VS Code 隔离像素输入→文件验证 |
