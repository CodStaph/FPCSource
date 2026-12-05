# M0 钩子拦截证据（results/m0-hook-proof.md）

## 结论

E0-4 通过：commit-msg 钩子对两类故意违规提交均实施拦截（block），未产生任何提交，暂存区保持。

## 测量锚点

- 日期：2026-12-05
- 仓库 HEAD（测试前后不变）：`de894115`
- 钩子：`.git/hooks/commit-msg`（由 `tools/install-hooks.cmd` 自 `tools/hooks/commit-msg` 安装，2026-12-05）
- 测试分支：`sdd/engagement`
- 捕获方式：PowerShell 5.1 `git commit -F <file> 2>&1`（NativeCommandError 外壳为 PS 对 stderr 的包装，非 git 故障）

## 拦截 1：首行不符合分轨格式

- 命令：`git commit -F .temp/badmsg1.txt`
- 消息内容：`update`
- 钩子输出：`BLOCK(commit-msg): first line must be '<Mile> <type>(<scope>): <desc>', e.g. 'M0 docs(spec): ...'`
- 退出码：`1`
- 结果：提交被拒绝，HEAD 保持 `de894115`

## 拦截 2：文档轨缺 Spec-Id trailer

- 命令：`git commit -F .temp/badmsg2.txt`
- 消息内容：`M0 docs(spec): probe track trailer rule`
- 钩子输出：`BLOCK(commit-msg): doc track requires 'Spec-Id:' trailer`
- 退出码：`1`
- 结果：提交被拒绝，HEAD 保持 `de894115`

## 后验

- `git log --oneline -1` → `de894115`（无新提交产生）
- `git rev-list origin/main..main --count` → `0`（E0-5 同批确认）
- 暂存内容完好，随后以合法三轨格式提交（见 `git log` M0 三笔提交）

> AI生成
