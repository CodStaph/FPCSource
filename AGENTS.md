# AGENTS.md — AI 行为约束（SDD-Plus Layer 1 承载物）

> 本文件是本仓库一切 AI 协作会话的唯一行为约束源（SDD-Plus 开发规范 §3.3）；与个人记忆、外部技能文件、会话提示冲突时以本文件为准（见 §五）。

## 一、版本信息

| 项 | 内容 |
|---|---|
| 版本 | v1.2（v1.1→v1.2：命令表增补推送通道（pushurl 直连＋DNS 抽签重试；推送仍受红线 7 逐次确认约束）；首次推送留痕 results/d7-push-2026-12-10.md） |
| 生效日期 | 2026-12-05 |
| 修订权限 | 仓库所有者；修订必须走评审留痕（规范 §11.3）；同一错误犯两次须写回对应章节（规范 §2.6-3） |
| 上位文档 | 《SDD-Plus开发规范.md》v1.5；《FPC-SDD开发进度计划.md》v1.0（冻结副本 `spec/plan-frozen.md`，指纹登记于 `spec/freeze-manifest.md`） |
| 工作分支 | `sdd/engagement`（main 仅与 origin/main 同步，禁直推） |

## 二、核心原则（项目级不可协商约束）

1. **Spec 唯一权威**：编码与验证以 `spec/` 与冻结计划为唯一依据；上游 wiki 与《FPC主干开发概览.md》仅作背景上下文。
2. **冻结清单禁改**：`spec/freeze-manifest.md` 所列文件禁止直接修改；变更必须走规范 §9.1 流程（评审留痕后 `tools/freeze-hash.py --write` 重算指纹）。
3. **语料约定**：一文件一错；首行机器注解格式见 `spec/annotation.md`；无注解或注解非法的语料不得注册、不得计入通过。
4. **反例优先**：实现 AC 前先写负例；修复缺陷先复现（RED）后修复（规范 §2.3）。
5. **提交分轨**（首行格式 `M<里程碑号> <type>(<scope>): <描述>`，commit-msg 钩子机器强制）：
   - 代码轨 `feat/fix/perf`：须 `Task-Id:`＋`Spec-Ref:` trailer，禁 `Spec-Id:`；
   - 文档轨 `docs`：须 `Spec-Id:` trailer，禁 `Task-Id:`；
   - 豁免轨 `chore/style/build/ci/test`：须 `No-Behavior-Change:` 声明行，禁 `Task-Id:`；
   - merge 提交（首行以 `Merge ` 开头）豁免以上检查。
6. **main 禁直推**：一切本地变更走 `sdd/engagement`；合并上游用 `git merge main --no-ff`；禁 force-push。
7. **文档纪律**：每个事实只存在一层文档，单向派生（需求→规格→方案→任务→代码），引用不复制；计划/评审中的计数与状态断言必须携带测量锚点（日期＋来源命令）。
8. **登记面纪律**：`spec/registry.md` 语料列由 `tools/corpus-run.py --sync-registry` 半自动生成；任务证据入库的同批提交必须同步更新登记面状态（规范 §8.2/§8.4-4）。
9. **证据纪律**：`results/` 一次性追加，禁止改写已有证据。
10. **环境铁律**：编译一律经 `build.cmd`（内部走 cmd＋GNU 工具链 PATH）；禁止在 PowerShell 5.1 中直接向 ppcx64 传递 `-FE`/`-FU` 类参数（参数会被拆坏）。

## 三、AI 安全约束（红线，禁止降级）

1. 禁止绕过冻结指纹门（禁止 `--no-verify` 跳过钩子提交）。
2. 禁止将未在册（未注册进语料列表/登记表）的测试或语料声明为通过。
3. 禁止未过门禁提交；本地拦截优先于流水线拦截。
4. 禁止直推或改写 main；禁止 force-push。
5. 禁止改写/删除 `results/` 已有证据与冻结清单已登记内容。
6. 发现 Spec 未覆盖场景：停止并报告，禁止自行补全实现。
7. 禁止向远端推送（push）——推送属外部动作，须所有者逐次确认（决策队列 D7）。

