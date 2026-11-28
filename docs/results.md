# Battery arbitrage results

Cash and P&L are dollars per MW of battery power. DA strategies use oracle_da, RT-only uses oracle_rt, and combined dispatch uses oracle. Oracle shares require a positive matching oracle P&L. Partial years are reported at their observed value.

## Annual results

Each row is a calendar-year total in dollars per MW.

| hub | strategy | year | pnl_per_mw | benchmark | oracle_pnl_per_mw | share_of_oracle |
| --- | --- | --- | --- | --- | --- | --- |
| HB_HOUSTON | forecast_da | 2024 | 42,932.28 | oracle_da | 49,276.53 | 0.87 |
| HB_HOUSTON | forecast_da | 2025 | 29,565.49 | oracle_da | 35,871.12 | 0.82 |
| HB_HOUSTON | forecast_da_rt | 2024 | 49,631.06 | oracle | 122,804.80 | 0.40 |
| HB_HOUSTON | forecast_da_rt | 2025 | 32,784.95 | oracle | 92,267.50 | 0.36 |
| HB_HOUSTON | oracle | 2024 | 122,804.80 | oracle | 122,804.80 | 1.00 |
| HB_HOUSTON | oracle | 2025 | 92,267.50 | oracle | 92,267.50 | 1.00 |
| HB_HOUSTON | oracle_da | 2024 | 49,276.53 | oracle_da | 49,276.53 | 1.00 |
| HB_HOUSTON | oracle_da | 2025 | 35,871.12 | oracle_da | 35,871.12 | 1.00 |
| HB_HOUSTON | oracle_rt | 2024 | 61,119.23 | oracle_rt | 61,119.23 | 1.00 |
| HB_HOUSTON | oracle_rt | 2025 | 47,317.94 | oracle_rt | 47,317.94 | 1.00 |
| HB_HOUSTON | ranked_da | 2024 | 42,151.10 | oracle_da | 49,276.53 | 0.86 |
| HB_HOUSTON | ranked_da | 2025 | 29,603.38 | oracle_da | 35,871.12 | 0.83 |
| HB_HOUSTON | rt_only | 2024 | 44,659.93 | oracle_rt | 61,119.23 | 0.73 |
| HB_HOUSTON | rt_only | 2025 | 29,190.09 | oracle_rt | 47,317.94 | 0.62 |
| HB_NORTH | forecast_da | 2024 | 44,864.50 | oracle_da | 50,996.70 | 0.88 |
| HB_NORTH | forecast_da | 2025 | 33,071.54 | oracle_da | 38,833.44 | 0.85 |
| HB_NORTH | forecast_da_rt | 2024 | 52,193.41 | oracle | 125,924.21 | 0.41 |
| HB_NORTH | forecast_da_rt | 2025 | 35,423.65 | oracle | 99,180.53 | 0.36 |
| HB_NORTH | oracle | 2024 | 125,924.21 | oracle | 125,924.21 | 1.00 |
| HB_NORTH | oracle | 2025 | 99,180.53 | oracle | 99,180.53 | 1.00 |
| HB_NORTH | oracle_da | 2024 | 50,996.70 | oracle_da | 50,996.70 | 1.00 |
| HB_NORTH | oracle_da | 2025 | 38,833.44 | oracle_da | 38,833.44 | 1.00 |
| HB_NORTH | oracle_rt | 2024 | 62,981.97 | oracle_rt | 62,981.97 | 1.00 |
| HB_NORTH | oracle_rt | 2025 | 50,861.44 | oracle_rt | 50,861.44 | 1.00 |
| HB_NORTH | ranked_da | 2024 | 43,544.65 | oracle_da | 50,996.70 | 0.85 |
| HB_NORTH | ranked_da | 2025 | 33,042.98 | oracle_da | 38,833.44 | 0.85 |
| HB_NORTH | rt_only | 2024 | 47,069.37 | oracle_rt | 62,981.97 | 0.75 |
| HB_NORTH | rt_only | 2025 | 32,834.95 | oracle_rt | 50,861.44 | 0.65 |
| HB_WEST | forecast_da | 2024 | 50,607.20 | oracle_da | 58,101.99 | 0.87 |
| HB_WEST | forecast_da | 2025 | 35,349.58 | oracle_da | 43,250.79 | 0.82 |
| HB_WEST | forecast_da_rt | 2024 | 59,244.52 | oracle | 142,712.21 | 0.42 |
| HB_WEST | forecast_da_rt | 2025 | 38,905.43 | oracle | 107,673.51 | 0.36 |
| HB_WEST | oracle | 2024 | 142,712.21 | oracle | 142,712.21 | 1.00 |
| HB_WEST | oracle | 2025 | 107,673.51 | oracle | 107,673.51 | 1.00 |
| HB_WEST | oracle_da | 2024 | 58,101.99 | oracle_da | 58,101.99 | 1.00 |
| HB_WEST | oracle_da | 2025 | 43,250.79 | oracle_da | 43,250.79 | 1.00 |
| HB_WEST | oracle_rt | 2024 | 73,506.53 | oracle_rt | 73,506.53 | 1.00 |
| HB_WEST | oracle_rt | 2025 | 56,764.15 | oracle_rt | 56,764.15 | 1.00 |
| HB_WEST | ranked_da | 2024 | 50,216.56 | oracle_da | 58,101.99 | 0.86 |
| HB_WEST | ranked_da | 2025 | 35,352.11 | oracle_da | 43,250.79 | 0.82 |
| HB_WEST | rt_only | 2024 | 54,149.22 | oracle_rt | 73,506.53 | 0.74 |
| HB_WEST | rt_only | 2025 | 35,650.59 | oracle_rt | 56,764.15 | 0.63 |

## Equal-year average

Each calendar year receives equal weight. Oracle share is the ratio of mean totals.

