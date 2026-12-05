# M5 特性切片就绪度结论（results/m5-readiness-2026-12-06.md）

> 计划 E5-2 产物。对照基准：官方 FPC_New_Features_Trunk（概览 §二.1，2026-12-05 拉取）×本地实测（HEAD de894115，2026-12-06，探针与 25 件切片语料全绿）。
> 三态定义：**可用**（正例全绿，特性完整落地）／**部分可用**（基础形态可用，已知缺陷阻断特定组合）／**不可用**（特性未落地）。

## 结论总表

| 切片 | 特性组 | 就绪度 | 依据 |
|---|---|---|---|
| S1 | if/case/try 表达式 | **可用** | `{$modeswitch statementexpressions}`；三形态正例全绿；官方 tstatementexpr1-39 在册 |
| S2 | 二元字面量/分隔符/is not/not in/NameOf | **可用** | 二元字面量默认可用（两模式）；is not/not in 需 reorderedoperators；NameOf/分隔符正例全绿 |
| S3 | 泛型常量参数＋前向声明 | **部分可用** | 常量参数（单/双参数、数组界）与前向声明基础形态正例全绿；**specialize×泛型过程类型组合被 #41219 阻断**（哨兵 tf0304）；**字面量×隐式特化错值 #41805**（tb42105 在册 RED）——与 M4 勘察预置项逐字对应 |
| S4 | 静态数组构造器/Align/IsConstValue/type of/Copy | **可用** | 五特性正例全绿；Align 为记录级 `end align N`（2 的幂，≤127） |
| S5 | 多 Helper/Attribute/扩展 RTTI/RTL | **可用** | multihelpers/带参 Attribute/`{$RTTI EXPLICIT}`+TypInfo 全绿；**注**：本基线 RTL 无 variants.ppu，运行期属性访问用变体无关 API（GetInt64Prop） |
| S6（stretch） | fpcres RC→RES 工具链 | **可用** | 直接源码编译（4 包源码路径）→ `-of res` 转换（STRINGTABLE→156B .res）→ PATH 发现 fpcres 后 `{$R}` 嵌入链接成功（程序运行 OK） |

## 逐切片实证记录

### S1 表达式三件套
- 开关：`statementexpressions`（globtype.pas 在册）；语法与官方测试 tstatementexpr12（if）、tstatementexpr1（case）、tstatementexpr26（try）一致；
- 正例：tf0101（`1 20`）、tf0102（`Bar`）、tf0103（`42 Error`——含除零异常路径）；
- 负例：tf0104（无开关→`Illegal expression`）、tf0105（分支类型混→`Incompatible types`）；
- 发现：概览所述三件套**全部已落地**（早期探针 p1 失败仅因缺开关）。

### S2 字面量与运算符
- 二元字面量 `%1010`：默认模式与 delphi 模式均可（超出 wiki 所述"Delphi 模式"范围，实测记录）；
- 分隔符 `1_000_000`/`%10_10`：需 `underscoreisseparator`；is not/not in：需 `reorderedoperators`；
- NameOf：system 内建（psystem.pas:117），`NameOf(s)`→`s`。

### S3 泛型常量参数＋前向声明（部分可用）
- 基础形态全绿：`generic TArr<T; const N: integer> = array[1..N] of T`（数组界）、双常量参数上下界、class 前向声明＋字段 specialize（tf0303）；
- 阻断项①：泛型过程类型参数中的 `specialize`（#41219）——哨兵 tf0304 拒绝态在册；
- 阻断项②：隐式特化字面量实参错值（#41805）——tb42105 在册 RED；
- 负例另含变量传常量参数（`Type identifier expected`）。

### S4 数组构造器与杂项
- 静态数组构造器 `a := [1, 2, 3]`：默认可用（arraytodynarray 开关与否均过）；
- Align：`end align 8` 记录级（需 advancedrecords；非法值 3/128/0 官方负测 talignrecbad1/3/4 佐证）；tf0402 布局 `16` 实测；
- IsConstValue：常量/变量判定 `TRUE FALSE`；type of：`sizeof(type of g)=4`；Copy 开数组：`Length(Copy(a))=3`。

### S5 多 Helper / Attribute / 扩展 RTTI
- 双 `type helper for LongInt` 并存（multihelpers）全绿；带参 `[TAttr(7)]` 挂类（delphi 模式）；
- `{$RTTI EXPLICIT PROPERTIES([vcPublished])}`+TypInfo GetInt64Prop 运行期读值 `42`；
- 负例：无 multihelpers 双 helper（`Forward declaration not solved`）、objfpc 前置属性语法（`Syntax error`）。

### S6 fpcres（stretch，工具链）
- 构建：fpmake 路线需未构建的 fpmkunit 链——**直接源码编译**（`fpcresbuild.cmd`：rtl units＋fcl-res/fcl-base/tplylib/rtl-objpas 四包源码 -Fu）；
- 转换：`fpcres -of res -o test.res test.rc`（STRINGTABLE）→156 字节 .res；
- 链路：编译器按名查找 fpcres.exe（PATH）→ `{$R 'test.res'}` 嵌入成功、程序运行 OK；
- 差距注记：`-FF` 全自动链路（RC 直编）依赖安装位布局（fpcres 在编译器旁/PATH），本地以 PATH 方式等价达成。

## 过程事件（工程留痕）

1. wiki 拉取超时（TLS）——就绪度对照退化为概览 §二.1（其本身源自 wiki，2026-12-05 拉取锚点在册）；
2. 早期探针误判 if 表达式不可用——官方测试 tstatementexpr1 的 case 语法暴露开关线索，更正结论（探针方法的自我修正实证）；
3. corpus-run 升级文本诊断匹配（annotation.md v1.1，规范 §9.1 一般级变更随提交留痕）——10 个负例经此机制全绿；
4. align 语法两次探针（字段级→记录级 `end align N`），variants 缺席改 GetInt64Prop——均如实记入规格环境注。

> AI生成