## 四、命令表（全量验收命令，逐条可直接复制执行）

环境锚点（2026-12-05 实测存在）：

| 组件 | 路径 |
|---|---|
| Python（ComfyUI .venv） | `D:\systool\ComfyUI\.venv\Scripts\python.exe` |
| bootstrap 编译器（FPC 3.2.2） | `D:\systool\Lazarus4.8\fpc\3.2.2\bin\x86_64-win64\ppcx64.exe` |
| make（GNU，FPC 附带） | `D:\systool\Lazarus4.8\fpc\3.2.2\bin\x86_64-win64\make.exe` |
| GNU utils（make 构建必需） | `D:\systool\Git\usr\bin` |

| 用途 | 层级 | 命令（仓库根目录执行） |
|---|---|---|
| 冻结指纹门 | L2 | `"D:\systool\ComfyUI\.venv\Scripts\python.exe" tools\freeze-hash.py --check` |
| 语料静态差集 | L2 | `"D:\systool\ComfyUI\.venv\Scripts\python.exe" tools\corpus-run.py --check-only` |
| 语料执行（全量） | L2/L3 | `"D:\systool\ComfyUI\.venv\Scripts\python.exe" tools\corpus-run.py --ppc compiler\ppcx64.exe --rtl rtl\units\x86_64-win64` |
| i386 语料执行 | L2/L3 | `"D:\systool\ComfyUI\.venv\Scripts\python.exe" tools\corpus-run.py --ppc compiler\ppcross386.exe --rtl rtl\units\i386-win32` |
| 登记表语料列同步 | L3 | `"D:\systool\ComfyUI\.venv\Scripts\python.exe" tools\corpus-run.py --sync-registry` |
| hooks 一键挂载 | L2 | `tools\install-hooks.cmd` |
| 三代自举＋固定点 | L3 | `build.cmd` |
| i386 交叉编译器构建 | L3 | `crossbuild.cmd` |
| 同步窗口（每周一，M2 起） | L2 | `sync.cmd`（前置：工作树洁净） |
| 官方语料抽样基线 | L3 | `"D:\systool\ComfyUI\.venv\Scripts\python.exe" tools\baseline-run.py --ppc compiler\ppcx64.exe --rtl rtl\units\x86_64-win64 --target x86_64-win64` |
| 基线漂移比对 | L3 | 同上，末尾加 `--check`（i386 目标用 ppcross386＋i386-win32 RTL） |
| 度量快照 | L3 | `"D:\systool\ComfyUI\.venv\Scripts\python.exe" tools\metrics.py --write --planned-windows 2` |
| 推送远端（备份） | L2 | `git push origin sdd/engagement`（origin pushurl 已指 GitHub 直连；**须所有者逐次确认**，红线 7；网络为 DNS 抽签型，失败重试即可，见 results/d7-push-2026-12-10.md） |

> 注：i386 交叉维度已就绪（`compiler\ppcross386.exe`＋`rtl\units\i386-win32`；win64 宿主无 80 位 extended，构建依赖 `FPC_SOFT_FPUX80` 软仿真，见 crossbuild.cmd 注释）；oracle 文件以二进制语义入库（`.git/info/attributes` 已声明 `-text`，防止 autocrlf 改写字节）；本仓库 `core.autocrlf=true` 为系统级配置；旧“上游同步”命令已由 `sync.cmd` 一体化取代。

## 五、冲突优先级声明

与个人记忆、外部技能文件、会话提示冲突时，以本仓库文档为准。仓库内优先级：**AGENTS.md ＞ spec/（含冻结清单）＞ 根目录计划/概览文档 ＞ 上游 wiki**。

> AI生成
