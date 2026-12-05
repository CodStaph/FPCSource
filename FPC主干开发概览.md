# FPC 主干开发概览：计划、新特性与已知问题

> 整理日期：2026-12-05
> 数据来源：本地仓库快照（`de894115`，2026-12-03）× 官方 Wiki（User Changes / New Features Trunk）× GitLab 官方问题跟踪器（fpc/source）
> 性质说明：本文档为本地参考资料，非上游仓库内容。

---

## 一、代码基线

| 项目 | 内容 |
|---|---|
| 版本 | **FPC 3.3.1 trunk（主干开发版）**，下一正式版的前身 |
| 来源 | `CodStaph/FPCSource`，为官方镜像 `fpc/FPCSource`（GitLab 只读镜像）的 fork，无自定义改动 |
| 本地 HEAD | `de894115`（2026-12-03，florian：x87 常量池优化，flds/fldl 替代 fldt） |
| 上游活跃度 | 主干每日多次提交（florian、Michaël Van Canneyt、Rika Ichinose 等），维护非常活跃 |
| 核心开发者的近期动向 | florian 专注于 x86 优化器与优化诊断（-vo 优化备注）；Michaël 消化 fcl-web/fcl-hash/RTL 修复；新提交持续关联回收 issue backlog |

---

## 二、开发计划：trunk 新特性方向

以下来自官方 `FPC_New_Features_Trunk` 文档（下版本主线规划，部分特性在发布前仍可能变动）。

### 1. 语言层新特性（重点）

| 特性 | 说明 |
|---|---|
| `if` 表达式 / 三元运算符 | 表达式语境下使用条件判断 |
| `case` 表达式 | 表达式语境下的多分支 |
| `try-except` 表达式 | 表达式语境下的异常捕获 |
| 函数引用与匿名函数 | Function References + Anonymous Functions（当前问题集中区，见第四节） |
| 泛型常量参数 | 泛型接受常量值参数 |
| 泛型前向声明 | generic 类型的 forward declaration |
| 自定义 Attribute | Delphi 风格自定义属性 |
| `volatile` / `noinline` intrinsic | 防止内存访问被优化器消除 / 禁止内联 |
| 每类型多 Helper | 同一类型可挂多个 active helper |
| Unicode RTL | RTL 全面 Unicode 化 |
| 扩展 RTTI | Extended RTTI |
| `NameOf()` | 取标识符名字符串 |
| `Is Not` / `Not In` | 新运算符组合 |
| Record 组合语法 | Record Composition（三种形式、名称冲突与限制规则待稳定） |
| 二进制字面量 | Delphi 模式（如 `%1010`） |
| 数字分隔符 | Digit Separator |
| 静态数组构造器 | Array constructors for static arrays |
| `Align` 修饰符 | 用于 record 定义对齐 |
| `IsConstValue` intrinsic | 编译期常量判断 |
| `Copy` 支持开数组参数 | — |
| 后代类型 Helper 可扩展类型别名 | Descendant type helpers extend type aliases |
| `Type Of` | — |

### 2. 新编译目标与后端（架构级重点）

- **LLVM 后端代码生成**（全新 codegen 路线）
- **基于 LLVM 的 AddressSanitizer（asan）** 支持
- **WebAssembly** 目标
- **Z80** 目标（复古/嵌入式）
- **PlayStation 1** 目标
- AArch64/ARM64：汇编块中不再支持 `{`-style 注释

### 3. 工具链

- `fpcres` 支持编译 RC → RES 文件（`-of rc`），编译器可经 `-FF` 使用之；**目标：新版本发布后取代 windres/gorc 成为默认**。

### 4. RTL / 包层面新特性

| 包/单元 | 内容 |
|---|---|
| System | Unicode RTL 体系下的字符串 / 内存管理选项扩展 |
| Classes | 线程命名（Naming of Threads） |
| Objects | `TRawByteStringCollection`、`TUnicodeStringCollection` |
| Classes/Streams | TStream 新增 RawByteString / UnicodeString 读写方法 |
| Free Vision / Video / Keyboard | 全面 Unicode 支持（输出与键盘输入） |
| 新包 | `fcl-fpterm`（终端）、`libjack`（音频） |
| Darwin/macOS | 支持 Dwarf 回溯符号化 |

