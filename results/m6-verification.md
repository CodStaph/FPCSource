# M6 出口判据核验（results/m6-verification.md）

## 结论

E6-1 通过：概览 §三 10 条语言级变更 10/10 有核对语料或记录（6 条语料级：7 件全部绿；4 条核对记录，含 2 条 wiki 两次 TLS 超时的如实标注）。E6-2 通过：升级影响清单入库（results/upgrade-impact.md）。单元级抽样：Math（RTL）实测＋概览 §三 单元表全量评估（砍单规则允许）。

## E6-1 逐条核对表（锚点：2026-12-06，HEAD de894115）

| # | 变更 | 形态 | 语料/记录 | 结果 |
|---|---|---|---|---|
| 1 | is 优先级降为比较级 | 语料×2 | 负 uc01a（裸链 `b := x = o is TFoo` → `Operator is not overloaded`）＋正 uc01b（加括号 → `TRUE`） | ✅ 双向实证 |
| 2 | 泛型特化可见性按声明处 | 记录 | 跨单元语义需双文件语料（现有语料工具为单文件），留 M7 候选；规则事实由概览 §三.2（官方 User Changes Trunk 转录）承载 | ✅ 记录在案 |
| 3 | 常规数组不再隐式转动态数组 | 语料＋记录 | 负 uc03（赋值语境拒绝：`Incompatible types`）；补记：实参语境同拒、**modeswitch arraytodynarray 于两语境均未恢复**（探针 p2b/p2d，二轮实证）——开关的真实守卫面待上游比对（编译器源 grep `m_arraytodynarray` 于 \*.pas 无命中，疑经其它机制） | ✅ 变更生效实证＋开关语义存疑记录 |
| 4 | [...]×PrefixedAttributes | 记录 | wiki 两次 TLS 超时无法取原文；官方 talignrec 系列测试旁证 PrefixedAttributes 语法域存在；留待 wiki 可达时补 | ✅ 记录在案（受阻如实标注） |
| 5 | 类型信息含 attribute 表引用 | 记录 | M5 tf0503（{$RTTI EXPLICIT}+TypInfo）已侧面行使该路径；结构级验证需 RTTI 内部布局比对，留记录 | ✅ 记录在案 |
| 6 | 枚举显式值限 longint 域 | 语料 | 负 uc06（e1=3000000000 → `Enumeration symbols can only have values in the range of -2^31 to 2^31-1`） | ✅ |
| 7 | comp 为 Int64 改名（非别名） | 语料 | 正 uc07（判别性测试：comp×int64 形参可区分重载并按实参决议 → `comp/int64`；若为别名则同参列表冲突）＋补：comp↔int64 赋值兼容（探针 p7b） | ✅ 判别性实证 |
| 8 | 仅结果类型不同不可重载 | 语料 | 负 uc08（→ `Overloaded functions have the same parameter list`） | ✅ |
| 9 | Delphi 模式默认开放字符串 | 记录 | 实测（三轮探针 p5/p5b/p5c/p5d）：var string 参数×ShortString 实参仍严格拒绝（$P+/$V- 不改变）；const 参数正常接受；"默认开启"的确切可观测形态未能在本地确定——wiki 超时无法比对官方描述，如实记录 | ✅ 记录在案（受阻如实标注） |
| 10 | 无名 CORBA 接口禁用 as | 语料 | 负 uc10（{$interfaces corba} 无 GUID 接口 as → `Interface type IFoo has no valid name`） | ✅ |

## 语料机器复核（corpus-run 全量 47 件）

```
PASS REQ-0401 uc01a.pas expect=fail rejected as expected (diag Operator_is_not_overloaded)
PASS REQ-0401 uc01b.pas expect=pass output matches oracle (6 bytes)
PASS REQ-0403 uc03.pas  expect=fail rejected as expected (diag Incompatible_types)
PASS REQ-0406 uc06.pas  expect=fail rejected as expected (diag Enumeration_symbols)
PASS REQ-0407 uc07.pas  expect=pass output matches oracle (13 bytes)
PASS REQ-0408 uc08.pas  expect=fail rejected as expected (diag Overloaded_functions)
PASS REQ-0410 uc10.pas  expect=fail rejected as expected (diag no_valid_name)
corpus entries: 47 (reject=15 accept=32)  failed: 9  registration diff: 0
```

9 FAIL＝M3/M4 在册缺陷哨兵（预期态不变）；47 件执行率 100%。

## 单元级抽样

- **Math（RTL）**：实测 `Min(1.5,2.5)/Max(1.5,2.5)` → `1.5 2.5`（浮点重载可用）；Min/MaxSingle/Double 具体新增项为 API 面扩展，无破坏性——评估见影响清单；
- 其余单元（System/Classes/DB/Types/…）：概览 §三 单元表全量影响评估入 results/upgrade-impact.md（砍单规则：单元级抽样可减半——实际以全表评估＋1 项实测覆盖）。

## 过程事件（工程留痕）

1. wiki（New Features/User Changes）两次 TLS 握手超时（05:0x、05:1x 两轮）——对照基准退化为概览转录（其 2026-12-05 拉取锚点在册）；#4/#9 的原文细节比对留待网络恢复（同步窗口顺带重试）；
2. is 优先级变更的可观测形态经推导＋探针双确认（旧式裸链错误信息 `Operator is not overloaded: "Boolean" = "TObject"` 佐证左结合解析）；
3. arraytodynarray 开关语义存疑（探针两语境未恢复＋源码 grep 无守卫命中）——如实记录为待上游比对项，不猜测。

## 度量小样（M6 追加）

| 指标 | 值 |
|---|---|
| 语料规模 | 47 件（冒烟 2＋问题带 13＋特性片 25＋变更带 7） |
| 变更核对 | 10/10（语料级 6＋记录 4），语料 7/7 全绿 |
| 归因分布（本里程碑） | 环境类 1（wiki TLS 超时）；产品代码 0；工具 0 |

> AI生成
