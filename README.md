# tap-drill-chart

公制粗牙（及少量 UNC）常用底孔直径与近似牙型啮合率的小型查询工具。

Small Python CLI for common shop tap-drill diameters and approximate % thread engagement.

## Features / 功能

- 查询常见公制粗牙与少量 UNC 的常用底孔直径
- 用所选钻头直径估算近似啮合率

Look up common metric coarse (and a modest UNC set) tap-drill sizes.  
Estimate approximate percent thread engagement for a chosen drill.

## Formulas / 公式

常用近似（60° 螺纹的车间常用写法）：

```
% engagement ≈ (major_diameter − drill_diameter) / pitch × 100
```

**表中底孔尺寸为常见车间经验值，不能替代手册或标准。**  
**Chart sizes are common shop values, not a replacement for a handbook or standard.**

本工具不给出材料、涂层、丝锥类型的推荐。  
This tool does not recommend material, coating, or tap type.

## Requirements / 依赖

Python 3.9+ (stdlib only).

## Usage / 用法

```bash
python3 tap_drill_chart.py --thread M8x1.25
python3 tap_drill_chart.py --thread M10 --drill 8.6
python3 tap_drill_chart.py --thread 1/4-20
python3 tap_drill_chart.py --list
```

## Tests / 测试

```bash
python3 -m unittest discover -s tests -v
```

## License

MIT © 2026 Steven Yu
