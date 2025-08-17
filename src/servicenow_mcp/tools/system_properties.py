"""
System property tools for the ServiceNow MCP server.

This module provides tools for managing ServiceNow system properties,
including listing, getting, creating, updating, and deleting system properties.
"""

import logging
from typing import Optional, List, Any, Dict

import requests
from pydantic import BaseModel, Field

from servicenow_mcp.auth.auth_manager import AuthManager
from servicenow_mcp.utils.config import ServerConfig

logger = logging.getLogger(__name__)


class ListSystemPropertiesParams(BaseModel):
    """Parameters for listing system properties."""

    query: Optional[str] = Field(None, description="Search query for system properties")
    category: Optional[str] = Field(None, description="Filter by property category")
    active: Optional[bool] = Field(None, description="Filter by active status")
    limit: int = Field(10, description="Maximum number of properties to return")
    offset: int = Field(0, description="Offset for pagination")


class GetSystemPropertyParams(BaseModel):
    """Parameters for getting a specific system property."""

    property_name: str = Field(..., description="Name of the system property")


class CreateSystemPropertyParams(BaseModel):
    """Parameters for creating a system property."""

    name: str = Field(..., description="Name of the system property")
    value: str = Field(..., description="Value of the system property")
    description: Optional[str] = Field(None, description="Description of the property")
    type: str = Field("string", description="Type of the property (string, boolean, integer)")
    category: Optional[str] = Field(None, description="Category for grouping properties")
    suffix: Optional[str] = Field(None, description="Suffix for the property name")
    write_roles: Optional[str] = Field(None, description="Roles that can write to this property")
    read_roles: Optional[str] = Field(None, description="Roles that can read this property")


class UpdateSystemPropertyParams(BaseModel):
    """Parameters for updating a system property."""

    property_name: str = Field(..., description="Name of the system property to update")
    value: Optional[str] = Field(None, description="New value for the property")
    description: Optional[str] = Field(None, description="Updated description")
    write_roles: Optional[str] = Field(None, description="Updated write roles")
    read_roles: Optional[str] = Field(None, description="Updated read roles")


class DeleteSystemPropertyParams(BaseModel):
    """Parameters for deleting a system property."""

    property_name: str = Field(..., description="Name of the system property to delete")


class SystemPropertyResponse(BaseModel):
    """Response from system property operations."""

    success: bool = Field(..., description="Whether the operation was successful")
    message: str = Field(..., description="Message describing the result")
    data: Optional[Dict[str, Any]] = Field(None, description="Property data")


class SystemPropertiesListResponse(BaseModel):
    """Response from listing system properties."""

    success: bool = Field(..., description="Whether the operation was successful")
    message: str = Field(..., description="Message describing the result")
    properties: List[Dict[str, Any]] = Field(default_factory=list, description="List of system properties")
    count: int = Field(0, description="Total number of properties returned")


def list_system_properties(
    config: ServerConfig,
    auth_manager: AuthManager,
    params: ListSystemPropertiesParams,
) -> SystemPropertiesListResponse:
    """
    List system properties from ServiceNow.

    Args:
        config: Server configuration.
        auth_manager: Authentication manager.
        params: Parameters for listing system properties.

    Returns:
        Response with list of system properties.
    """
    api_url = f"{config.api_url}/table/sys_properties"

    # Build query parameters
    query_params = {
        "sysparm_limit": params.limit,
        "sysparm_offset": params.offset,
    }

    # Build query string for filtering
    query_filters = []
    
    if params.query:
        query_filters.append(f"nameLIKE{params.query}^ORdescriptionLIKE{params.query}")
    
    if params.category:
        query_filters.append(f"category={params.category}")
    
    if params.active is not None:
        query_filters.append(f"active={str(params.active).lower()}")

    if query_filters:
        query_params["sysparm_query"] = "^".join(query_filters)

    try:
        response = requests.get(
            api_url,
            params=query_params,
            headers=auth_manager.get_headers(),
            timeout=config.timeout,
        )
        response.raise_for_status()

        result = response.json().get("result", [])

        return SystemPropertiesListResponse(
            success=True,
            message=f"Retrieved {len(result)} system properties",
            properties=result,
            count=len(result),
        )

    except requests.RequestException as e:
        logger.error(f"Failed to list system properties: {e}")
        return SystemPropertiesListResponse(
            success=False,
            message=f"Failed to list system properties: {str(e)}",
            properties=[],
            count=0,
        )


def get_system_property(
    config: ServerConfig,
    auth_manager: AuthManager,
    params: GetSystemPropertyParams,
) -> SystemPropertyResponse:
    """
    Get a specific system property from ServiceNow.

    Args:
        config: Server configuration.
        auth_manager: Authentication manager.
        params: Parameters for getting a system property.

    Returns:
        Response with system property data.
    """
    api_url = f"{config.api_url}/table/sys_properties"

    query_params = {
        "sysparm_query": f"name={params.property_name}",
        "sysparm_limit": 1,
    }

    try:
        response = requests.get(
            api_url,
            params=query_params,
            headers=auth_manager.get_headers(),
            timeout=config.timeout,
        )
        response.raise_for_status()

        result = response.json().get("result", [])

        if not result:
            return SystemPropertyResponse(
                success=False,
                message=f"System property '{params.property_name}' not found",
                data=None,
            )

        return SystemPropertyResponse(
            success=True,
            message=f"Retrieved system property '{params.property_name}'",
            data=result[0],
        )

    except requests.RequestException as e:
        logger.error(f"Failed to get system property: {e}")
        return SystemPropertyResponse(
            success=False,
            message=f"Failed to get system property: {str(e)}",
            data=None,
        )


