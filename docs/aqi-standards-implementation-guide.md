# AQI Standards Implementation Guide

**Author**: Technical Research
**Date**: 2025-02-15
**Status**: Implementation Ready

---

## Executive Summary

Three primary AQI standards supported:
- **US EPA AQI**: 0-500 scale, 6 categories, piecewise-linear interpolation
- **EU CAQI**: 0-100 scale, 5 categories, sub-index maximum method
- **WHO Guidelines**: Reference thresholds (non-indexed), 2021 standards

**Composite Index Strategy**: Use worst-pollutant method (maximum) for all standards.

---

## 1. US EPA AQI (2024 Updated Standard)

### Calculation Formula
```
Ip = ((IHi - ILo) / (BPHi - BPLo)) × (Cp - BPLo) + ILo

Where:
  Ip   = Index for pollutant p
  Cp   = Truncated concentration of pollutant p
  BPHi = Breakpoint ≥ Cp
  BPLo = Breakpoint ≤ Cp
  IHi  = AQI value @ BPHi
  ILo  = AQI value @ BPLo
```

### Categories & Colors
| AQI Range | Category | Color | Health Message |
|-----------|----------|-------|-----------------|
| 0-50 | Good | Green | Air quality satisfactory, little/no risk |
| 51-100 | Moderate | Yellow | Acceptable; minor health concern for sensitive groups |
| 101-150 | Unhealthy for Sensitive Groups | Orange | Sensitive groups may experience effects; general public unaffected |
| 151-200 | Unhealthy | Red | Everyone may experience effects; sensitive groups worse |
| 201-300 | Very Unhealthy | Purple | Health alert; serious effects expected |
| 301-500 | Hazardous | Maroon | Emergency conditions; entire population affected |

### Breakpoints (May 2024 Update)
PM2.5 "Good" threshold reduced from 12→9 µg/m³. Reference concentrations at AQI=500:
- **O₃** (1-hr): 0.604 ppm
- **PM2.5** (24-hr): 325.4 µg/m³
- **PM10** (24-hr): 604 µg/m³
- **NO₂** (1-hr): 2049 ppb
- **SO₂** (1-hr): 1004 ppb
- **CO** (ppm): 50.4 ppm

