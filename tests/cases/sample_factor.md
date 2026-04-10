# Factor: pv_diverge_20d (20日量价背离)

## Definition
过去20个交易日成交量变化率与价格变化率的相关系数取负。

## Formula
```
-corr(pct_change(volume, 20), pct_change(close, 20))
```

## Data Fields
- volume: 成交量
- close: 收盘价

## Parameters
- lookback: 20

## Reported Metrics
- IC_mean: 0.045
- ICIR: 0.52
- Backtest period: 2015-01 ~ 2024-06
- Rebalance: monthly
