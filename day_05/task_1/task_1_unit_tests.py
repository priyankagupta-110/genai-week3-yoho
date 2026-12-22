from unittest.mock import patch
from app.tools import get_customer_info, get_order_details

@patch("app.tools.fetch_customer_from_db")
def test_crm_tool_mocked(mock_db):
    mock_db.return_value = {"customer_id": "CUST-102", "name": "Rahul Sharma", "tier": "Gold"}
    result = get_customer_info("cust-102")
    mock_db.assert_called_once_with("CUST-102")
    assert result["name"] == "Rahul Sharma"
    assert result["tier"] == "Gold"

@patch("app.tools.fetch_order_from_db")
def test_order_tool_mocked(mock_db):
    mock_db.return_value = {"order_id": "ORD-5001", "status": "Shipped"}
    result = get_order_details("ord-5001")
    mock_db.assert_called_once_with("ORD-5001")
    assert result["status"] == "Shipped"
