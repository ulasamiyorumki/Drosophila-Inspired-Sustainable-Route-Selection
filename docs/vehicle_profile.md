# Vehicle Profile Used in Route Evaluation

## Selected vehicle

- Vehicle: Volkswagen Golf 1.5 eTSI 150 PS R-Line DSG
- Model year: 2026
- Fuel / powertrain: Petrol, 48 V mild hybrid
- Engine: 1,498 cc, four-cylinder
- Maximum power: 150 PS
- Transmission: 7-speed DSG

## Fuel-consumption data

| Data point | Consumption | Data type |
|---|---:|---|
| Combined | 5.4 L/100 km | 2026 model-page WLTP value |
| 90 km/h | 4.1 L/100 km | Independent road test for 2025 model |
| 120 km/h | 5.8 L/100 km | Independent road test for 2025 model |
| 140 km/h | 6.9 L/100 km | Independent road test for 2025 model |

The 90, 120, and 140 km/h values are not measurements of the 2026 model year. Values for 50, 70, 80, 100, and 110 km/h were not available in the selected test.

## Implementation rules

1. At exactly 90, 120, or 140 km/h, the route calculation uses the corresponding independent-test fuel-consumption value.
2. At all other speeds, it uses the combined WLTP average of 5.4 L/100 km as a clearly labelled fallback.
3. No interpolation or extrapolation is performed.
4. CO2 is calculated using the combined WLTP factor of 123 g/km. It is not presented as a speed-specific CO2 measurement.
5. The code stores the fuel-consumption source/type for each route step so the fallback can be distinguished from a measured-speed data point.

## Sources

- Doğuş Otomotiv (2026), Volkswagen Golf 1.5 eTSI 150 PS R-Line DSG model page: https://www.dogusoto.com.tr/volkswagen-golf-15-etsi-150-ps-r-line-dsg-f509c
- 1001cars (20 March 2025), independent highway fuel-consumption test: https://www.youtube.com/watch?v=_wVEBxWrgGo

Source note: the values and caveats above are taken from the project's supplied vehicle-profile PDF (`araçmaraç.pdf`).
