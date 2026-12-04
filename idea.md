Problem: eBay/Amazon resellers lose money when active listings expire unnoticed; one realistic example: a reseller lists 50 vintage video games with 30-day GTC listings, forgets to relist 8 of them, and those items sit invisible for two weeks during peak holiday sales, losing roughly $240 in expected sales.
Who: eBay and Amazon third-party resellers, especially small sellers managing dozens of active listings without dedicated listing software.
Today: They track expiry dates in phone calendars, spreadsheets, or memory, and listings silently lapse because there is no deadline alert system; this hurts revenue and wastes relisting time.
Alternatives: (1) eBay's Seller Hub shows listing end dates but offers no local expiry alerts or CSV export of expiring stock; (2) general calendar tools require manual entry of every listing date and know nothing about marketplace relist rules.
Why this wins: A local CLI that stores listings in JSON, computes days until expiry, prints expiring-soon reminders, and exports CSV—no API keys, no accounts, works offline, and fits a reseller's existing spreadsheet workflow.
VERDICT: BUILD
