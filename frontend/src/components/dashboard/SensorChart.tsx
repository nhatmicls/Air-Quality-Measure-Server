/**
 * Sensor Chart Component
 * Displays historical sensor data using ECharts
 */

import React, { useEffect, useState } from 'react';
import ReactECharts from 'echarts-for-react';
import { apiClient } from '../../api/client';
import type { SensorReading } from '../../types';
import './SensorChart.css';

interface SensorChartProps {
  sensorId: number;
  metric: 'pm25' | 'pm10' | 'temperature' | 'humidity' | 'co2';
  timeRange?: '1h' | '24h' | '7d' | '30d';
  className?: string;
}

export const SensorChart: React.FC<SensorChartProps> = ({
  sensorId,
  metric,
  timeRange = '24h',
  className = '',
}) => {
  const [data, setData] = useState<SensorReading[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchData = async () => {
      try {
        setLoading(true);

        // Calculate time range
        const now = new Date();
        const startTime = new Date(now);

        switch (timeRange) {
          case '1h':
            startTime.setHours(now.getHours() - 1);
            break;
          case '24h':
            startTime.setHours(now.getHours() - 24);
            break;
          case '7d':
            startTime.setDate(now.getDate() - 7);
            break;
          case '30d':
            startTime.setDate(now.getDate() - 30);
            break;
        }

        const readings = await apiClient.getReadings({
          sensor_id: sensorId,
          start_time: startTime.toISOString(),
          end_time: now.toISOString(),
          limit: 100,
        });

        setData(readings);
        setLoading(false);
      } catch (error) {
        console.error('Error fetching chart data:', error);
        setLoading(false);
      }
    };

    fetchData();
  }, [sensorId, metric, timeRange]);

  // Prepare chart data
  const chartData = data.map((reading) => ({
    timestamp: new Date(reading.timestamp).getTime(),
    value: reading[metric] ?? null,
  }));

  // Get metric label and unit
  const getMetricInfo = () => {
    switch (metric) {
      case 'pm25':
        return { label: 'PM2.5', unit: 'μg/m³', color: '#ff7e00' };
      case 'pm10':
        return { label: 'PM10', unit: 'μg/m³', color: '#f59e0b' };
      case 'temperature':
        return { label: 'Temperature', unit: '°C', color: '#ef4444' };
      case 'humidity':
        return { label: 'Humidity', unit: '%', color: '#3b82f6' };
      case 'co2':
        return { label: 'CO₂', unit: 'ppm', color: '#8f3f97' };
      default:
        return { label: 'Unknown', unit: '', color: '#6c7280' };
    }
  };

  const metricInfo = getMetricInfo();

  // ECharts options
  const option = {
    backgroundColor: 'transparent',
    title: {
      text: metricInfo.label,
      textStyle: {
        color: '#e6e8eb',
        fontSize: 16,
        fontWeight: 600,
        fontFamily: 'Space Grotesk, sans-serif',
      },
    },
    tooltip: {
      trigger: 'axis',
      backgroundColor: '#1a1f2e',
      borderColor: '#3d4455',
      borderWidth: 1,
      textStyle: {
        color: '#e6e8eb',
        fontFamily: 'Roboto Mono, monospace',
      },
      formatter: (params: any) => {
        const point = params[0];
        const time = new Date(point.value[0]).toLocaleString();
        const value = point.value[1]?.toFixed(1) ?? 'N/A';
        return `${time}<br/>${metricInfo.label}: <b>${value} ${metricInfo.unit}</b>`;
      },
    },
    grid: {
      left: '50px',
      right: '20px',
      top: '50px',
      bottom: '50px',
    },
    xAxis: {
      type: 'time',
      axisLine: {
        lineStyle: {
          color: '#3d4455',
        },
      },
      axisLabel: {
        color: '#a0a5b0',
        fontFamily: 'Space Grotesk, sans-serif',
        fontSize: 11,
      },
      splitLine: {
        show: false,
      },
    },
    yAxis: {
      type: 'value',
      name: metricInfo.unit,
      nameTextStyle: {
        color: '#a0a5b0',
        fontFamily: 'Space Grotesk, sans-serif',
        fontSize: 12,
      },
      axisLine: {
        lineStyle: {
          color: '#3d4455',
        },
      },
      axisLabel: {
        color: '#a0a5b0',
        fontFamily: 'Roboto Mono, monospace',
        fontSize: 11,
      },
      splitLine: {
        lineStyle: {
          color: '#2d3342',
          type: 'dashed',
        },
      },
    },
    series: [
      {
        name: metricInfo.label,
        type: 'line',
        smooth: true,
        symbol: 'circle',
        symbolSize: 6,
        data: chartData.map((d) => [d.timestamp, d.value]),
        lineStyle: {
          color: metricInfo.color,
          width: 2,
        },
        itemStyle: {
          color: metricInfo.color,
        },
        areaStyle: {
          color: {
            type: 'linear',
            x: 0,
            y: 0,
            x2: 0,
            y2: 1,
            colorStops: [
              {
                offset: 0,
                color: metricInfo.color + '40',
              },
              {
                offset: 1,
                color: metricInfo.color + '00',
              },
            ],
          },
        },
      },
    ],
  };

  if (loading) {
    return (
      <div className={`sensor-chart sensor-chart--loading ${className}`}>
        <div className="sensor-chart__loading">
          <div className="loading-spinner"></div>
          <span>Loading chart data...</span>
        </div>
      </div>
    );
  }

  if (data.length === 0) {
    return (
      <div className={`sensor-chart sensor-chart--empty ${className}`}>
        <div className="sensor-chart__empty">
          <span>No data available for this time range</span>
        </div>
      </div>
    );
  }

  return (
    <div className={`sensor-chart ${className}`}>
      <ReactECharts option={option} style={{ height: '300px', width: '100%' }} />
    </div>
  );
};
