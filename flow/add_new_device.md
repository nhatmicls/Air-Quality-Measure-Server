# Adding a New Device to the Air Quality Monitoring Dashboard

For security reasons, the process of adding a new device to the Air Quality Monitoring Dashboard is restricted to authorized personnel only. If you are an authorized user and need to add a new device, please follow the steps outlined below:

First, the device must be registered in the system. This typically involves providing the device's unique identifier (UUID), device ID, and any relevant metadata such as location or type of sensor.
At first boot, the device will be in an inactive state. To activate the device, you will need to send a specific API call to the server with the device's information. This API call will to system to recognize the device was know the system and request to join by sending a device ID via api POST /api/v1/sensors/register.

Body of the request should be in JSON format and include the following fields:

``` json
{
  "timestamp": "2024-06-01T12:00:00Z",
  "timezone": "+0000",
  "device_uuid": "",
  "device_id": "sensor_12345",
  "api_version": "1.0",
}
```

The server will receive the registration request and log the device information. The admin will then review the registration request and verify the device information provided. If the information is valid and the device is authorized to join the system, the admin will approve the request.

And server will send a response back to the device with the status of the registration request. If the request is approved, the response will include a new UUID that the device will use for all future communications with the server. If the request is rejected, there will be no response sent back to the device, but the server will log the rejection for security purposes.

Body respond

``` json
{
  "timestamp": "2024-06-01T12:00:00Z",
  "timezone": "+0000",
  "device_uuid": "550e8400-e29b-41d4-a716-446655440000",
  "device_id": "sensor_12345",
  "api_version": "1.0",
  "status": "approved"
}
```

The admin will verify the device information and approve the request. Once approved, the server will send a new UUID to the device, which will be used for all future communications between the device and the server.
After that, backend will send the api to EMQX create new user with the device uuid as username and uuid as password if there is not api for that

For backend verification, the server will check the device's UUID and the device ID against the registered devices in the database then allow that data is send if not match, the server will reject the data and send not send anything back to the device but it will record in server log. This ensures that only authorized devices can send data to the server and helps maintain the integrity and security of the system.

The UUID is UID v4
