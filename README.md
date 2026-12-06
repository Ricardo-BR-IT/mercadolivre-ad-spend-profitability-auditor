# MercadoLivre Ad-Spend Profitability Auditor (CHROME_EXTENSION)

Real-time side panel overlay that scrapes live Mercado Livre ad-spend data and cross-references it with Asaas/Bling ERP margins to calculate true net profit per SKU after platform fees, taxes, and shipping subsidies. Prevents 'hidden loss' by auto-triggering pause commands on campaigns where ROI drops below 15%.

- **Live Cloud Console & OAuth Install:** https://www.cronorio.com.br/platform-hub/apps/chrome_extension/mercadolivre-ad-spend-profitability-auditor
- **REST Execution Endpoint:** `https://www.cronorio.com.br/platform-hub/api/chrome_extension/mercadolivre-ad-spend-profitability-auditor/execute`
- **Webhook Receiver:** `https://www.cronorio.com.br/platform-hub/webhooks/chrome_extension/mercadolivre-ad-spend-profitability-auditor`
- **Commercial License (Stripe / PIX):** https://www.cronorio.com.br/venture-studio/apps/mercadolivre-ad-spend-profitability-auditor/checkout.php?plan=Pro&amount=79

## Run Tests Locally
```bash
pytest test_handler.py -v
```
