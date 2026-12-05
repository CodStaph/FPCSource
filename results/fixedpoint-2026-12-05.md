# M1 固定点证据（results/fixedpoint-2026-12-05.md）

## 结论

E1-2 通过（超出官方判定语义）：三代自举链收敛于**全字节级固定点**——ppc2.exe、ppc3.exe、ppcx64.exe 三者 SHA-256 完全一致，无需动用官方 `cmp -i218` 的前 218 字节豁免。

## 测量锚点

- 日期：2026-12-05
- 源基线：仓库 HEAD `de894115`（2026-12-03，florian）
- bootstrap：FPC 3.2.2（`D:\systool\Lazarus4.8\fpc\3.2.2\bin\x86_64-win64\ppcx64.exe`，官方 CI 同版）
- 命令：`build.cmd`（内含 `make cycle FPC=<bootstrap>` ＋ `cmp -i218` ＋ `certutil -hashfile`）
- 构建日志：`results/logs/make-cycle-2026-12-05.log`（2793 行 652,762 字节，退出码 0，完整归档）
- 构建窗口：22:19:11 – 22:21:30（本地），全程约 2.5 分钟

## 三代编译链（make cycle 实际执行序列，日志行号）

| 级 | 编译命令（摘） | 产物 | 大小 | 完成时间 |
|---|---|---|---|---|
| stage1 | `…3.2.2/bin/x86_64-win64/ppcx64.exe … -o…/ppc1.exe pp.pas`（日志 L1393） | ppc1.exe | 5,014,528 | 22:19:43 |
| stage2 | `…compiler/ppc1.exe … -o…/ppc2.exe pp.pas`（L2641） | ppc2.exe | 7,224,682 | 22:20:36 |
| stage3 | `…compiler/ppc2.exe … -o…/ppcx64.exe pp.pas`（L2728，随后 MOVE 为 ppc3.exe） | ppc3.exe | 7,224,682 | 22:21:13 |

每级之间按 cycle 语义重建 RTL（rtl/units/x86_64-win64/system.ppu 重建于 22:20:43，由 ppc2 编译）；
第 4 级 `next` 判定 `ppc2.exe and ppc3.exe are equal`（日志 L2740）→ ppcx64.exe 为 ppc3 的字节副本。

## 固定点比对

```
=== M1 FIXEDPOINT (official): cmp -i218 ppc3.exe ppcx64.exe ===
FIXEDPOINT OK: ppc3.exe and ppcx64.exe identical after first 218 bytes
=== fc /b ppc3.exe ppcx64.exe ===
FC: no differences encountered
```

| 产物 | SHA-256（全文件） | 尾段(偏移 218 起) SHA-256 |
|---|---|---|
| compiler/ppc2.exe | `3a3eb1e41e13826f3c3824e34fc2ed35df3e7bab9a0ec6c02181379d42f57e27` | `ac99e81a…c0e38b9f` |
| compiler/ppc3.exe | `3a3eb1e41e13826f3c3824e34fc2ed35df3e7bab9a0ec6c02181379d42f57e27` | `ac99e81a…c0e38b9f` |
| compiler/ppcx64.exe | `3a3eb1e41e13826f3c3824e34fc2ed35df3e7bab9a0ec6c02181379d42f57e27` | `ac99e81a…c0e38b9f` |

- 前 218 字节区间差集实测为空（ppc2 vs ppc3 逐字节核对）——PE 时间戳未漂移，本机构建为确定性输出；
- 新编译器自报版本：`compiler\ppcx64.exe -iV` → **3.3.1**。

## 残余风险

1. 固定点结论绑定当前 HEAD（de894115）与当日 RTL `-DD2026/12/05` 日期宏：上游同步后须按同步窗口重跑 build.cmd 复验（处置：M2 周节奏固定项）；
2. utils 子目标（ppudump 等）以新编译器构建成功但未单独验收（处置：属基线附属物，非 M1 出口判据，M2 回归基线时一并覆盖）。

> AI生成