| hub | strategy | pnl_per_mw_year | oracle_pnl_per_mw_year | years | share_of_oracle |
| --- | --- | --- | --- | --- | --- |
| HB_HOUSTON | forecast_da | 36,248.88 | 42,573.82 | 2 | 0.85 |
| HB_HOUSTON | forecast_da_rt | 41,208.01 | 107,536.15 | 2 | 0.38 |
| HB_HOUSTON | oracle | 107,536.15 | 107,536.15 | 2 | 1.00 |
| HB_HOUSTON | oracle_da | 42,573.82 | 42,573.82 | 2 | 1.00 |
| HB_HOUSTON | oracle_rt | 54,218.58 | 54,218.58 | 2 | 1.00 |
| HB_HOUSTON | ranked_da | 35,877.24 | 42,573.82 | 2 | 0.84 |
| HB_HOUSTON | rt_only | 36,925.01 | 54,218.58 | 2 | 0.68 |
| HB_NORTH | forecast_da | 38,968.02 | 44,915.07 | 2 | 0.87 |
| HB_NORTH | forecast_da_rt | 43,808.53 | 112,552.37 | 2 | 0.39 |
| HB_NORTH | oracle | 112,552.37 | 112,552.37 | 2 | 1.00 |
| HB_NORTH | oracle_da | 44,915.07 | 44,915.07 | 2 | 1.00 |
| HB_NORTH | oracle_rt | 56,921.71 | 56,921.71 | 2 | 1.00 |
| HB_NORTH | ranked_da | 38,293.81 | 44,915.07 | 2 | 0.85 |
| HB_NORTH | rt_only | 39,952.16 | 56,921.71 | 2 | 0.70 |
| HB_WEST | forecast_da | 42,978.39 | 50,676.39 | 2 | 0.85 |
| HB_WEST | forecast_da_rt | 49,074.98 | 125,192.86 | 2 | 0.39 |
| HB_WEST | oracle | 125,192.86 | 125,192.86 | 2 | 1.00 |
| HB_WEST | oracle_da | 50,676.39 | 50,676.39 | 2 | 1.00 |
| HB_WEST | oracle_rt | 65,135.34 | 65,135.34 | 2 | 1.00 |
| HB_WEST | ranked_da | 42,784.34 | 50,676.39 | 2 | 0.84 |
| HB_WEST | rt_only | 44,899.91 | 65,135.34 | 2 | 0.69 |

## Daily downside and concentration

Days are local delivery dates. Ex-top-five removes the five highest daily P&L values within each hub and strategy across the full sample.

| hub | strategy | days | negative_day_share | worst_day_pnl | total_pnl | ex_top_five_day_pnl | top_five_day_pnl |
| --- | --- | --- | --- | --- | --- | --- | --- |
| HB_HOUSTON | forecast_da | 731.00 | 0.02 | -41.92 | 72,497.77 | 60,534.81 | 11,962.96 |
| HB_HOUSTON | forecast_da_rt | 731.00 | 0.03 | -822.12 | 82,416.01 | 69,748.16 | 12,667.86 |
| HB_HOUSTON | oracle | 731.00 | 0.00 | 22.57 | 215,072.29 | 184,962.23 | 30,110.07 |
| HB_HOUSTON | oracle_da | 731.00 | 0.00 | 0.84 | 85,147.64 | 72,733.41 | 12,414.24 |
| HB_HOUSTON | oracle_rt | 731.00 | 0.00 | 0.00 | 108,437.17 | 90,715.28 | 17,721.89 |
| HB_HOUSTON | ranked_da | 731.00 | 0.03 | -42.56 | 71,754.48 | 59,774.59 | 11,979.88 |
| HB_HOUSTON | rt_only | 731.00 | 0.05 | -65.43 | 73,850.02 | 57,586.11 | 16,263.91 |
| HB_NORTH | forecast_da | 731.00 | 0.02 | -36.86 | 77,936.04 | 65,036.17 | 12,899.87 |
| HB_NORTH | forecast_da_rt | 731.00 | 0.02 | -750.90 | 87,617.06 | 74,004.04 | 13,613.02 |
| HB_NORTH | oracle | 731.00 | 0.00 | 22.03 | 225,104.74 | 192,492.64 | 32,612.10 |
| HB_NORTH | oracle_da | 731.00 | 0.00 | 0.65 | 89,830.14 | 76,667.98 | 13,162.16 |
| HB_NORTH | oracle_rt | 731.00 | 0.00 | 0.00 | 113,843.41 | 95,053.44 | 18,789.98 |
| HB_NORTH | ranked_da | 731.00 | 0.03 | -26.04 | 76,587.63 | 63,646.29 | 12,941.34 |
| HB_NORTH | rt_only | 731.00 | 0.05 | -51.08 | 79,904.32 | 63,040.36 | 16,863.96 |
| HB_WEST | forecast_da | 731.00 | 0.02 | -21.26 | 85,956.78 | 72,920.35 | 13,036.43 |
| HB_WEST | forecast_da_rt | 731.00 | 0.02 | -1,905.64 | 98,149.95 | 84,219.97 | 13,929.98 |
| HB_WEST | oracle | 731.00 | 0.00 | 29.06 | 250,385.72 | 217,959.31 | 32,426.41 |
| HB_WEST | oracle_da | 731.00 | 0.00 | 6.28 | 101,352.78 | 88,020.43 | 13,332.35 |
| HB_WEST | oracle_rt | 731.00 | 0.00 | 1.79 | 130,270.68 | 111,596.25 | 18,674.43 |
| HB_WEST | ranked_da | 731.00 | 0.02 | -21.26 | 85,568.67 | 72,532.08 | 13,036.59 |
| HB_WEST | rt_only | 731.00 | 0.05 | -49.33 | 89,799.81 | 72,767.16 | 17,032.65 |

## Seasonal results

Winter is December–February, spring March–May, summer June–August, and fall September–November. Totals are grouped by the calendar year of delivery.

