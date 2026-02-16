# Data Structure

## Data Format

When a sensor collects data, it typically formats the data in a structured way before sending it to the server. A common format for this is JSON (JavaScript Object Notation), which is easy to read and parse. Below is an example of how sensor data might be structured in JSON format:

``` json
{
  "timestamp": "2024-06-01T12:00:00Z",
  "timezone": "+0000",
  "device_uuid": "550e8400-e29b-41d4-a716-446655440000",
  "device_id": "sensor_12345",
  "api_version": "1.0",
  "data": {
    // sensor-specific data fields
  }
}
```

Depend on api call it will have different data field, for example, if it's a temperature sensor, the data field might look like this:

``` json
{
  "timestamp": "2024-06-01T12:00:00Z",
  "timezone": "+0000",
  "device_uuid": "550e8400-e29b-41d4-a716-446655440000",
  "device_id": "sensor_12345",
  "api_version": "1.0",
  "data": {
    "temperature": 25.5,
    "temperature_unit": "Celsius"
  }
}
```

Or multiple data fields for a more complex sensor:

``` json
{
  "timestamp": "2024-06-01T12:00:00Z",
  "timezone": "+0000",
  "device_uuid": "550e8400-e29b-41d4-a716-446655440000",
  "device_id": "sensor_12345",
  "api_version": "1.0",
  "data": {
    "temperature": 25.5,
    "temperature_unit": "Celsius",
    "humidity": 60,
    "humidity_unit": "%"
  }
}
```

If there are no data fields to send, the data field can be an empty object:

``` json
{
  "timestamp": "2024-06-01T12:00:00Z",
  "timezone": "+0000",
  "device_uuid": "550e8400-e29b-41d4-a716-446655440000",
  "device_id": "sensor_12345",
  "api_version": "1.0",
  "data": {}
}
```
