# Yield Share Anatomy

个人投资数据研究项目：基于 **YTSL（Purpose Tesla Yield Shares）**、TSLA 和 USD/CAD，复现历史总回报，审核数据质量，再研究市场环境表现。**研究与复现优先，不是交易信号，也暂不做网站。**

原研究默认固定快照：**2022-12-19 至 2026-11-20**（共 985 条 Purpose NAV 记录）。历史快照已提交到 Git，日常分析**无需联网下载**。

## 2026-12-11 更新：三方收益（Provisional）

新增 [2026-12-11 snapshot](data/snapshots/2026-12-11/) 与 [CDR snapshot](data/snapshots/2026-12-11-cdr-yahoo/)，现金分配单独版本化。官方 NAV 截至 12 月 10 日；12 月 11 日仅用 Yahoo YTSL.NE Close CAD 14.52 作为明确标记的 NAV proxy。旧版研究与默认路径不变。

最新文章数据见 [summary.json](research/validation/2026-12-11-provisional/summary.json) 和同目录 daily / annual / monthly CSV。离线重算并逐表核对：

```bash
uv run --locked pytest -q tests/test_refresh_2026_12_11.py
```

本次只更新三方收益，不重写旧的扩展研究或财务归因。详见 [source notes](research/validation/2026-12-11-refresh-source-notes.md)。

## 研究收尾（2026-11-30）

Phase 2A–2F 与 Phase 3A 已统一整合；不再根据两个期权持仓快照推断逐日交易。最终结论与证据边界见 [Final Research Report](research/FINAL_REPORT.md)，逐项主张见 [Evidence Ledger](research/evidence_ledger.csv)。

```bash
uv sync --locked
uv run --locked pytest -q
uv run --locked python -m yield_share_anatomy.final_audit
```

统一审计重算三方收益、汇率拆解、对冲/杠杆情景、风险匹配、持有期敏感性和财务归因，逐日对账并验证冻结输入哈希。输出位于 `outputs/final_audit/`，其中 `summary.json` 和 `wealth_daily.csv` 是原研究版本的统一数值来源。CDR 仍为已复现的 vendor 候选序列（历史回填未独立验证）；财务数据截至 2026-04-30，行情截至 2026-11-20。模型结果不代表真实期权损益归因。历史阶段报告保留原貌，若与最终报告的证据状态冲突，以最终报告为准。

## 快速开始

