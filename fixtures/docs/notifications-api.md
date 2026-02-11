# Notifications API

## Endpoints

### Create Notification

- **POST** `/v1/notify`
- Body: `{ "channel": "email" | "sms", "message": "..." }`
- Returns: `201 Created`

### Get Notification

- **GET** `/v1/notify/:id`
- Returns notification status.

### List Channels

- **GET** `/v1/channels`
- Returns list of supported channels.

## Supported Channels

The notifications service supports two channels:

- `email` -- default channel
- `sms` -- requires phone number on file
