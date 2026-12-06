import json
import hashlib
import hmac
import re
from decimal import Decimal, ROUND_HALF_UP
from datetime import datetime
from typing import Dict, Any, Optional

def _to_dec(val: Any) -> Decimal:
    return Decimal(str(val)).quantize(Decimal("0.0001"), rounding=ROUND_HALF_UP)

def calculate_net_margin(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Calculates true net profit per SKU after platform fees, taxes, and shipping."""
    revenue = _to_dec(payload.get("revenue", 0))
    ad_spend = _to_dec(payload.get("ad_spend_daily", 0))
    fee_rate = _to_dec(payload.get("platform_fee_rate", 0))
    shipping = _to_dec(payload.get("shipping_subsidy_cost", 0))
    tax_rate = _to_dec(payload.get("tax_burden_percentage", 0))
    
    platform_fee = revenue * fee_rate
    tax_amount = revenue * tax_rate
    total_costs = ad_spend + platform_fee + shipping + tax_amount
    net_profit = revenue - total_costs
    roi = (net_profit / ad_spend) if ad_spend > 0 else Decimal("0")
    
    return {
        "net_profit": float(net_profit),
        "roi": float(roi),
        "breakdown": {
            "platform_fee": float(platform_fee),
            "tax_amount": float(tax_amount),
            "total_costs": float(total_costs)
        }
    }

def verify_webhook_signature(payload: str, signature: str, secret: str) -> bool:
    """Validates HMAC-SHA256 signature for incoming ERP webhooks."""
    expected = hmac.new(secret.encode(), payload.encode(), hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected, signature)

def execute_action(action: str, payload: Dict[str, Any], tenant_ctx: Dict[str, Any]) -> Dict[str, Any]:
    """Core FinOps logic for MercadoLivre Ad-Spend Auditor."""
    if action == "calculate_net_sku_margin":
        return calculate_net_margin(payload)
    
    elif action == "sync_ad_spend_metrics":
        # Simulate sync logic; if access_token exists, ready for httpx integration
        token = tenant_ctx.get("access_token")
        return {"status": "synced", "timestamp": datetime.utcnow().isoformat(), "authenticated": bool(token)}
    
    elif action == "trigger_campaign_pause_threshold":
        margin_data = calculate_net_margin(payload)
        threshold = _to_dec(payload.get("target_roi_floor", 0.15))
        should_pause = Decimal(str(margin_data["roi"])) < threshold
        return {
            "action_required": should_pause and payload.get("is_auto_pause_enabled", False),
            "current_roi": margin_data["roi"],
            "threshold": float(threshold)
        }
    
    raise ValueError(f"Unsupported action: {action}")

def handle_webhook(event_type: str, payload: Dict[str, Any], tenant_ctx: Dict[str, Any]) -> Dict[str, Any]:
    """Classifies and processes ERP/Marketplace webhook events."""
    valid_events = ["invoice.payment_failed", "orders/paid", "order.created"]
    if event_type not in valid_events:
        return {"handled": False, "error": "Unknown event type"}
    
    # Logic for automated FinOps reaction
    result = {}
    if event_type == "orders/paid":
        result = execute_action("sync_ad_spend_metrics", payload, tenant_ctx)
    
    return {
        "handled": True,
        "event_type": event_type,
        "processed_at": datetime.utcnow().isoformat(),
        "result": result
    }

# Example usage/validation
if __name__ == "__main__":
    sample_payload = {
        "sku_id": "ML-99283-X", 
        "revenue": 2000.0,
        "ad_spend_daily": 450.5, 
        "platform_fee_rate": 0.16, 
        "shipping_subsidy_cost": 22.4, 
        "tax_burden_percentage": 0.085, 
        "target_roi_floor": 0.15, 
        "is_auto_pause_enabled": True
    }
    ctx = {"tenant_id": "mercadolivre-ad-spend-profitability-auditor"}
    print(execute_action("trigger_campaign_pause_threshold", sample_payload, ctx))