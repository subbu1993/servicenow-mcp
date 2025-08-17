# System Properties in ServiceNow MCP

## Overview

System properties in ServiceNow are configuration settings that control various aspects of the platform's behavior. These properties can be used to customize features, enable/disable functionality, and configure system-wide settings.

## Available Tools

### list_system_properties

List system properties from ServiceNow with optional filtering capabilities.

#### Parameters

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| query | string | No | Search query to match against property names or descriptions |
| category | string | No | Filter properties by category |
| active | boolean | No | Filter by active status (true/false) |
| limit | integer | No | Maximum number of properties to return (default: 10) |
| offset | integer | No | Offset for pagination (default: 0) |

### get_system_property

Get a specific system property from ServiceNow by name.

#### Parameters

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| property_name | string | Yes | Name of the system property to retrieve |

### create_system_property

Create a new system property in ServiceNow.

#### Parameters

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| name | string | Yes | Name of the system property |
| value | string | Yes | Value of the system property |
| description | string | No | Description of the property |
| type | string | No | Type of the property (string, boolean, integer) - default: string |
| category | string | No | Category for grouping properties |

### update_system_property

Update an existing system property in ServiceNow.

#### Parameters

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| property_name | string | Yes | Name of the system property to update |
| value | string | No | New value for the property |
| description | string | No | Updated description |

### delete_system_property

Delete a system property from ServiceNow.

#### Parameters

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| property_name | string | Yes | Name of the system property to delete |