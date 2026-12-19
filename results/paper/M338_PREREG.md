# M338 预注册（blocking-instrument 只读可行性探针）：已安装开源自绘应用比较与 M5-V 第二目标选择

> 日期：2026-12-19（今日训练预算 4.0/600 分钟；采集 0/2；本步 **0 训练、0 采集**）；live ≤20 分钟
> 背景：用户允许并已完成安装 Tiled/Inkscape/Blender/FreeCAD/KiCad/GIMP/Scribus/Godot/Pinta（Krita 安装失败）。`M335`–`M337` 已确立 QGIS `QgsMapCanvas` 为 M5-V 真实自绘画布主目标（动作/终局验证/恢复已标定）。本步只读探针比较已装开源自绘应用，为 M5-V 选第二真实自绘应用（要求自绘画布、UIA 可访问名稀少、终局文件/API 可机械验证、离线无账号无私隐副作用、可安全启动/关闭）。
> `moves:` M5-V 主线（自绘/像素真实 GUI）：对已安装开源自绘应用做只读可行性比较，选可机械验证的下一目标应用。
> `expected_delta:` 每应用记录：exe 存在/可启动（窗口出现 ≤15s）、窗口 class/title/rect、截图像素 std/颜色数（渲染判定）、顶层+二级 UIA 具名控件数（可访问名稀缺度）、终局 verifier 格式（TMX/SVG/FCStd/S-expr/SLA/XCF/PNG/tscn 等）；输出比较表与 go/no-go 排序；0 训练/0 采集。
> `stop_rule:` 每次只启动一个已安装应用空文档；≤15s 等窗口，≤5s 读取，关闭（仅终止本次启动 pid）；不登录/不联网/不保存用户文件；单个应用失败/hang 记录后继续，不重试循环；0 训练/0 采集；不触碰 QGIS pid 10408；不重训 Florence。

## 1. 候选与 verifier 预期（静态）
| App | exe | 自绘画布预期 | 终局 verifier 预期 |
|---|---|---|---|
| Tiled 1.12 | `C:\Program Files\Tiled\tiled.exe` | QGraphicsView 瓦片地图画布 | 保存 TMX（XML 可解析 tile/layer）|
| Inkscape 1.4 | `C:\Program Files\Inkscape\bin\inkscape.exe` | 矢量画布 | SVG（XML 对象/路径/坐标）+ CLI `--query-all` |
| Pinta 3.1 | `%LOCALAPPDATA%\Programs\Pinta\bin\Pinta.exe` | 位图画布 | PNG/ORA（像素/图层校验）|
| Scribus 1.6 | `C:\Program Files\Scribus 1.6.6\Scribus.exe` | 排版画布 | SLA（XML 对象/坐标）|
| KiCad 10.0 | `%LOCALAPPDATA%\Programs\KiCad\10.0\bin\kicad.exe` | 原理图/PCB 画布 | `.kicad_sch`/`.kicad_pcb` S-expr |
| FreeCAD 26.3 | `%LOCALAPPDATA%\Programs\FreeCAD 26.3\bin\freecad.exe` | 3D/草图视口 | FCStd(zip XML)/Python API |
| Blender 5.3 | `C:\Program Files\Blender Foundation\Blender 5.3\blender.exe` | 3D 视口 | bpy/场景数据/`.blend` |
| GIMP 3.2 | `%LOCALAPPDATA%\Programs\GIMP 3\bin\gimp-3.exe` | 位图画布 | XCF/PNG + Script-Fu/Python |
| Godot 4.8 / Pinta |（若探测到） | 编辑器/画布 | `.tscn`/PNG |

## 2. 协议（只读探针，0 训练/0 采集）
1. 按优先级顺序（Tiled、Inkscape、Pinta、Scribus、KiCad、FreeCAD、Blender、GIMP、Godot）逐个 `Popen` 空文档启动；记录 pid 列表（含子进程）；
2. 轮询可见顶层窗口（Desktop uia，pid ∈ 新 pid）≤15s，记录 title/class/rect 与启动耗时；
3. 截全屏取窗口 rect：灰度 std、量化颜色数（渲染非空白）；UIA：顶层 children + 二级 children 的具名控件数/样例（每 app 读取上限 5s）；
4. 关闭窗口（close/Alt+F4 后 wait 3s），仍存活则仅终止本次启动 pid；确认无残留；
5. 汇总 JSON/MD + 排名（优先：启动快、窗口渲染清晰、UIA 具名控件相对少、verifier 格式明确、风险低）。

## 3. 判定（锁定）
- **probe-ok**：完成 ≥5 个应用测量并给出排名；
- **partial**：3–4 个；
- **fail**：<3 个（全部启动失败/hang）。
- 不宣称任何应用任务成功；只比较可行性与风险。

## 4. 边界
- 只启动/关闭空文档与读屏/UIA 枚举；不登录/不保存/不写用户项目；应用自身首次运行配置写入其默认目录不视为用户数据修改；QGIS pid 10408 保持不动；0 训练/0 采集。
