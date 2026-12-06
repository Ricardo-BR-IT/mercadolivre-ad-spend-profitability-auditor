import pytest
from decimal import Decimal
from handler import execute_action, handle_webhook

@pytest.fixture
def base_payload():
    return {
        "sku_id": "ML-99283-X",
        "revenue": 2000.0,
        "ad_spend_daily": 450.5,
        "platform_fee_rate": 0.16,
        "shipping_subsidy_cost": 22.4,
        "tax_burden_percentage": 0.085,
        "target_roi_floor": 0.15,
        "is_auto_pause_enabled": True
    }

def test_sync_ad_spend_metrics_invariants(base_payload):
    """Test sync action with tenant context."""
    ctx = {"access_token": "test_token_123"}
    result = execute_action("sync_ad_spend_metrics", base_payload, ctx)
    
    assert result["status"] == "synced"
    assert result["authenticated"] is True
    assert "timestamp" in result

def test_calculate_net_sku_margin_edge_cases():
    """Test margin calculation with zero ad spend and high tax/fee scenarios."""
    payload = {
        "revenue": 1000.0,
        "ad_spend_daily": 0.0,
        "platform_fee_rate": 0.20,
        "shipping_subsidy_cost": 50.0,
        "tax_burden_percentage": 0.10
    }
    result = execute_action("calculate_net_sku_margin", payload, {})
    
    # Costs: 200 (fee) + 100 (tax) + 50 (ship) = 350. Profit: 1000 - 350 = 650
    assert result["net_profit"] == 650.0
    assert result["roi"] == 0.0
    assert result["breakdown"]["total_costs"] == 350.0

def test_trigger_campaign_pause_threshold_logic(base_payload):
    """Test auto-pause logic when ROI falls below threshold."""
    # Revenue 2000, Costs: 320(fee) + 450.5(ad) + 22.4(ship) + 170(tax) = 962.9
    # Profit: 1037.1. ROI: 1037.1 / 450.5 = 2.302
    result = execute_action("trigger_campaign_pause_threshold", base_payload, {})
    assert result["action_required"] is False
    assert result["current_roi"] > 2.0

    # Force pause by setting high threshold
    base_payload["target_roi_floor"] = 5.0
    result_pause = execute_action("trigger_campaign_pause_threshold", base_payload, {})
    assert result_pause["action_required"] is True

def test_handle_webhook_event_types():
    """Test webhook classification and handling."""
    ctx = {"tenant_id": "test_tenant"}
    
    # Valid event
    res = handle_webhook("orders/paid", {"id": 1}, ctx)
    assert res["handled"] is True
    assert res["event_type"] == "orders/paid"
    
    # Invalid event
    res_invalid = handle_webhook("unknown.event", {}, ctx)
    assert res_invalid["handled"] is False
    assert "error" in res_invalid

def test_boundary_resilience():
    """Test extreme values and missing keys."""
    # Test empty payload
    result = execute_action("calculate_net_sku_margin", {}, {})
    assert result["net_profit"] == 0.0
    
    # Test negative revenue (should handle as 0 or negative profit)
    neg_payload = {"revenue": -100.0}
    result_neg = execute_action("calculate_net_sku_margin", neg_payload, {})
    assert result_neg["net_profit"] < 0

def test_unsupported_action_raises():
    """Verify error handling for undefined actions."""
    with pytest.raises(ValueError, match="Unsupported action"):
        execute_action("invalid_action_name", {}, {})