| hub | strategy | year | season | da_cash | rt_cash | wear | net_pnl |
| --- | --- | --- | --- | --- | --- | --- | --- |
| HB_HOUSTON | forecast_da | 2024 | fall | 7,412.53 | 0.00 | 1,089.28 | 6,323.26 |
| HB_HOUSTON | forecast_da | 2024 | spring | 19,292.10 | 0.00 | 1,531.55 | 17,760.55 |
| HB_HOUSTON | forecast_da | 2024 | summer | 11,865.51 | 0.00 | 961.81 | 10,903.69 |
| HB_HOUSTON | forecast_da | 2024 | winter | 9,470.24 | 0.00 | 1,525.46 | 7,944.78 |
| HB_HOUSTON | forecast_da | 2025 | fall | 7,734.99 | 0.00 | 1,123.67 | 6,611.32 |
| HB_HOUSTON | forecast_da | 2025 | spring | 9,981.95 | 0.00 | 1,527.00 | 8,454.95 |
| HB_HOUSTON | forecast_da | 2025 | summer | 10,285.45 | 0.00 | 897.79 | 9,387.66 |
| HB_HOUSTON | forecast_da | 2025 | winter | 6,619.60 | 0.00 | 1,508.05 | 5,111.55 |
| HB_HOUSTON | forecast_da_rt | 2024 | fall | 7,412.53 | 2,471.72 | 1,166.07 | 8,718.18 |
| HB_HOUSTON | forecast_da_rt | 2024 | spring | 19,292.10 | 3,806.10 | 1,417.18 | 21,681.02 |
| HB_HOUSTON | forecast_da_rt | 2024 | summer | 11,865.51 | 465.49 | 997.41 | 11,333.59 |
| HB_HOUSTON | forecast_da_rt | 2024 | winter | 9,470.24 | -86.74 | 1,485.23 | 7,898.27 |
| HB_HOUSTON | forecast_da_rt | 2025 | fall | 7,734.99 | 1,156.33 | 1,232.15 | 7,659.18 |
| HB_HOUSTON | forecast_da_rt | 2025 | spring | 9,981.95 | 663.66 | 1,362.14 | 9,283.46 |
| HB_HOUSTON | forecast_da_rt | 2025 | summer | 10,285.45 | 468.89 | 1,076.65 | 9,677.69 |
| HB_HOUSTON | forecast_da_rt | 2025 | winter | 6,619.60 | 979.29 | 1,434.28 | 6,164.62 |
| HB_HOUSTON | oracle | 2024 | fall | 2,801.44 | 21,002.46 | 1,251.10 | 22,552.80 |
| HB_HOUSTON | oracle | 2024 | spring | 4,250.31 | 44,740.18 | 1,700.96 | 47,289.53 |
| HB_HOUSTON | oracle | 2024 | summer | 3,638.59 | 28,228.39 | 1,385.49 | 30,481.49 |
| HB_HOUSTON | oracle | 2024 | winter | 4,175.21 | 19,943.84 | 1,638.08 | 22,480.97 |
| HB_HOUSTON | oracle | 2025 | fall | 131.78 | 20,517.37 | 1,529.91 | 19,119.24 |
| HB_HOUSTON | oracle | 2025 | spring | 3,429.23 | 31,754.42 | 1,704.98 | 33,478.67 |
| HB_HOUSTON | oracle | 2025 | summer | 4,029.82 | 20,530.60 | 1,588.43 | 22,971.99 |
| HB_HOUSTON | oracle | 2025 | winter | 2,647.48 | 15,571.87 | 1,521.75 | 16,697.60 |
| HB_HOUSTON | oracle_da | 2024 | fall | 9,111.18 | 0.00 | 1,165.56 | 7,945.62 |
| HB_HOUSTON | oracle_da | 2024 | spring | 22,018.16 | 0.00 | 1,329.35 | 20,688.80 |
| HB_HOUSTON | oracle_da | 2024 | summer | 12,271.96 | 0.00 | 919.83 | 11,352.13 |
| HB_HOUSTON | oracle_da | 2024 | winter | 10,812.47 | 0.00 | 1,522.50 | 9,289.97 |
| HB_HOUSTON | oracle_da | 2025 | fall | 9,488.11 | 0.00 | 1,179.09 | 8,309.02 |
| HB_HOUSTON | oracle_da | 2025 | spring | 12,245.73 | 0.00 | 1,302.87 | 10,942.86 |
| HB_HOUSTON | oracle_da | 2025 | summer | 10,708.10 | 0.00 | 1,013.79 | 9,694.31 |
| HB_HOUSTON | oracle_da | 2025 | winter | 8,404.08 | 0.00 | 1,479.14 | 6,924.94 |
| HB_HOUSTON | oracle_rt | 2024 | fall | 0.00 | 12,806.60 | 1,251.10 | 11,555.50 |
| HB_HOUSTON | oracle_rt | 2024 | spring | 0.00 | 26,112.59 | 1,700.96 | 24,411.63 |
| HB_HOUSTON | oracle_rt | 2024 | summer | 0.00 | 16,561.95 | 1,385.49 | 15,176.46 |
| HB_HOUSTON | oracle_rt | 2024 | winter | 0.00 | 11,613.72 | 1,638.08 | 9,975.64 |
| HB_HOUSTON | oracle_rt | 2025 | fall | 0.00 | 12,454.90 | 1,529.91 | 10,924.99 |
| HB_HOUSTON | oracle_rt | 2025 | spring | 0.00 | 19,090.74 | 1,704.98 | 17,385.76 |
| HB_HOUSTON | oracle_rt | 2025 | summer | 0.00 | 12,771.57 | 1,588.43 | 11,183.14 |
| HB_HOUSTON | oracle_rt | 2025 | winter | 0.00 | 9,345.80 | 1,521.75 | 7,824.05 |
| HB_HOUSTON | ranked_da | 2024 | fall | 7,190.19 | 0.00 | 990.76 | 6,199.43 |
| HB_HOUSTON | ranked_da | 2024 | spring | 18,210.07 | 0.00 | 1,005.17 | 17,204.90 |
| HB_HOUSTON | ranked_da | 2024 | summer | 11,861.07 | 0.00 | 873.76 | 10,987.31 |
| HB_HOUSTON | ranked_da | 2024 | winter | 9,155.11 | 0.00 | 1,395.64 | 7,759.46 |
| HB_HOUSTON | ranked_da | 2025 | fall | 7,734.99 | 0.00 | 1,123.67 | 6,611.32 |
| HB_HOUSTON | ranked_da | 2025 | spring | 9,966.29 | 0.00 | 1,471.13 | 8,495.16 |
| HB_HOUSTON | ranked_da | 2025 | summer | 10,282.09 | 0.00 | 896.75 | 9,385.35 |
| HB_HOUSTON | ranked_da | 2025 | winter | 6,619.60 | 0.00 | 1,508.05 | 5,111.55 |
| HB_HOUSTON | rt_only | 2024 | fall | 0.00 | 9,667.65 | 1,166.07 | 8,501.58 |
| HB_HOUSTON | rt_only | 2024 | spring | 0.00 | 19,587.61 | 1,417.18 | 18,170.44 |
| HB_HOUSTON | rt_only | 2024 | summer | 0.00 | 13,110.27 | 997.41 | 12,112.85 |
| HB_HOUSTON | rt_only | 2024 | winter | 0.00 | 7,360.29 | 1,485.23 | 5,875.06 |
| HB_HOUSTON | rt_only | 2025 | fall | 0.00 | 8,929.09 | 1,232.15 | 7,696.94 |
| HB_HOUSTON | rt_only | 2025 | spring | 0.00 | 11,684.56 | 1,362.14 | 10,322.42 |
| HB_HOUSTON | rt_only | 2025 | summer | 0.00 | 7,668.04 | 1,076.65 | 6,591.39 |
| HB_HOUSTON | rt_only | 2025 | winter | 0.00 | 6,013.61 | 1,434.28 | 4,579.34 |
| HB_NORTH | forecast_da | 2024 | fall | 8,330.26 | 0.00 | 1,109.62 | 7,220.64 |
| HB_NORTH | forecast_da | 2024 | spring | 19,231.95 | 0.00 | 1,506.49 | 17,725.46 |
| HB_NORTH | forecast_da | 2024 | summer | 12,057.67 | 0.00 | 954.83 | 11,102.84 |
| HB_NORTH | forecast_da | 2024 | winter | 10,369.99 | 0.00 | 1,554.43 | 8,815.56 |
| HB_NORTH | forecast_da | 2025 | fall | 7,861.83 | 0.00 | 1,137.71 | 6,724.12 |
| HB_NORTH | forecast_da | 2025 | spring | 11,288.00 | 0.00 | 1,554.46 | 9,733.54 |
| HB_NORTH | forecast_da | 2025 | summer | 11,042.46 | 0.00 | 968.29 | 10,074.18 |
| HB_NORTH | forecast_da | 2025 | winter | 8,102.14 | 0.00 | 1,562.43 | 6,539.71 |
| HB_NORTH | forecast_da_rt | 2024 | fall | 8,330.26 | 3,379.59 | 1,242.73 | 10,467.12 |
| HB_NORTH | forecast_da_rt | 2024 | spring | 19,231.95 | 3,546.50 | 1,428.62 | 21,349.83 |
| HB_NORTH | forecast_da_rt | 2024 | summer | 12,057.67 | 489.58 | 990.78 | 11,556.47 |
| HB_NORTH | forecast_da_rt | 2024 | winter | 10,369.99 | -51.97 | 1,498.04 | 8,819.98 |
| HB_NORTH | forecast_da_rt | 2025 | fall | 7,861.83 | 1,266.28 | 1,238.51 | 7,889.60 |
| HB_NORTH | forecast_da_rt | 2025 | spring | 11,288.00 | 406.08 | 1,393.79 | 10,300.29 |
| HB_NORTH | forecast_da_rt | 2025 | summer | 11,042.46 | -61.72 | 1,067.81 | 9,912.93 |
| HB_NORTH | forecast_da_rt | 2025 | winter | 8,102.14 | 672.44 | 1,453.75 | 7,320.83 |
| HB_NORTH | oracle | 2024 | fall | 2,364.95 | 25,726.52 | 1,423.33 | 26,668.13 |
| HB_NORTH | oracle | 2024 | spring | 4,377.65 | 41,864.56 | 1,665.22 | 44,576.99 |
| HB_NORTH | oracle | 2024 | summer | 3,607.65 | 28,264.24 | 1,360.88 | 30,511.00 |
| HB_NORTH | oracle | 2024 | winter | 4,580.65 | 21,224.76 | 1,637.32 | 24,168.08 |
| HB_NORTH | oracle | 2025 | fall | 560.23 | 20,264.58 | 1,557.35 | 19,267.46 |
| HB_NORTH | oracle | 2025 | spring | 3,747.94 | 30,486.27 | 1,643.23 | 32,590.98 |
| HB_NORTH | oracle | 2025 | summer | 4,699.94 | 18,304.68 | 1,408.10 | 21,596.51 |
| HB_NORTH | oracle | 2025 | winter | 2,984.51 | 24,258.49 | 1,517.42 | 25,725.58 |
| HB_NORTH | oracle_da | 2024 | fall | 10,397.07 | 0.00 | 1,251.04 | 9,146.03 |
| HB_NORTH | oracle_da | 2024 | spring | 21,708.10 | 0.00 | 1,366.24 | 20,341.87 |
| HB_NORTH | oracle_da | 2024 | summer | 12,359.86 | 0.00 | 906.30 | 11,453.56 |
| HB_NORTH | oracle_da | 2024 | winter | 11,591.75 | 0.00 | 1,536.50 | 10,055.25 |
| HB_NORTH | oracle_da | 2025 | fall | 9,639.92 | 0.00 | 1,185.54 | 8,454.38 |
| HB_NORTH | oracle_da | 2025 | spring | 12,906.93 | 0.00 | 1,344.26 | 11,562.67 |
| HB_NORTH | oracle_da | 2025 | summer | 11,413.63 | 0.00 | 997.75 | 10,415.88 |
| HB_NORTH | oracle_da | 2025 | winter | 9,914.63 | 0.00 | 1,514.13 | 8,400.50 |
| HB_NORTH | oracle_rt | 2024 | fall | 0.00 | 15,474.13 | 1,423.33 | 14,050.80 |
| HB_NORTH | oracle_rt | 2024 | spring | 0.00 | 24,484.44 | 1,665.22 | 22,819.22 |
| HB_NORTH | oracle_rt | 2024 | summer | 0.00 | 16,578.16 | 1,360.88 | 15,217.28 |
| HB_NORTH | oracle_rt | 2024 | winter | 0.00 | 12,531.99 | 1,637.32 | 10,894.67 |
| HB_NORTH | oracle_rt | 2025 | fall | 0.00 | 12,451.02 | 1,557.35 | 10,893.67 |
| HB_NORTH | oracle_rt | 2025 | spring | 0.00 | 18,722.23 | 1,643.23 | 17,079.00 |
| HB_NORTH | oracle_rt | 2025 | summer | 0.00 | 11,827.50 | 1,408.10 | 10,419.40 |
| HB_NORTH | oracle_rt | 2025 | winter | 0.00 | 13,986.79 | 1,517.42 | 12,469.37 |
| HB_NORTH | ranked_da | 2024 | fall | 7,691.07 | 0.00 | 912.22 | 6,778.85 |
| HB_NORTH | ranked_da | 2024 | spring | 18,193.20 | 0.00 | 998.55 | 17,194.65 |
| HB_NORTH | ranked_da | 2024 | summer | 12,062.14 | 0.00 | 950.31 | 11,111.82 |
| HB_NORTH | ranked_da | 2024 | winter | 9,810.49 | 0.00 | 1,351.17 | 8,459.32 |
| HB_NORTH | ranked_da | 2025 | fall | 7,861.83 | 0.00 | 1,137.71 | 6,724.12 |
| HB_NORTH | ranked_da | 2025 | spring | 11,286.66 | 0.00 | 1,554.46 | 9,732.20 |
| HB_NORTH | ranked_da | 2025 | summer | 11,042.46 | 0.00 | 968.29 | 10,074.18 |
| HB_NORTH | ranked_da | 2025 | winter | 8,060.45 | 0.00 | 1,547.96 | 6,512.49 |
| HB_NORTH | rt_only | 2024 | fall | 0.00 | 11,769.22 | 1,242.73 | 10,526.49 |
| HB_NORTH | rt_only | 2024 | spring | 0.00 | 18,856.23 | 1,428.62 | 17,427.61 |
| HB_NORTH | rt_only | 2024 | summer | 0.00 | 13,456.90 | 990.78 | 12,466.12 |
| HB_NORTH | rt_only | 2024 | winter | 0.00 | 8,147.19 | 1,498.04 | 6,649.15 |
| HB_NORTH | rt_only | 2025 | fall | 0.00 | 9,111.22 | 1,238.51 | 7,872.71 |
| HB_NORTH | rt_only | 2025 | spring | 0.00 | 12,200.21 | 1,393.79 | 10,806.42 |
| HB_NORTH | rt_only | 2025 | summer | 0.00 | 7,476.01 | 1,067.81 | 6,408.20 |
| HB_NORTH | rt_only | 2025 | winter | 0.00 | 9,201.37 | 1,453.75 | 7,747.62 |
| HB_WEST | forecast_da | 2024 | fall | 9,938.18 | 0.00 | 1,158.53 | 8,779.65 |
| HB_WEST | forecast_da | 2024 | spring | 21,825.39 | 0.00 | 1,655.35 | 20,170.04 |
| HB_WEST | forecast_da | 2024 | summer | 12,864.59 | 0.00 | 980.33 | 11,884.26 |
| HB_WEST | forecast_da | 2024 | winter | 11,313.73 | 0.00 | 1,540.49 | 9,773.25 |
| HB_WEST | forecast_da | 2025 | fall | 8,618.34 | 0.00 | 904.30 | 7,714.03 |
| HB_WEST | forecast_da | 2025 | spring | 11,545.29 | 0.00 | 1,478.02 | 10,067.26 |
| HB_WEST | forecast_da | 2025 | summer | 11,375.25 | 0.00 | 872.79 | 10,502.46 |
| HB_WEST | forecast_da | 2025 | winter | 8,373.13 | 0.00 | 1,307.31 | 7,065.82 |
| HB_WEST | forecast_da_rt | 2024 | fall | 9,938.18 | 4,123.93 | 1,377.64 | 12,684.47 |
| HB_WEST | forecast_da_rt | 2024 | spring | 21,825.39 | 3,319.29 | 1,530.97 | 23,613.72 |
| HB_WEST | forecast_da_rt | 2024 | summer | 12,864.59 | 696.63 | 1,064.08 | 12,497.13 |
| HB_WEST | forecast_da_rt | 2024 | winter | 11,313.73 | 657.28 | 1,521.81 | 10,449.20 |
| HB_WEST | forecast_da_rt | 2025 | fall | 8,618.34 | 1,612.28 | 1,251.72 | 8,978.89 |
| HB_WEST | forecast_da_rt | 2025 | spring | 11,545.29 | 1,492.51 | 1,461.89 | 11,575.91 |
| HB_WEST | forecast_da_rt | 2025 | summer | 11,375.25 | 949.30 | 1,044.30 | 11,280.25 |
| HB_WEST | forecast_da_rt | 2025 | winter | 8,373.13 | 218.58 | 1,521.33 | 7,070.38 |
| HB_WEST | oracle | 2024 | fall | 2,377.59 | 31,873.55 | 1,637.31 | 32,613.83 |
| HB_WEST | oracle | 2024 | spring | 5,207.85 | 46,536.33 | 1,804.97 | 49,939.21 |
| HB_WEST | oracle | 2024 | summer | 3,586.04 | 30,608.78 | 1,644.57 | 32,550.25 |
| HB_WEST | oracle | 2024 | winter | 4,646.94 | 24,702.30 | 1,740.32 | 27,608.92 |
| HB_WEST | oracle | 2025 | fall | 510.49 | 22,668.36 | 1,658.40 | 21,520.46 |
| HB_WEST | oracle | 2025 | spring | 3,910.12 | 31,588.15 | 1,717.87 | 33,780.39 |
| HB_WEST | oracle | 2025 | summer | 4,077.85 | 20,840.83 | 1,606.53 | 23,312.15 |
| HB_WEST | oracle | 2025 | winter | 2,632.86 | 28,109.49 | 1,681.83 | 29,060.52 |
| HB_WEST | oracle_da | 2024 | fall | 12,934.40 | 0.00 | 1,364.35 | 11,570.04 |
| HB_WEST | oracle_da | 2024 | spring | 24,398.11 | 0.00 | 1,475.68 | 22,922.43 |
| HB_WEST | oracle_da | 2024 | summer | 13,338.68 | 0.00 | 980.21 | 12,358.47 |
| HB_WEST | oracle_da | 2024 | winter | 12,768.09 | 0.00 | 1,517.04 | 11,251.05 |
| HB_WEST | oracle_da | 2025 | fall | 10,862.49 | 0.00 | 1,154.56 | 9,707.93 |
| HB_WEST | oracle_da | 2025 | spring | 14,075.29 | 0.00 | 1,382.81 | 12,692.48 |
| HB_WEST | oracle_da | 2025 | summer | 12,027.61 | 0.00 | 981.25 | 11,046.36 |
| HB_WEST | oracle_da | 2025 | winter | 11,311.58 | 0.00 | 1,507.55 | 9,804.03 |
| HB_WEST | oracle_rt | 2024 | fall | 0.00 | 19,588.42 | 1,637.31 | 17,951.10 |
| HB_WEST | oracle_rt | 2024 | spring | 0.00 | 28,168.67 | 1,804.97 | 26,363.71 |
| HB_WEST | oracle_rt | 2024 | summer | 0.00 | 17,928.70 | 1,644.57 | 16,284.13 |
| HB_WEST | oracle_rt | 2024 | winter | 0.00 | 14,647.91 | 1,740.32 | 12,907.59 |
| HB_WEST | oracle_rt | 2025 | fall | 0.00 | 14,185.14 | 1,658.40 | 12,526.74 |
| HB_WEST | oracle_rt | 2025 | spring | 0.00 | 19,969.78 | 1,717.87 | 18,251.90 |
| HB_WEST | oracle_rt | 2025 | summer | 0.00 | 13,105.55 | 1,606.53 | 11,499.03 |
| HB_WEST | oracle_rt | 2025 | winter | 0.00 | 16,168.32 | 1,681.83 | 14,486.48 |
| HB_WEST | ranked_da | 2024 | fall | 9,705.22 | 0.00 | 1,110.24 | 8,594.98 |
| HB_WEST | ranked_da | 2024 | spring | 21,815.94 | 0.00 | 1,647.33 | 20,168.61 |
| HB_WEST | ranked_da | 2024 | summer | 12,863.59 | 0.00 | 978.38 | 11,885.21 |
| HB_WEST | ranked_da | 2024 | winter | 11,066.89 | 0.00 | 1,499.13 | 9,567.76 |
| HB_WEST | ranked_da | 2025 | fall | 8,620.87 | 0.00 | 904.30 | 7,716.57 |
| HB_WEST | ranked_da | 2025 | spring | 11,545.29 | 0.00 | 1,478.02 | 10,067.26 |
| HB_WEST | ranked_da | 2025 | summer | 11,375.25 | 0.00 | 872.79 | 10,502.46 |
| HB_WEST | ranked_da | 2025 | winter | 8,373.13 | 0.00 | 1,307.31 | 7,065.82 |
| HB_WEST | rt_only | 2024 | fall | 0.00 | 14,964.37 | 1,377.64 | 13,586.73 |
| HB_WEST | rt_only | 2024 | spring | 0.00 | 21,043.84 | 1,530.97 | 19,512.88 |
| HB_WEST | rt_only | 2024 | summer | 0.00 | 14,082.44 | 1,064.08 | 13,018.36 |
| HB_WEST | rt_only | 2024 | winter | 0.00 | 9,553.08 | 1,521.81 | 8,031.26 |
| HB_WEST | rt_only | 2025 | fall | 0.00 | 10,301.42 | 1,251.72 | 9,049.69 |
| HB_WEST | rt_only | 2025 | spring | 0.00 | 13,327.53 | 1,461.89 | 11,865.64 |
| HB_WEST | rt_only | 2025 | summer | 0.00 | 8,451.56 | 1,044.30 | 7,407.26 |
| HB_WEST | rt_only | 2025 | winter | 0.00 | 8,849.33 | 1,521.33 | 7,328.00 |

