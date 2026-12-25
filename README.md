# pinsentry


[![ci](https://github.com/xuange-hu/pinsentry/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/xuange-hu/pinsentry/actions/workflows/ci.yml) [![v1](https://img.shields.io/badge/tag-v1-blue)](https://github.com/xuange-hu/pinsentry/releases/tag/v1)

**`uses: actions/checkout@v4`、`npx -y foo`、`pip install bar` 每次运行都可能拉到不一样的东西——pinsentry 找出所有未钉死的可变引用，把可重现性漏洞钉在行号上。** 零依赖 Python 3.10+；text/json 双出口共用同一份 Report；每条结论带可复核证据。

## 三步跑通

```bash
cd pinsentry
python -m pip install "pinsentry @ git+https://github.com/xuange-hu/pinsentry@v1"
python -m pinsentry --file config/ci.yml
python -m pinsentry --file config/ci.yml --format json
python -m pinsentry --file config/ci.yml --fail-on high
```

第一条命令输出：

```text
pinsentry report
  scanned   : 9
  findings  : 6
  [high    ] PS001 ci.yml:5 action uses mutable tag
             evidence: - uses: actions/checkout@v4
  [high    ] PS001 ci.yml:6 action uses mutable tag
             evidence: - uses: actions/setup-python@v5
  [high    ] PS002 ci.yml:7 npx without exact version
             evidence: - run: npx -y @scope/tool@latest build
  [medium  ] PS004 ci.yml:7 floating version range
             evidence: - run: npx -y @scope/tool@latest build
  [medium  ] PS003 ci.yml:8 unpinned package install
             evidence: - run: pip install requests flask
  [medium  ] PS004 ci.yml:9 floating version range
             evidence: - run: npm install lodash@^4.0.0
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
- `--fail-on` 控制 findings 退出码；`none` 对 findings 恒为 0；解析或 I/O 错误固定退出 2。

## 热点交叉

2026 供应链主线：Databricks/npm 事件后，OIDC 与可变 tag 成为攻击面。CIV301/SKV021 已在工具族里，pinsentry 做跨生态统一哨兵。

## 许可

MIT — xuange-hu