要求 Python 3.13、[uv](https://docs.astral.sh/uv/)；从项目根目录执行：

```bash
uv sync --locked
uv run --locked pytest -q
```

测试包含合成数据单元测试，以及**基于仓库内真实历史 CSV 的离线回归测试**。输入 SHA-256、官方收益对账、原始回报与市场价补充结果均会校验。

运行研究（顺序为：先主回报，再月度稳健性分析；其余对账可独立运行）：

```bash
uv run --locked python -m yield_share_anatomy.returns
uv run --locked python -m yield_share_anatomy.regimes
uv run --locked python -m yield_share_anatomy.nav
uv run --locked python -m yield_share_anatomy.benchmark
uv run --locked python -m yield_share_anatomy.market
```

所有新计算结果写入**被 Git 忽略的** `outputs/`；不会改写 `data/` 快照或已有研究证据。

## 文件结构

```text
yield_share_anatomy/                   # 可复用 Python 模块
  paths.py                             # 统一输入/输出路径
  fetch.py                             # 按需获取新数据，不参与离线日常研究
  returns.py                           # Phase 1 探索性总回报与 monthly regimes
  nav.py                               # Purpose 官方 NAV Total Return 对账
  benchmark.py                         # TSLA USD/CAD 与交易日日历检查
  market.py                            # Purpose / Yahoo Market Price 数据质量
  regimes.py                           # Market Regime 阈值敏感性
data/
  raw/purpose/                         # 浏览器下载的原始 Purpose CSV（不修改）
  snapshots/2026-11-20/                # 固定的 YTSL / TSLA / FX 标准化输入
  events/                              # 现金分配与 notional 事件
  reference/                           # Yahoo 对异常市场价的核查快照
tests/                                 # 合成数据 + 离线真实快照回归测试
research/
  baselines/2026-11-20/                # 此前已提交的研究产出原样归档
  validation/                          # 数据核验、历史结论与来源记录
docs/
  DATA.md                              # 输入、来源、复现与更新约定
  history/                             # 早期 Phase 0/1 文档，只供追溯
outputs/                               # 新计算结果（不入库）
```

## 已核实的范围与未解问题

- **NAV Total Return**：与 Purpose 截至 2026-10-30 的七组公开回报对账，7/7 符合预设诊断容差；2022-12-21 至 2026-11-20 NAV DRIP 约 **+120.4114%**。
- **TSLA CAD 基准**：同一比较区间约 **+164.5447%**；累计差距 **−44.1333 个百分点**。独立日历检查确认这一端点差值没有被旧共同日历过滤改变。
- **Market Price**：Purpose 原始文件有若干异常/缺失。Yahoo 证据支持五条衍生价格补充，两条暂不使用；原始 CSV 保持不变。旧 Market DRIP 仍为探索性结果，**不能与已对账的 NAV 路径等同**。
- **分配数据**：47 条现金分配记录中，2026 上半年 6 条已按发行方公告逐项核对；其他记录仍有来源核验限制，尤其 2023 年 notional 与 tax-factor 分类。月度 regime 与持有期敏感性已完成描述性验证，不能视为独立统计试验。

详情参见 [数据与复现说明](docs/DATA.md) 和 [2026-11-20 日历对账](research/validation/2026-11-20-calendar-audit.md)。

## 如何更新数据

**不要**直接覆盖 `data/snapshots/2026-11-20/`。如需下载最新行情，运行：

```bash
uv run --locked python -m yield_share_anatomy.fetch \
  --purpose-file data/raw/purpose/ytsl_2026-11-20.csv \
  --out outputs/fetch
```

这只更新临时工作区；想形成新的可审计快照，请按 [docs/DATA.md](docs/DATA.md) 的步骤另建日期目录并核验。Purpose 的 HTTP 429 可继续通过浏览器手动下载解决，避免自动密集重试。

### 验证 Market Regime 的每月收益

```bash
uv run --locked python -m yield_share_anatomy.monthly_validation
```

以独立 NAV / TSLA CAD 日历，逐月核对原有 46 个月的回报、月末日期和市场环境分类。结果保存于 `outputs/regime_validation/`；详情参见 [Market Regime Validation](docs/MARKET_REGIME_VALIDATION.md)。

### 历史收益敏感度 / Effective Beta

```bash
uv run --locked python -m yield_share_anatomy.exposure
```

计算 YTSL NAV DRIP 对 TSLA CAD 的带截距回归 Beta、上涨/下跌条件 Beta、63/126 区间滚动 Beta 和区块 Bootstrap 不确定性。结果保存在 `outputs/effective_beta/`，详情见 [研究方法](docs/EFFECTIVE_BETA.md)。

数值结果与不确定性分析参见 [2026-11-20 Effective Beta 研究记录](research/validation/2026-11-20-effective-beta.md)。

### Compounding & Log Wealth Anatomy

```bash
uv run --locked python -m yield_share_anatomy.compounding
```

用严格的对数恒等式拆解 YTSL NAV DRIP 与 TSLA CAD 的历史复利财富差距，输出逐区间与逐年贡献、二阶近似和独立终点核对。原始数据不变，新结果写入 `outputs/compounding/`。参见 [方法说明](docs/COMPOUNDING_ANATOMY.md) 和 [2026-11-20 研究记录](research/validation/2026-11-20-compounding.md)。

### Zero-cost Daily Leverage Counterfactual

```bash
uv run --locked python -m yield_share_anatomy.leverage
```

以 TSLA CAD 真实日线为基础，模拟每日再平衡 1.0×、1.1×、1.2× 的**零融资成本**反事实杠杆组合，再与独立 NAV DRIP 在相同日期比较。结果在 `outputs/leverage_counterfactual/`；参见 [研究方法](docs/LEVERAGE_COUNTERFACTUAL.md) 与 [2026-11-20 验证记录](research/validation/2026-11-20-leverage-counterfactual.md)。这些模型**不代表 YTSL 的真实期权或融资策略**。