---

## 三、破坏性变更（User Changes Trunk，升级必读）

官方 `User_Changes_Trunk` 完整清单。升级到下版本（3.4/4.0）编译既有代码前，请逐项核对。

### 语言变更

1. **`is` 运算符优先级改变**：由乘除级降为比较级（原为 bug #35909）。补救：在需要处加括号。
2. **泛型特化的成员可见性**：按泛型**声明处**判定，不再是使用处（Delphi 兼容 + 原 bug）。补救：重构代码满足新规则。

### 实现变更

3. **常规数组不再自动转换为动态数组**：FPC/ObjFPC 模式下默认关闭隐式转换。原因：隐式转换产生临时值，被调方对内容的修改在调用方不可见，存在语义陷阱。
4. `[...]` 指令子句在 modeswitch `PrefixedAttributes` 下不可用。
5. 类型信息中包含 attribute 表引用。
6. **枚举显式值限定 `low(longint)..high(longint)`**。
7. **`comp` 成为 `Int64` 的类型改名（rename）而非别名**。
8. 仅结果类型不同的例程不再视为可重载。
9. Delphi 模式默认开启开放字符串（Open Strings）模式。
10. 无名称的 CORBA/raw 接口不能再用 `as` 运算符。

### 单元级变更（摘要）

| 单元/包 | 变更 |
|---|---|
| System | `TVariantManager` 调整；文本文件输出缓冲；Windows 上 `BasicEventCreate` 返回类型变化；字符串引用计数语义；内存管理器选项 |
| System.UITypes | `TRectF.Union` 由函数改为过程 |
| OleVariant | 支持 64 位值 |
| Classes | `TCollection.Move` |
| Math | `Min/MaxSingle/Double` |
| 随机数 | Random 生成器变更 |
| Types | `TPointF.operator *` |
| CocoaAll | CoreImage 框架链接方式 |
| DB | `TMSSQLConnection` 改用 TDS 7.3；`TFieldType` 新增类型；`TSQLite3Connection` 字符串字段行为 |
| DaemonApp | `TDaemonThread`、`TDaemon` 变更 |
| FileInfo / Sha1 / Image(freetype) | 文本边界含轴承与不可见字符等 |
| Generics.Collections & Defaults | 适配新语言特性 |
| Windows | locale/代码页/日期时间格式枚举回调返回类型变更 |
| fpviews / activex.pp / jwaactivex.pas | 相关调整 |

---

## 四、已知问题

### 1. 官方跟踪器现状（GitLab `freepascal.org/fpc/source`）

- 开放 issue 总数：**约 1,418 个**
- 抽样 1,000 个开放 issue 的标签分布（前 15）：

| 数量 | 标签 | 解读 |
|---|---|---|
| 922 | Category::Compiler | 编译器类占绝对多数 |
| 151 | generics | **泛型为历史重灾区**，且与新特性（常量参数/前向声明）开发同步暴露问题 |
| 129 | Version::3.3.1 | 主干新引入 |
| 44 / 39 | Version::3.0.4 / 3.2.0 | 遗留版本问题 |
| 37 | Severity::Feature | 功能请求 |
| 33 | internal error | 编译器内部错误（用户无法绕过） |
| 18 / 16 | Category::Packages / RTL | 包与运行时库 |
| 15 | anonymous functions | 新特性伴生问题 |
| 12 | LLVM | 新后端伴生问题 |
| 11 | Target::OS/2 | 遗留平台 |
| 10 | function references | 新特性伴生问题 |
| 8 | Category::Textmode IDE | 文本 IDE |

**热点结论**：问题集中在三处 —— ①泛型 ②高级优化路径（`-O3`）③ 新特性（匿名函数 / 函数引用 / LLVM 后端）。

### 2. 近期最新报告（#42162–#42181，2026-12 初，几乎全为优化器问题）

