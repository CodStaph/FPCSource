# 升级影响清单：FPC 3.2.2 → 3.3.1 trunk（results/upgrade-impact.md）

> 计划 M6/E6-2 产物。评估对象：本地既有 Lazarus 工程（以 PyMon 为标称样本——本机快速扫描 D:\、C:\ 根与 D:\systool 未命中其源码，故按模式级评估并附可直接执行的核对清单；源码可达后逐项替换为命中计数）。
> 判定基线：概览 §三（官方 User_Changes_Trunk 转录，2026-12-05）×本机 2026-12-06 实测（results/m6-verification.md）。

## 一、语言级变更 × 典型 Lazarus 工程影响

| # | 变更 | 影响概率 | 影响形态 | 核对 grep 模式（对工程源运行） |
|---|---|---|---|---|
| 1 | is 优先级 | **低-中** | `x = o is T` 裸链从可编译变为解析错（需加括号）；`o is T and y` 类混排同险 | `grep -rnE "\bis\s+\w+\s*=\s*" *.pas *.pp` 与 `grep -rnE "=\s*\w+\s+is\s+" *.pas` |
| 2 | 泛型特化可见性 | 低（PyMon 无泛型则零） | 跨单元访问声明处 private 成员从可见变不可见（重构需求） | `grep -rnE "specialize\s+\w+" *.pas`（命中处人工核对访问级别） |
| 3 | 静态→动态数组隐式转换移除 | **中**（如有 `array[N..M]` 传 `array of` 形参/赋值） | 原可编译代码报 Incompatible types（改 Copy() 或显式转型） | `grep -rnE ":\s*array\[.{1,15}\]\s+of" *.pas` 命中的变量再查其被传/赋值处 |
| 4 | [...]×PrefixedAttributes | 低 | 仅用了 `[...]` 指令子句的代码（罕见） | `grep -rnE "^\s*\[[^]]*\]\s*$" *.pas` |
| 5 | RTTI attribute 表 | 低 | 反射类代码的 TypeInfo 布局预期（罕见） | `grep -rn "TypeInfo\|PTypeInfo" *.pas` |
| 6 | 枚举值域 longint | 低 | 用了 >2^31-1 枚举显式值的代码（罕见） | `grep -rnE "=\s*[3-9]\d{9,}" *.pas` |
| 7 | comp 改名 | 低（Delphi 财务遗留代码才用 comp） | comp 重载/接口签名区分度变化（赋值仍兼容） | `grep -rn "\bcomp\b" *.pas` |
| 8 | 仅结果类型不可重载 | **低-中** | 两同名同参异返回函数对（尤其 interface/实现分离处）报重复 | `grep -rnE "function\s+\w+.*overload" *.pas`（人工比对参数列） |
| 9 | Delphi 开放字符串默认 | 低（objfpc 模式工程不受；实测 var 仍严格） | {$mode delphi} 工程的 string 参数语义（实测 const 接受、var 严格，待官方文本） | `grep -rn "mode delphi" *.pas` |
| 10 | 无名 CORBA as | 极低（PyMon 非接口框架类工程） | {$interfaces corba}+无 GUID 接口的 as 拒绝 | `grep -rn "interfaces corba" *.pas` |

**结论（模式级）**：典型 Delphi/Lazarus 应用（PyMon 形态：UI+进程监控+文件 IO）的最高风险项为 **#3（数组转换）与 #1（is 优先级）**；#8 次之；其余为低概率。三条均为编译期可见错误（非静默行为变更），升级后首轮全量编译即可暴露，修复成本为局部加括号/Copy() 改写。

## 二、单元级变更 × 影响评估（概览 §三 单元表全量）

| 单元/项 | 影响评估（对 PyMon 形态） |
|---|---|
| System：TVariantManager/文本缓冲/BasicEventCreate/字符串引用计数/内存管理器 | 仅使用 Variant 与自换内存管理器者受影响；PyMon 形态零命中预期 |
| System.UITypes：TRectF.Union 函数→过程 | 使用 Union 返回值者需改写（LCL 代码多为内部适配，应用层罕见） |
| OleVariant 64 位 | 行为扩展，非破坏 |
| Classes：TCollection.Move | PyMon 无集合类使用则零 |
| Math：Min/MaxSingle/Double | API 扩展，非破坏（实测浮点重载正常） |
| Random 生成器变更 | **行为变更**：以 RandSeed 复现序列的代码（如测试/抽样）数值序列改变——PyMon 若用 Random 做采样需重校 |
| Types：TPointF.operator* | 图形代码，PyMon 形态零 |
| DB/Windows/Cocoa/Daemon | PyMon 非数据库/跨平台 UI 守护形态，零命中预期 |

## 三、升级执行建议（对 PyMon 类工程）

1. 升级前：用 §一 的 grep 模式对源做静态扫描（命中即清单化）；
2. 升级后首轮编译：预期暴露 #1/#3/#8 类错误（编译期可见，逐处加括号/Copy()）；
3. 行为级复查：RandSeed 相关（§二 Random 项）与字符串截断边界（如涉 string[N]）；
4. 回归：以本仓库 tests/conformance（47 件）作编译器基线对照（9 件在册缺陷哨兵随上游修复状态翻转）。

> AI生成