## Selected event windows

These totals describe fixed windows of local delivery dates.

| event | hub | strategy | da_cash | rt_cash | wear | net_pnl |
| --- | --- | --- | --- | --- | --- | --- |
| Winter Storm Heather (Jan 13–17, 2024) | HB_HOUSTON | forecast_da | 4,650.19 | 0.00 | 75.89 | 4,574.30 |
| Winter Storm Heather (Jan 13–17, 2024) | HB_HOUSTON | forecast_da_rt | 4,650.19 | -236.64 | 114.38 | 4,299.18 |
| Winter Storm Heather (Jan 13–17, 2024) | HB_HOUSTON | oracle | 4,214.88 | 2,996.89 | 103.76 | 7,108.01 |
| Winter Storm Heather (Jan 13–17, 2024) | HB_HOUSTON | oracle_da | 5,107.53 | 0.00 | 99.37 | 5,008.16 |
| Winter Storm Heather (Jan 13–17, 2024) | HB_HOUSTON | oracle_rt | 0.00 | 2,080.77 | 103.76 | 1,977.01 |
| Winter Storm Heather (Jan 13–17, 2024) | HB_HOUSTON | ranked_da | 4,650.19 | 0.00 | 75.89 | 4,574.30 |
| Winter Storm Heather (Jan 13–17, 2024) | HB_HOUSTON | rt_only | 0.00 | 1,309.16 | 114.38 | 1,194.78 |
| Winter Storm Heather (Jan 13–17, 2024) | HB_NORTH | forecast_da | 5,300.06 | 0.00 | 75.89 | 5,224.16 |
| Winter Storm Heather (Jan 13–17, 2024) | HB_NORTH | forecast_da_rt | 5,300.06 | -415.89 | 114.77 | 4,769.40 |
| Winter Storm Heather (Jan 13–17, 2024) | HB_NORTH | oracle | 4,699.82 | 3,207.57 | 95.14 | 7,812.25 |
| Winter Storm Heather (Jan 13–17, 2024) | HB_NORTH | oracle_da | 5,611.82 | 0.00 | 103.87 | 5,507.95 |
| Winter Storm Heather (Jan 13–17, 2024) | HB_NORTH | oracle_rt | 0.00 | 2,434.39 | 95.14 | 2,339.24 |
| Winter Storm Heather (Jan 13–17, 2024) | HB_NORTH | ranked_da | 5,300.06 | 0.00 | 75.89 | 5,224.16 |
| Winter Storm Heather (Jan 13–17, 2024) | HB_NORTH | rt_only | 0.00 | 1,471.90 | 114.77 | 1,357.13 |
| Winter Storm Heather (Jan 13–17, 2024) | HB_WEST | forecast_da | 5,396.63 | 0.00 | 75.89 | 5,320.74 |
| Winter Storm Heather (Jan 13–17, 2024) | HB_WEST | forecast_da_rt | 5,396.63 | -381.61 | 110.38 | 4,904.64 |
| Winter Storm Heather (Jan 13–17, 2024) | HB_WEST | oracle | 4,821.54 | 3,183.73 | 90.55 | 7,914.73 |
| Winter Storm Heather (Jan 13–17, 2024) | HB_WEST | oracle_da | 5,733.60 | 0.00 | 99.37 | 5,634.23 |
| Winter Storm Heather (Jan 13–17, 2024) | HB_WEST | oracle_rt | 0.00 | 2,469.76 | 90.55 | 2,379.21 |
| Winter Storm Heather (Jan 13–17, 2024) | HB_WEST | ranked_da | 5,396.63 | 0.00 | 75.89 | 5,320.74 |
| Winter Storm Heather (Jan 13–17, 2024) | HB_WEST | rt_only | 0.00 | 1,447.24 | 110.38 | 1,336.85 |
| RTC+B launch onward (Dec 5–31, 2025) | HB_HOUSTON | forecast_da | 1,265.84 | 0.00 | 436.39 | 829.44 |
| RTC+B launch onward (Dec 5–31, 2025) | HB_HOUSTON | forecast_da_rt | 1,265.84 | 335.26 | 403.11 | 1,197.99 |
| RTC+B launch onward (Dec 5–31, 2025) | HB_HOUSTON | oracle | 167.94 | 3,940.70 | 430.44 | 3,678.20 |
| RTC+B launch onward (Dec 5–31, 2025) | HB_HOUSTON | oracle_da | 1,796.90 | 0.00 | 379.01 | 1,417.89 |
| RTC+B launch onward (Dec 5–31, 2025) | HB_HOUSTON | oracle_rt | 0.00 | 2,240.77 | 430.44 | 1,810.33 |
| RTC+B launch onward (Dec 5–31, 2025) | HB_HOUSTON | ranked_da | 1,265.84 | 0.00 | 436.39 | 829.44 |
| RTC+B launch onward (Dec 5–31, 2025) | HB_HOUSTON | rt_only | 0.00 | 1,593.46 | 403.11 | 1,190.34 |
| RTC+B launch onward (Dec 5–31, 2025) | HB_NORTH | forecast_da | 1,541.53 | 0.00 | 436.39 | 1,105.14 |
| RTC+B launch onward (Dec 5–31, 2025) | HB_NORTH | forecast_da_rt | 1,541.53 | 348.14 | 395.76 | 1,493.91 |
| RTC+B launch onward (Dec 5–31, 2025) | HB_NORTH | oracle | 117.16 | 5,077.19 | 428.94 | 4,765.42 |
| RTC+B launch onward (Dec 5–31, 2025) | HB_NORTH | oracle_da | 2,021.90 | 0.00 | 387.50 | 1,634.40 |
| RTC+B launch onward (Dec 5–31, 2025) | HB_NORTH | oracle_rt | 0.00 | 2,744.08 | 428.94 | 2,315.14 |
| RTC+B launch onward (Dec 5–31, 2025) | HB_NORTH | ranked_da | 1,541.53 | 0.00 | 436.39 | 1,105.14 |
| RTC+B launch onward (Dec 5–31, 2025) | HB_NORTH | rt_only | 0.00 | 1,685.53 | 395.76 | 1,289.76 |
| RTC+B launch onward (Dec 5–31, 2025) | HB_WEST | forecast_da | 1,763.62 | 0.00 | 322.09 | 1,441.53 |
| RTC+B launch onward (Dec 5–31, 2025) | HB_WEST | forecast_da_rt | 1,763.62 | 582.79 | 433.45 | 1,912.96 |
| RTC+B launch onward (Dec 5–31, 2025) | HB_WEST | oracle | -95.64 | 6,867.75 | 487.93 | 6,284.19 |
| RTC+B launch onward (Dec 5–31, 2025) | HB_WEST | oracle_da | 2,653.94 | 0.00 | 417.46 | 2,236.48 |
| RTC+B launch onward (Dec 5–31, 2025) | HB_WEST | oracle_rt | 0.00 | 3,772.19 | 487.93 | 3,284.26 |
| RTC+B launch onward (Dec 5–31, 2025) | HB_WEST | ranked_da | 1,763.62 | 0.00 | 322.09 | 1,441.53 |
| RTC+B launch onward (Dec 5–31, 2025) | HB_WEST | rt_only | 0.00 | 2,442.64 | 433.45 | 2,009.19 |

