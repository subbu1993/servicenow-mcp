"""
Unit tests for system property tools.
"""

import pytest
from unittest.mock import Mock, patch
import requests

from servicenow_mcp.tools.system_properties import (
    list_system_properties,
    get_system_property,
    create_system_property,
    update_system_property,
    delete_system_property,
    ListSystemPropertiesParams,
    GetSystemPropertyParams,
    CreateSystemPropertyParams,
    UpdateSystemPropertyParams,
    DeleteSystemPropertyParams,
)
from servicenow_mcp.auth.auth_manager import AuthManager
from servicenow_mcp.utils.config import ServerConfig


@pytest.fixture
def mock_config():
    """Mock server configuration."""
    config = Mock(spec=ServerConfig)
    config.api_url = "https://test.service-now.com/api/now"
    config.timeout = 30
    return config


@pytest.fixture
def mock_auth_manager():
    """Mock authentication manager."""
    auth_manager = Mock(spec=AuthManager)
    auth_manager.get_headers.return_value = {
        "Authorization": "Bearer test-token",
        "Content-Type": "application/json"
    }
    return auth_manager


class TestListSystemProperties:
    """Test cases for list_system_properties function."""

    @patch('servicenow_mcp.tools.system_properties.requests.get')
    def test_list_system_properties_success(self, mock_get, mock_config, mock_auth_manager):
        """Test successful listing of system properties."""
        # Mock successful response
        mock_response = Mock()
        mock_response.raise_for_status.return_value = None
        mock_response.json.return_value = {
            "result": [
                {
                    "sys_id": "1234567890",
                    "name": "glide.email.smtp.active",
                    "value": "true",
                    "description": "Enable SMTP email",
                    "category": "email"
                },
                {
                    "sys_id": "0987654321", 
                    "name": "glide.ui.security.allow_codetags",
                    "value": "false",
                    "description": "Allow code tags in UI",
                    "category": "security"
                }
            ]
        }
        mock_get.return_value = mock_response

        params = ListSystemPropertiesParams(limit=10, offset=0)
        result = list_system_properties(mock_config, mock_auth_manager, params)

        assert result.success is True
        assert result.count == 2
        assert len(result.properties) == 2
        assert "Retrieved 2 system properties" in result.message

    @patch('servicenow_mcp.tools.system_properties.requests.get')
    def test_list_system_properties_with_filters(self, mock_get, mock_config, mock_auth_manager):
        """Test listing system properties with filters."""
        mock_response = Mock()
        mock_response.raise_for_status.return_value = None
        mock_response.json.return_value = {"result": []}
        mock_get.return_value = mock_response

        params = ListSystemPropertiesParams(
            query="email",
            category="email",
            active=True,
            limit=5
        )
        result = list_system_properties(mock_config, mock_auth_manager, params)

        # Verify the request was made with correct parameters
        mock_get.assert_called_once()
        call_args = mock_get.call_args
        assert "sysparm_query" in call_args[1]["params"]
        assert "sysparm_limit" in call_args[1]["params"]

    @patch('servicenow_mcp.tools.system_properties.requests.get')
    def test_list_system_properties_request_error(self, mock_get, mock_config, mock_auth_manager):
        """Test handling of request errors."""
        mock_get.side_effect = requests.RequestException("Connection error")

        params = ListSystemPropertiesParams()
        result = list_system_properties(mock_config, mock_auth_manager, params)

        assert result.success is False
        assert "Failed to list system properties" in result.message
        assert result.count == 0


class TestGetSystemProperty:
    """Test cases for get_system_property function."""

    @patch('servicenow_mcp.tools.system_properties.requests.get')
    def test_get_system_property_success(self, mock_get, mock_config, mock_auth_manager):
        """Test successful retrieval of a system property."""
        mock_response = Mock()
        mock_response.raise_for_status.return_value = None
        mock_response.json.return_value = {
            "result": [
                {
                    "sys_id": "1234567890",
                    "name": "glide.email.smtp.active",
                    "value": "true",
                    "description": "Enable SMTP email",
                    "category": "email"
                }
            ]
        }
        mock_get.return_value = mock_response

        params = GetSystemPropertyParams(property_name="glide.email.smtp.active")
        result = get_system_property(mock_config, mock_auth_manager, params)

        assert result.success is True
        assert result.data is not None
        assert result.data["name"] == "glide.email.smtp.active"

    @patch('servicenow_mcp.tools.system_properties.requests.get')
    def test_get_system_property_not_found(self, mock_get, mock_config, mock_auth_manager):
        """Test handling when system property is not found."""
        mock_response = Mock()
        mock_response.raise_for_status.return_value = None
        mock_response.json.return_value = {"result": []}
        mock_get.return_value = mock_response

        params = GetSystemPropertyParams(property_name="nonexistent.property")
        result = get_system_property(mock_config, mock_auth_manager, params)

        assert result.success is False
        assert "not found" in result.message
        assert result.data is None


if __name__ == "__main__":
    pytest.main([__file__])