**Detailed breakpoints table**: Refer to [EPA Technical Assistance Document](https://document.airnow.gov/technical-assistance-document-for-the-reporting-of-daily-air-quailty.pdf)

### Composite Index
```
AQI = MAX(Ip_O3, Ip_PM2.5, Ip_PM10, Ip_NO2, Ip_SO2, Ip_CO)
```

---

## 2. EU CAQI (Common Air Quality Index)

### Calculation Formula
Sub-indices calculated via **linear interpolation** between class borders; final CAQI = **maximum sub-index**.

```
Sub-index(pollutant) = linear_interpolate(concentration, breakpoint_table)
CAQI = MAX(sub_index_NO2, sub_index_PM10, [sub_index_O3], [sub_index_PM2.5], ...)
```

### Categories & Ranges
| CAQI Range | Category | Description |
|------------|----------|-------------|
| 0-25 | Very Low | Excellent air quality |
| 25-50 | Low | Good air quality |
| 50-75 | Medium | Moderate air quality |
| 75-100 | High | Poor air quality |
| >100 | Very High | Very poor air quality |

### Mandatory Components
- **Roadside**: NO₂, PM10
- **Background**: NO₂, PM10, O₃
- **Optional**: PM2.5, SO₂, CO

### Composite Index Method
Maximum sub-index determines final CAQI (worst-pollutant approach).

**Breakpoint details**: [CAQI Documentation](https://docs.bettair.city/caqi/) (specific concentration thresholds vary by pollutant and version)

---

## 3. WHO Air Quality Guidelines (2021)

### Reference Standard (Non-Indexed)
WHO provides guideline values for health impact assessment, not a composite index. Key thresholds:

| Pollutant | Annual Mean | 24-Hour Mean | 8-Hour Mean | 1-Hour Mean |
|-----------|-------------|--------------|-------------|-------------|
| **PM2.5** | 5 µg/m³ | 15 µg/m³ | - | - |
| **PM10** | 15 µg/m³ | 45 µg/m³ | - | - |
| **NO₂** | 10 µg/m³ | - | - | - |
| **O₃** | - | - | 100 µg/m³ | 60 µg/m³* |
| **SO₂** | - | 40 µg/m³ | - | - |
| **CO** | - | - | 4000 µg/m³ | - |

*Peak season mean for O₃

### Implementation for Dashboard
**Option A**: Create WHO compliance indicator
```
WHO_Status = {
  PM2.5: "Good" if ≤5 else "Exceeds",
  PM10: "Good" if ≤15 else "Exceeds",
  ...
}
```

**Option B**: Convert to pseudo-index (0-100)
```
WHO_Index = (measured_concentration / guideline_value) × 100
AQI = MAX(index_PM2.5, index_PM10, ...)
```

---

## 4. Implementation Considerations

### Handling Missing Pollutants
- **EPA AQI**: Calculate with available pollutants; report which pollutants are driving index
- **CAQI**: Require mandatory pollutants (NO₂, PM10); optional pollutants enhance accuracy
- **WHO**: Report compliance for available measures only

### Time Averaging
- **Hourly**: O₃ (EPA 1-hr), NO₂ (EPA 1-hr), SO₂ (EPA 1-hr)
- **8-hour**: O₃ (8-hr primary measure)
- **24-hour**: PM2.5, PM10, SO₂
- **Annual mean**: PM2.5, PM10, NO₂

### Data Quality & Missing Values
```
// Strategy:
1. Track which pollutants have valid readings
2. Calculate indices only for available data
3. Flag AQI if critical pollutant missing (e.g., PM2.5 for EPA)
4. Use rolling averages where required (EPA requires 8-hr for O₃)
```

### Composite Index Selection
```
// Pseudocode for composite AQI:
function calculateAQI(standard, pollutants) {
  subIndices = {}
  for each (pollutant, concentration) in pollutants:
    if pollutant in standard.supportedPollutants:
      subIndices[pollutant] = calculateSubIndex(standard, pollutant, concentration)

  return MAX(subIndices.values())  // Worst pollutant determines AQI
}
```

### Color Coding Implementation
Store in config:
```json
{
  "EPA": {
    "categories": [
      {"min": 0, "max": 50, "color": "#00E400", "name": "Good"},
      {"min": 51, "max": 100, "color": "#FFFF00", "name": "Moderate"},
      ...
    ]
  },
  "CAQI": {
    "categories": [
      {"min": 0, "max": 25, "color": "#00E400", "name": "Very Low"},
      ...
    ]
  }
}
```

---

## 5. Supported Pollutants Matrix

| Pollutant | EPA | CAQI | WHO | Metric |
|-----------|-----|------|-----|--------|
| PM2.5 | ✓ | ✓ | ✓ | µg/m³ |
| PM10 | ✓ | ✓ | ✓ | µg/m³ |
| O₃ | ✓ | ✓ | ✓ | ppb/µg/m³ |
| NO₂ | ✓ | ✓ | ✓ | ppb/µg/m³ |
| SO₂ | ✓ | ✓ | ✓ | ppb/µg/m³ |
| CO | ✓ | ✓ | ✓ | ppm/µg/m³ |
| CH₄ | - | - | - | Tracked but no index |
| C₃H₈ | - | - | - | Tracked but no index |
| H₂S | - | - | - | Tracked but no index |
| NH₃ | - | - | - | Tracked but no index |
| H₂ | - | - | - | Tracked but no index |

**Note**: CH₄, C₃H₈, H₂S, NH₃, H₂ are tracked for data logging but don't contribute to standardized AQI calculations.

---

## 6. Pseudocode: Core Algorithm

```python
class AQICalculator:

  def calculate(self, standard: str, pollutants: dict) -> AQIResult:
    """
    Args:
      standard: "EPA" | "CAQI" | "WHO"
      pollutants: {
        "PM2.5": 25.5,      # µg/m³
        "PM10": 50.2,
        "O3": 65,           # ppb
        "NO2": 30,          # ppb
        ...
      }

    Returns:
      AQIResult {
        index: int,
        category: str,
        color: str,
        health_message: str,
        contributing_pollutant: str,
        sub_indices: dict
      }
    """

    if standard == "EPA":
      return self._calculate_epa(pollutants)
    elif standard == "CAQI":
      return self._calculate_caqi(pollutants)
    elif standard == "WHO":
      return self._calculate_who(pollutants)

  def _calculate_epa(self, pollutants: dict) -> AQIResult:
    sub_indices = {}

    for pollutant, concentration in pollutants.items():
      if pollutant not in EPA_BREAKPOINTS:
        continue

      # Find bracketing breakpoints
      bp_hi, bp_lo = find_breakpoints(
        concentration, EPA_BREAKPOINTS[pollutant]
      )

      # Linear interpolation
      sub_index = (
        (bp_hi['aqi'] - bp_lo['aqi']) /
        (bp_hi['conc'] - bp_lo['conc'])
      ) * (concentration - bp_lo['conc']) + bp_lo['aqi']

      sub_indices[pollutant] = sub_index

    # Final AQI = worst (maximum) sub-index
    max_pollutant = max(sub_indices, key=sub_indices.get)
    aqi_value = int(round(sub_indices[max_pollutant]))

    return AQIResult(
      index=aqi_value,
      category=EPA_CATEGORIES[aqi_value],
      color=EPA_COLORS[EPA_CATEGORIES[aqi_value]],
      health_message=EPA_MESSAGES[EPA_CATEGORIES[aqi_value]],
      contributing_pollutant=max_pollutant,
      sub_indices=sub_indices
    )

  def _calculate_caqi(self, pollutants: dict) -> AQIResult:
    sub_indices = {}

    for pollutant in CAQI_MANDATORY_POLLUTANTS:
      if pollutant not in pollutants:
        continue  # Skip missing mandatory if unavoidable

      concentration = pollutants[pollutant]
      bp_hi, bp_lo = find_breakpoints(
        concentration, CAQI_BREAKPOINTS[pollutant]
      )

      sub_index = (
        (bp_hi['caqi'] - bp_lo['caqi']) /
        (bp_hi['conc'] - bp_lo['conc'])
      ) * (concentration - bp_lo['conc']) + bp_lo['caqi']

      sub_indices[pollutant] = sub_index

    caqi_value = int(round(max(sub_indices.values())))

    return AQIResult(
      index=caqi_value,
      category=CAQI_CATEGORIES[caqi_value],
      color=CAQI_COLORS[CAQI_CATEGORIES[caqi_value]],
      ...
    )

  def _calculate_who(self, pollutants: dict) -> AQIResult:
    # WHO compliance check approach
    compliance = {}

    for pollutant, guideline_value in WHO_GUIDELINES.items():
      if pollutant in pollutants:
        concentration = pollutants[pollutant]
        ratio = concentration / guideline_value
        compliance[pollutant] = {
          "status": "Good" if ratio <= 1.0 else "Exceeds",
          "ratio": ratio
        }

    # Optional: Create pseudo-index
    pseudo_indices = {
      p: (pollutants[p] / WHO_GUIDELINES[p]) * 100
      for p in WHO_GUIDELINES if p in pollutants
    }

    return AQIResult(
      index=int(round(max(pseudo_indices.values()))),
      compliance_status=compliance,
      ...
    )
```

---

## 7. Testing & Validation

### Test Case: PM2.5 = 25 µg/m³

**EPA AQI**:
- Breakpoints: BPLo=9.1 (AQI=50), BPHi=35.4 (AQI=100)
- Ip = ((100-50)/(35.4-9.1)) × (25-9.1) + 50 ≈ **80** (Moderate)

**CAQI**:
- Breakpoints: [0, 30, 55, 110, ∞] → [0, 25, 50, 75, 100]
- Sub-index ≈ **42** (Low)

**WHO**:
- Guideline: 5 µg/m³ (annual)
- Status: Exceeds (25/5 = 5× guideline)

---

## References

**US EPA AQI**:
- [EPA AQI Calculation](https://www.epa.gov/outdoor-air-quality-data/how-aqi-calculated)
- [Technical Assistance Document](https://document.airnow.gov/technical-assistance-document-for-the-reporting-of-daily-air-quailty.pdf)
- [2024 PM2.5 Update](https://www.epa.gov/system/files/documents/2024-02/pm-naaqs-air-quality-index-fact-sheet.pdf)
- [40 CFR Appendix G](https://www.law.cornell.edu/cfr/text/40/appendix-G_to_part_58)

**EU CAQI**:
- [Airly CAQI Guide](https://airly.org/en/air-quality-index-caqi-and-aqi-methods-of-calculation/)
- [CAQI Documentation](https://docs.bettair.city/caqi/)
- [EEA Air Quality Index](https://airindex.eea.europa.eu/AQI/index.html)

**WHO Guidelines**:
- [WHO Air Quality Standards](https://www.who.int/tools/air-quality-standards)
- [WHO Global Air Quality Guidelines](https://www.who.int/publications/i/item/9789240034228)
- [WHO Feature Story](https://www.who.int/news-room/feature-stories/detail/what-are-the-who-air-quality-guidelines)
- [WHO Ambient Air Quality Database (2024)](https://www.who.int/publications/m/item/who-ambient-air-quality-database-(update-jan-2024))

---

## Implementation Checklist

- [ ] Create `AQICalculator` class with EPA/CAQI/WHO methods
- [ ] Define breakpoint lookup tables (constants/config)
- [ ] Implement linear interpolation function
- [ ] Add color coding and health message mapping
- [ ] Build pollutant sub-index calculation
- [ ] Implement composite (maximum) index selection
- [ ] Add data validation for concentration ranges
- [ ] Create dashboard selector for standard switching
- [ ] Write unit tests per test case above
- [ ] Add error handling for missing pollutants
- [ ] Document API responses with example outputs
- [ ] Validate against official AQI calculators

---

**Document Version**: 1.0
**Last Updated**: 2025-02-15
**Status**: Ready for Implementation