## Matched daily comparisons

Differences sum matched local delivery dates. Combined dispatch minus RT-only isolates the DA commitment contribution when physical dispatch is identical. Ex-top-five excludes the five largest gains and ex-bottom-five the five largest losses in each paired comparison. Negative skew means rare large losses.

| hub | comparison | matched_days | incremental_pnl | positive_day_share | ex_top_five_incremental_pnl | ex_bottom_five_incremental_pnl | median_day | worst_day | best_day | skew |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| HB_HOUSTON | forecast_da_rt minus forecast_da | 731 | 9,918.24 | 0.67 | 5,778.79 | 12,422.17 | 3.98 | -1,030.84 | 2,107.15 | 9.59 |
| HB_NORTH | forecast_da_rt minus forecast_da | 731 | 9,681.01 | 0.66 | 5,513.38 | 12,454.34 | 5.19 | -973.69 | 2,468.03 | 12.54 |
| HB_WEST | forecast_da_rt minus forecast_da | 731 | 12,193.17 | 0.71 | 8,139.01 | 16,763.97 | 8.52 | -1,991.12 | 2,573.96 | 3.37 |
| HB_HOUSTON | forecast_da_rt minus rt_only | 731 | 8,565.99 | 0.63 | 1,252.24 | 17,614.67 | 15.41 | -3,691.36 | 2,207.21 | -4.02 |
| HB_NORTH | forecast_da_rt minus rt_only | 731 | 7,712.74 | 0.64 | 17.71 | 17,832.81 | 16.54 | -3,656.72 | 2,244.59 | -3.79 |
| HB_WEST | forecast_da_rt minus rt_only | 731 | 8,350.14 | 0.64 | 528.72 | 18,058.83 | 16.23 | -3,621.46 | 2,253.90 | -3.40 |

