# DataAdapter API Reference

## get_price(symbols, start_date, end_date, fields)

Retrieve daily price data for given symbols.

**Parameters:**
- `symbols`: list[str] — stock codes, e.g. ["000001.SZ", "600519.SH"]
- `start_date`: str — format "YYYY-MM-DD"
- `end_date`: str — format "YYYY-MM-DD"
- `fields`: list[str] — e.g. ["open", "high", "low", "close", "volume", "amount"]

**Returns:** pd.DataFrame with MultiIndex (date, symbol)

## get_factor(factor_name, symbols, start_date, end_date)

Retrieve pre-computed factor values.

**Parameters:**
- `factor_name`: str — registered factor name
- `symbols`: list[str]
- `start_date`, `end_date`: str

**Returns:** pd.DataFrame indexed by (date, symbol), single column with factor values