def create_system_property(
    config: ServerConfig,
    auth_manager: AuthManager,
    params: CreateSystemPropertyParams,
) -> SystemPropertyResponse:
    """
    Create a new system property in ServiceNow.

    Args:
        config: Server configuration.
        auth_manager: Authentication manager.
        params: Parameters for creating a system property.

    Returns:
        Response with created system property data.
    """
    api_url = f"{config.api_url}/table/sys_properties"

    # Build request data
    data = {
        "name": params.name,
        "value": params.value,
        "type": params.type,
        "active": "true",
    }

    if params.description:
        data["description"] = params.description
    
    if params.category:
        data["category"] = params.category
    
    if params.suffix:
        data["suffix"] = params.suffix
    
    if params.write_roles:
        data["write_roles"] = params.write_roles
    
    if params.read_roles:
        data["read_roles"] = params.read_roles

    try:
        response = requests.post(
            api_url,
            json=data,
            headers=auth_manager.get_headers(),
            timeout=config.timeout,
        )
        response.raise_for_status()

        result = response.json().get("result", {})

        return SystemPropertyResponse(
            success=True,
            message=f"System property '{params.name}' created successfully",
            data=result,
        )

    except requests.RequestException as e:
        logger.error(f"Failed to create system property: {e}")
        return SystemPropertyResponse(
            success=False,
            message=f"Failed to create system property: {str(e)}",
            data=None,
        )


def update_system_property(
    config: ServerConfig,
    auth_manager: AuthManager,
    params: UpdateSystemPropertyParams,
) -> SystemPropertyResponse:
    """
    Update an existing system property in ServiceNow.

    Args:
        config: Server configuration.
        auth_manager: Authentication manager.
        params: Parameters for updating a system property.

    Returns:
        Response with updated system property data.
    """
    # First, get the property to find its sys_id
    get_params = GetSystemPropertyParams(property_name=params.property_name)
    get_response = get_system_property(config, auth_manager, get_params)
    
    if not get_response.success or not get_response.data:
        return SystemPropertyResponse(
            success=False,
            message=f"System property '{params.property_name}' not found",
            data=None,
        )

    sys_id = get_response.data["sys_id"]
    api_url = f"{config.api_url}/table/sys_properties/{sys_id}"

    # Build update data
    data = {}
    
    if params.value is not None:
        data["value"] = params.value
    
    if params.description is not None:
        data["description"] = params.description
    
    if params.write_roles is not None:
        data["write_roles"] = params.write_roles
    
    if params.read_roles is not None:
        data["read_roles"] = params.read_roles

    if not data:
        return SystemPropertyResponse(
            success=False,
            message="No fields provided to update",
            data=None,
        )

    try:
        response = requests.patch(
            api_url,
            json=data,
            headers=auth_manager.get_headers(),
            timeout=config.timeout,
        )
        response.raise_for_status()

        result = response.json().get("result", {})

        return SystemPropertyResponse(
            success=True,
            message=f"System property '{params.property_name}' updated successfully",
            data=result,
        )

    except requests.RequestException as e:
        logger.error(f"Failed to update system property: {e}")
        return SystemPropertyResponse(
            success=False,
            message=f"Failed to update system property: {str(e)}",
            data=None,
        )


def delete_system_property(
    config: ServerConfig,
    auth_manager: AuthManager,
    params: DeleteSystemPropertyParams,
) -> SystemPropertyResponse:
    """
    Delete a system property from ServiceNow.

    Args:
        config: Server configuration.
        auth_manager: Authentication manager.
        params: Parameters for deleting a system property.

    Returns:
        Response confirming deletion.
    """
    # First, get the property to find its sys_id
    get_params = GetSystemPropertyParams(property_name=params.property_name)
    get_response = get_system_property(config, auth_manager, get_params)
    
    if not get_response.success or not get_response.data:
        return SystemPropertyResponse(
            success=False,
            message=f"System property '{params.property_name}' not found",
            data=None,
        )

    sys_id = get_response.data["sys_id"]
    api_url = f"{config.api_url}/table/sys_properties/{sys_id}"

    try:
        response = requests.delete(
            api_url,
            headers=auth_manager.get_headers(),
            timeout=config.timeout,
        )
        response.raise_for_status()

        return SystemPropertyResponse(
            success=True,
            message=f"System property '{params.property_name}' deleted successfully",
            data=None,
        )

    except requests.RequestException as e:
        logger.error(f"Failed to delete system property: {e}")
        return SystemPropertyResponse(
            success=False,
            message=f"Failed to delete system property: {str(e)}",
            data=None,
        )