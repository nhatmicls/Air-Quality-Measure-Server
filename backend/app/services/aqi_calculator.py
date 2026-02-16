"""
AQI (Air Quality Index) Calculation Engine
Implements EPA AQI calculation standard.
"""

from typing import Dict, Literal, Optional

# EPA AQI Breakpoints for PM2.5 (μg/m³)
PM25_BREAKPOINTS = [
    {"aqi_low": 0, "aqi_high": 50, "conc_low": 0.0, "conc_high": 12.0, "category": "Good"},
    {
        "aqi_low": 51,
        "aqi_high": 100,
        "conc_low": 12.1,
        "conc_high": 35.4,
        "category": "Moderate",
    },
    {
        "aqi_low": 101,
        "aqi_high": 150,
        "conc_low": 35.5,
        "conc_high": 55.4,
        "category": "Unhealthy for Sensitive Groups",
    },
    {
        "aqi_low": 151,
        "aqi_high": 200,
        "conc_low": 55.5,
        "conc_high": 150.4,
        "category": "Unhealthy",
    },
    {
        "aqi_low": 201,
        "aqi_high": 300,
        "conc_low": 150.5,
        "conc_high": 250.4,
        "category": "Very Unhealthy",
    },
    {
        "aqi_low": 301,
        "aqi_high": 500,
        "conc_low": 250.5,
        "conc_high": 500.4,
        "category": "Hazardous",
    },
]

# EPA AQI Breakpoints for PM10 (μg/m³)
PM10_BREAKPOINTS = [
    {"aqi_low": 0, "aqi_high": 50, "conc_low": 0, "conc_high": 54, "category": "Good"},
    {"aqi_low": 51, "aqi_high": 100, "conc_low": 55, "conc_high": 154, "category": "Moderate"},
    {
        "aqi_low": 101,
        "aqi_high": 150,
        "conc_low": 155,
        "conc_high": 254,
        "category": "Unhealthy for Sensitive Groups",
    },
    {
        "aqi_low": 151,
        "aqi_high": 200,
        "conc_low": 255,
        "conc_high": 354,
        "category": "Unhealthy",
    },
    {
        "aqi_low": 201,
        "aqi_high": 300,
        "conc_low": 355,
        "conc_high": 424,
        "category": "Very Unhealthy",
    },
    {
        "aqi_low": 301,
        "aqi_high": 500,
        "conc_low": 425,
        "conc_high": 604,
        "category": "Hazardous",
    },
]


def calculate_aqi(
    concentration: float,
    pollutant: Literal["pm25", "pm10"] = "pm25",
) -> Dict[str, any]:
    """
    Calculate AQI using EPA formula.

    AQI = ((I_high - I_low) / (C_high - C_low)) * (C - C_low) + I_low

    Where:
        I = AQI
        C = pollutant concentration
        I_high = AQI value corresponding to C_high
        I_low = AQI value corresponding to C_low
        C_high = concentration breakpoint >= C
        C_low = concentration breakpoint <= C

    Args:
        concentration: Pollutant concentration
        pollutant: Type of pollutant (pm25 or pm10)

    Returns:
        Dictionary with AQI value, category, and color

    Example:
        >>> calculate_aqi(35.5, "pm25")
        {'aqi': 101, 'category': 'Unhealthy for Sensitive Groups', 'color': '#FF7E00'}
    """
    if concentration < 0:
        return {"aqi": 0, "category": "Invalid", "color": "#808080"}

    # Select breakpoints based on pollutant type
    breakpoints = PM25_BREAKPOINTS if pollutant == "pm25" else PM10_BREAKPOINTS

    # Find appropriate breakpoint range
    breakpoint = None
    for bp in breakpoints:
        if bp["conc_low"] <= concentration <= bp["conc_high"]:
            breakpoint = bp
            break

    # If concentration exceeds maximum, cap at hazardous
    if not breakpoint:
        if concentration > breakpoints[-1]["conc_high"]:
            breakpoint = breakpoints[-1]
            concentration = breakpoints[-1]["conc_high"]
        else:
            return {"aqi": 0, "category": "Invalid", "color": "#808080"}

    # Calculate AQI using EPA formula
    aqi = (
        (breakpoint["aqi_high"] - breakpoint["aqi_low"])
        / (breakpoint["conc_high"] - breakpoint["conc_low"])
    ) * (concentration - breakpoint["conc_low"]) + breakpoint["aqi_low"]

    aqi = round(aqi)

    # Get color based on category
    color_map = {
        "Good": "#00E400",
        "Moderate": "#FFFF00",
        "Unhealthy for Sensitive Groups": "#FF7E00",
        "Unhealthy": "#FF0000",
        "Very Unhealthy": "#8F3F97",
        "Hazardous": "#7E0023",
    }

    return {
        "aqi": aqi,
        "category": breakpoint["category"],
        "color": color_map.get(breakpoint["category"], "#808080"),
        "pollutant": pollutant.upper(),
        "concentration": concentration,
    }


def calculate_composite_aqi(
    pm25: Optional[float] = None,
    pm10: Optional[float] = None,
) -> Dict[str, any]:
    """
    Calculate composite AQI from multiple pollutants.

    The AQI is the maximum AQI value across all pollutants.

    Args:
        pm25: PM2.5 concentration (μg/m³)
        pm10: PM10 concentration (μg/m³)

    Returns:
        Dictionary with highest AQI and its details
    """
    aqi_values = []

    if pm25 is not None and pm25 >= 0:
        aqi_values.append(calculate_aqi(pm25, "pm25"))

    if pm10 is not None and pm10 >= 0:
        aqi_values.append(calculate_aqi(pm10, "pm10"))

    if not aqi_values:
        return {"aqi": 0, "category": "No Data", "color": "#808080", "pollutant": "NONE"}

    # Return the highest AQI
    return max(aqi_values, key=lambda x: x["aqi"])
