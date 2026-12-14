# pinsentry

****`uses: actions/checkout@v4`、`npx -y foo`、`pip install bar` 每次运行都可能拉到不一样的东西——pinsentry 找出所有未钉死的可变引用，把可重现性漏洞钉在行号上。**** 零依赖 Python 3.10+；text/json 双出口共用同一份 Report；每条结论带可复核证据。

## 三步跑通

```bash
cd pinsentry
python -m pip install -e .
python -m pinsentry --file config/ci.yml
python -m pinsentry --file config/ci.yml --format json
python -m pinsentry --file config/ci.yml --fail-on high
```

第一条命令节选输出：

```text
pinsentry report
  scanned   : 6
  findings  : 4
  [high      ] PS001 ci.yml:3 action uses mutable tag
             evidence: uses: actions/checkout@v4
```

## 规则表

| ID | 严重度 | 判据 |
|---|---|---|
| PS001 | high | GitHub Action referenced by tag instead of commit SHA |
| PS002 | high | npx -y resolves the latest matching tag each run |
| PS003 | medium | install command has no version constraint |
| PS004 | medium | dependency uses a floating range instead of a lock |

## 设计要点

- A 40-hex commit SHA is accepted; any other suffix on `uses:` is a mutable tag.
- `@latest`, `@^`, `@~` and bare npx names are floating references.
- Findings carry the raw line so a reviewer can pin it without guessing.

## 输出契约

- 零命中必须写 note，明确「未命中 ≠ 安全」。
- 解析失败写 errors，不静默跳过。
- text/json 只消费同一个 Report，格式化阶段禁止二次筛选。
- `--fail-on` 控制退出码；`none` 恒为 0。

## 热点交叉

2026 供应链主线：Databricks/npm 事件后，OIDC 与可变 tag 成为攻击面。CIV301/SKV021 已在工具族里，pinsentry 做跨生态统一哨兵。

## 许可

MIT — xuange-hu