| Issue | 标题摘要 |
|---|---|
| #42180 | i386 `-O3`：Int64 乘法后 Internal error 2014011604 |
| #42179 | i386 `-O3`：含局部临时量的 Int64 表达式 Internal error 200204021 |
| #42178 | fcl-http3 包由 Z.ai 审计 |
| #42175 | x86_64：AMD CPU 上某循环 `-O3` 比 `-O2` 慢 72% |
| #42174 | ARM：乘以常量 `-(2^n+1)`（n=15..30）结果错误 |
| #42173 | `Str(x:12,s)` 到 `string[8]` 时 `-O3` 与 `-O2` 文本不一致 |
| #42172 | case 标签范围起点为负时的 Internal error 200706091 |
| #42171 | 内联函数中的比较忽略类型转换，结果错误 |
| #42170 | 32 元素集合的 `[x]+[x..y]` 报 "Variable identifier expected" |
| #42165 | 包：`TVersionInfo.Load` 句柄类型错误导致截断 |
| #42164 | 包：`rtti.pp` 编到 msdos（far 指针）目标失败 |
| #42162 | `-O2`：尾递归消除破坏带默认参数的递归例程 |

### 3. 仓库内模块级 TODO

| 位置 | 内容 |
|---|---|
| `packages/fcl-report/todo.txt` | 子报表、交叉表元素、去 Windows freetype 依赖、导出句柄提前挂载、脚本支持、恢复 XML 读写 |
| `packages/ide/TODO.txt` | 文本 IDE 一批问题：tab 前导行反缩进失效、无扩展名文件无法经打开对话框打开、`locatefile` 始终返回空致 RTE 3、光标移动行为与 TP IDE 不一致等 |
| `packages/ptc/docs/TODO.txt` | macOS 平台支持为主：鼠标输入、OpenGL、全屏/可调窗口、鼠标抓取、事件类型扩展、hermes 线程安全、DOS 计时改进等 |
| `.gitlab-ci.yml` | gdbint 包在 musl 下无法编译（缺 libgdb.a），Alpine 测试配置 `allow_failure: true` |
| `compiler/` 源内 | 51 个文件含 TODO、9 个含 FIXME（分散于各目标代码生成器） |

### 4. CI 体系现状

GitLab CI 三阶段流水线：build compiler → build（zipinstall）→ test（全量测试 + junit 报告），覆盖 Alpine/Debian/Ubuntu × x86_64/aarch64；bootstrap 编译器为 FPC 3.2.2（`spec.inputs.fpc_version` 默认值）。Alpine（musl）测试整组允许失败，反映 musl 支持尚不完备。

---

## 五、与本地环境的关联提醒

1. 本机安装的 **FPC 3.2.2 正是官方 CI 的 bootstrap 版本**，与这份 3.3.1 源码构成合法的自举组合（以 3.2.2 编译 3.3.1 源码）。
2. **3.3.1 属开发版，不建议用于生产构建**，尤其 `-O3` 优化路径与泛型新特性当前最不稳定（见第四节）。
3. 本地为浅克隆（`--depth 1`），仅含最新一版快照；做版本对比或历史追溯前需先 `git fetch --unshallow`（建议走 gh-proxy 镜像，耗时较长）。
4. `origin` 指向镜像地址 `https://gh-proxy.com/https://github.com/CodStaph/FPCSource.git`，后续 `git pull` 自动走镜像。
5. 编译本仓库注意事项（本机经验）：重编译 FPC 须走 cmd 直接调用 `ppcx64.exe`，PowerShell 5.1 会拆坏 `-FE.` 与多个 `-FU` 参数。

---

## 附：信息来源

- 本地仓库：`D:\systool\FPCSource`（HEAD `de894115`，2026-12-03）
- 官方新特性：https://wiki.freepascal.org/FPC_New_Features_Trunk
- 官方用户变更：https://wiki.freepascal.org/User_Changes_Trunk
- 官方问题跟踪器：https://gitlab.com/freepascal.org/fpc/source（开放 issue 计数与标签统计经 GitLab API 于 2026-12-05 拉取）
- 上游提交动态：GitHub API `fpc/FPCSource`（只读镜像）

> AI生成