## Recourse-day attribution

Best and worst days rank real-time settlement less wear. The table also shows day-ahead cash and net P&L.

| hub | strategy | market_date | da_cash | rt_cash | wear | net_pnl | recourse_less_wear | recourse_day |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| HB_HOUSTON | forecast_da | 2024-01-06 | 34.73 | 0.00 | 9.49 | 25.24 | -9.49 | best |
| HB_HOUSTON | forecast_da | 2024-01-01 | 47.83 | 0.00 | 18.97 | 28.86 | -18.97 | worst |
| HB_HOUSTON | forecast_da_rt | 2024-11-17 | 83.29 | 2,107.15 | 9.49 | 2,180.96 | 2,097.67 | best |
| HB_HOUSTON | forecast_da_rt | 2025-04-07 | 227.69 | -1,036.96 | 12.86 | -822.12 | -1,049.82 | worst |
| HB_HOUSTON | oracle | 2024-05-08 | -3,684.89 | 11,904.58 | 16.75 | 8,202.94 | 11,887.83 | best |
| HB_HOUSTON | oracle | 2024-09-05 | 48.36 | 10.79 | 10.00 | 49.15 | 0.79 | worst |
| HB_HOUSTON | oracle_da | 2024-01-21 | 5.84 | 0.00 | 5.00 | 0.84 | -5.00 | best |
| HB_HOUSTON | oracle_da | 2024-04-08 | 206.21 | 0.00 | 28.46 | 177.75 | -28.46 | worst |
| HB_HOUSTON | oracle_rt | 2024-05-08 | 0.00 | 6,461.11 | 16.75 | 6,444.36 | 6,444.36 | best |
| HB_HOUSTON | oracle_rt | 2025-02-14 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | worst |
| HB_HOUSTON | ranked_da | 2024-01-06 | 34.73 | 0.00 | 9.49 | 25.24 | -9.49 | best |
| HB_HOUSTON | ranked_da | 2024-01-04 | 42.53 | 0.00 | 18.97 | 23.55 | -18.97 | worst |
| HB_HOUSTON | rt_only | 2024-05-08 | 0.00 | 5,424.27 | 12.99 | 5,411.29 | 5,411.29 | best |
| HB_HOUSTON | rt_only | 2024-01-15 | 0.00 | -34.58 | 30.85 | -65.43 | -65.43 | worst |
| HB_NORTH | forecast_da | 2024-01-13 | 34.91 | 0.00 | 9.49 | 25.43 | -9.49 | best |
| HB_NORTH | forecast_da | 2024-01-01 | 45.44 | 0.00 | 18.97 | 26.46 | -18.97 | worst |
| HB_NORTH | forecast_da_rt | 2024-11-17 | 95.51 | 2,469.16 | 10.61 | 2,554.06 | 2,458.55 | best |
| HB_NORTH | forecast_da_rt | 2025-04-07 | 241.76 | -979.80 | 12.86 | -750.90 | -992.66 | worst |
| HB_NORTH | oracle | 2024-05-08 | -3,692.09 | 11,946.97 | 15.63 | 8,239.25 | 11,931.34 | best |
| HB_NORTH | oracle | 2025-08-05 | 65.00 | 12.81 | 9.49 | 68.33 | 3.33 | worst |
| HB_NORTH | oracle_da | 2024-01-21 | 5.65 | 0.00 | 5.00 | 0.65 | -5.00 | best |
| HB_NORTH | oracle_da | 2024-04-08 | 211.17 | 0.00 | 28.46 | 182.71 | -28.46 | worst |
| HB_NORTH | oracle_rt | 2024-05-08 | 0.00 | 6,493.74 | 15.63 | 6,478.11 | 6,478.11 | best |
| HB_NORTH | oracle_rt | 2025-02-14 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | worst |
| HB_NORTH | ranked_da | 2024-01-13 | 34.91 | 0.00 | 9.49 | 25.43 | -9.49 | best |
| HB_NORTH | ranked_da | 2024-01-03 | 74.64 | 0.00 | 18.97 | 55.67 | -18.97 | worst |
| HB_NORTH | rt_only | 2024-05-08 | 0.00 | 5,427.80 | 14.24 | 5,413.56 | 5,413.56 | best |
| HB_NORTH | rt_only | 2024-02-27 | 0.00 | -32.59 | 18.49 | -51.08 | -51.08 | worst |
| HB_WEST | forecast_da | 2024-01-06 | 44.69 | 0.00 | 9.49 | 35.20 | -9.49 | best |
| HB_WEST | forecast_da | 2024-01-01 | 66.39 | 0.00 | 18.97 | 47.41 | -18.97 | worst |
| HB_WEST | forecast_da_rt | 2024-11-17 | 98.60 | 2,580.71 | 16.24 | 2,663.07 | 2,564.47 | best |
| HB_WEST | forecast_da_rt | 2025-01-15 | 104.45 | -1,996.11 | 13.99 | -1,905.64 | -2,010.09 | worst |
| HB_WEST | oracle | 2024-05-08 | -3,700.06 | 11,829.70 | 23.75 | 8,105.89 | 11,805.95 | best |
| HB_WEST | oracle | 2024-03-29 | 79.43 | 2.17 | 10.74 | 70.86 | -8.57 | worst |
| HB_WEST | oracle_da | 2024-01-07 | 21.63 | 0.00 | 9.49 | 12.14 | -9.49 | best |
| HB_WEST | oracle_da | 2024-04-08 | 250.32 | 0.00 | 28.46 | 221.86 | -28.46 | worst |
| HB_WEST | oracle_rt | 2024-05-08 | 0.00 | 6,438.55 | 23.75 | 6,414.80 | 6,414.80 | best |
| HB_WEST | oracle_rt | 2024-05-19 | 0.00 | 7.42 | 5.62 | 1.79 | 1.79 | worst |
| HB_WEST | ranked_da | 2024-01-06 | 44.69 | 0.00 | 9.49 | 35.20 | -9.49 | best |
| HB_WEST | ranked_da | 2024-01-01 | 66.39 | 0.00 | 18.97 | 47.41 | -18.97 | worst |
| HB_WEST | rt_only | 2024-05-08 | 0.00 | 5,447.78 | 21.22 | 5,426.56 | 5,426.56 | best |
| HB_WEST | rt_only | 2024-01-17 | 0.00 | -28.60 | 20.74 | -49.33 | -49.33 | worst |
