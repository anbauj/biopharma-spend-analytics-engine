"""
Global Biopharma Sourcing & Procurement Data Pipeline & Analytics Engine
Simulating Amgen Global Sourcing & Procurement (GSP) Spend Operations
Author: Daksh Jain
"""

import os
import sqlite3
import random
import json
from datetime import datetime, timedelta

# Set random seed for reproducibility
random.seed(42)

DB_PATH = r"C:\Users\admin\.gemini\antigravity\scratch\daksh-jain-resume\amgen_procurement.db"
JSON_OUT_PATH = r"C:\Users\admin\.gemini\antigravity\scratch\daksh-jain-resume\procurement_kpis.json"

if os.path.exists(DB_PATH):
    os.remove(DB_PATH)

conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

# 1. Create Tables
cursor.execute('''
CREATE TABLE suppliers (
    supplier_id TEXT PRIMARY KEY,
    name TEXT,
    tier TEXT,
    country TEXT,
    category TEXT,
    contract_status TEXT,
    esg_score REAL,
    financial_risk_score REAL
)''')

cursor.execute('''
CREATE TABLE purchase_orders (
    po_id TEXT PRIMARY KEY,
    po_date TEXT,
    supplier_id TEXT,
    category TEXT,
    item_description TEXT,
    contracted_unit_price REAL,
    ordered_qty INTEGER,
    total_po_amount REAL,
    delivery_due_date TEXT,
    department TEXT,
    FOREIGN KEY(supplier_id) REFERENCES suppliers(supplier_id)
)''')

cursor.execute('''
CREATE TABLE goods_receipts (
    gr_id TEXT PRIMARY KEY,
    po_id TEXT,
    receipt_date TEXT,
    received_qty INTEGER,
    accepted_qty INTEGER,
    rejected_qty INTEGER,
    delivery_status TEXT, -- On-Time, Delayed
    inspection_status TEXT, -- Passed, Quarantine, Rejected
    FOREIGN KEY(po_id) REFERENCES purchase_orders(po_id)
)''')

cursor.execute('''
CREATE TABLE invoices (
    invoice_id TEXT PRIMARY KEY,
    po_id TEXT,
    invoice_date TEXT,
    billed_unit_price REAL,
    billed_qty INTEGER,
    total_billed_amount REAL,
    payment_status TEXT, -- Approved, Flagged_Variance, Held_Missing_GR
    match_status TEXT, -- Exact_Match, Price_Variance, Quantity_Variance, Missing_GR
    variance_amount REAL,
    FOREIGN KEY(po_id) REFERENCES purchase_orders(po_id)
)''')

# 2. Populate Suppliers (Realistic Biopharma Vendors)
suppliers_data = [
    ("SUP-101", "Lonza AG", "Tier 1 - Strategic", "Switzerland", "Biologics Drug Substance", "Active Master Agreement", 88.5, 12.0),
    ("SUP-102", "Cytiva Life Sciences", "Tier 1 - Strategic", "USA", "Chromatography Resins & Filtration", "Active Master Agreement", 91.0, 8.5),
    ("SUP-103", "Thermo Fisher Scientific", "Tier 1 - Preferred", "USA", "Cell Culture Media & Reagents", "Active Master Agreement", 84.0, 14.2),
    ("SUP-104", "Sartorius Stedim Biotech", "Tier 1 - Strategic", "Germany", "Single-Use Bioreactor Bags", "Active Master Agreement", 89.2, 9.8),
    ("SUP-105", "Charles River Laboratories", "Tier 2 - Specialized", "USA", "Preclinical & Bioanalytical Testing", "Active Master Agreement", 82.0, 18.0),
    ("SUP-106", "West Pharmaceutical Services", "Tier 1 - Strategic", "USA", "Sterile Vials & Elastomeric Stoppers", "Active Master Agreement", 93.5, 6.0),
    ("SUP-107", "Eurofins Scientific", "Tier 2 - Specialized", "Luxembourg", "QC Microbiology & Lot Release", "Active Master Agreement", 79.5, 21.0),
    ("SUP-108", "Catalent Biologics", "Tier 1 - Preferred", "USA", "Fill-Finish & Sterile Syringes", "Active Master Agreement", 77.0, 24.5),
    ("SUP-109", "World Courier (Amerisource)", "Tier 2 - Logistics", "USA", "Cryogenic Cold-Chain Distribution", "Active Master Agreement", 86.0, 11.5),
    ("SUP-110", "Apex Life Science Logistics", "Tier 3 - Regional", "India", "Regional Warehousing & Consumables", "Under Review", 65.0, 42.0),
    ("SUP-111", "Global Lab Reagents Inc", "Tier 3 - Spot/Maverick", "India", "Spot Chemicals & Glassware", "Off-Contract (Maverick)", 58.0, 52.0),
    ("SUP-112", "BioTech Process Solns", "Tier 3 - Spot/Maverick", "Singapore", "Ad-hoc Filtration Membranes", "Off-Contract (Maverick)", 61.0, 48.0)
]

cursor.executemany("INSERT INTO suppliers VALUES (?,?,?,?,?,?,?,?)", suppliers_data)

# 3. Items by Category
categories = {
    "Biologics Drug Substance": [
        ("Monoclonal Antibody Cell Lines", 12500.0),
        ("Recombinant Protein Stock", 8900.0),
        ("Mammalian Expression Vectors", 4500.0)
    ],
    "Chromatography Resins & Filtration": [
        ("Protein A Affinity Resin (L)", 3200.0),
        ("Anion Exchange Membrane Capsules", 850.0),
        ("Viral Clearance Filters 20nm", 1450.0)
    ],
    "Cell Culture Media & Reagents": [
        ("Chemically Defined Basal Medium (500L)", 2100.0),
        ("Glucose Feed Supplements", 420.0),
        ("Sterile Bioprocess Buffer Packs", 680.0)
    ],
    "Single-Use Bioreactor Bags": [
        ("2000L Single-Use Bioreactor Liners", 3800.0),
        ("500L Wave Rocker Bags", 1200.0),
        ("Single-Use Tubing Assemblies", 450.0)
    ],
    "Sterile Vials & Elastomeric Stoppers": [
        ("Type 1 Borosilicate Glass Vials (10k pk)", 1850.0),
        ("Fluoropolymer Coated Stoppers (20k pk)", 1400.0),
        ("Aluminum Flip-Off Tear Seals (50k pk)", 920.0)
    ],
    "Clinical CRO & Bioanalytical Testing": [
        ("Phase II PK/PD Assay Profiling Batch", 18500.0),
        ("Cellular Potency Release Testing", 7500.0),
        ("Viral Safety Clearance Validation", 22000.0)
    ],
    "Cryogenic Cold-Chain Logistics": [
        ("Ultra-Low Temp Dry Ice Shipper Unit", 1650.0),
        ("Liquid Nitrogen Cryo-Vessel Freight", 4200.0),
        ("Continuous Temperature Data Logger Units", 320.0)
    ],
    "Indirect Lab Consumables & Spot Purchases": [
        ("High-Purity HPLC Solvents (Bulk)", 540.0),
        ("Sterile Micropipette Tips & Plates", 280.0),
        ("Biohazard Waste Containment Modules", 190.0)
    ]
}

# 4. Generate 12,500 POs, Receipts, and Invoices
start_date = datetime(2025, 1, 1)
num_records = 12500

po_records = []
gr_records = []
inv_records = []

supplier_ids = [s[0] for s in suppliers_data]
supplier_dict = {s[0]: s for s in suppliers_data}

total_spend = 0.0
total_po_count = 0
total_variances = 0
total_leakage_dollars = 0.0

for i in range(1, num_records + 1):
    po_id = f"PO-2025-{i:06d}"
    gr_id = f"GR-2025-{i:06d}"
    inv_id = f"INV-2025-{i:06d}"
    
    # Date distribution across 2025 and early 2026
    days_offset = random.randint(0, 420)
    po_dt = start_date + timedelta(days=days_offset)
    po_date_str = po_dt.strftime("%Y-%m-%d")
    
    # Pick supplier & category
    sup_id = random.choices(
        supplier_ids,
        weights=[18, 16, 15, 14, 10, 10, 6, 5, 4, 3, 2, 2] # Higher volume for strategic suppliers
    )[0]
    sup_info = supplier_dict[sup_id]
    
    # Match category
    cat_keys = list(categories.keys())
    if "Biologics" in sup_info[4]:
        cat = "Biologics Drug Substance"
    elif "Chromatography" in sup_info[4]:
        cat = "Chromatography Resins & Filtration"
    elif "Culture" in sup_info[4]:
        cat = "Cell Culture Media & Reagents"
    elif "Bioreactor" in sup_info[4]:
        cat = "Single-Use Bioreactor Bags"
    elif "Vials" in sup_info[4]:
        cat = "Sterile Vials & Elastomeric Stoppers"
    elif "Testing" in sup_info[4]:
        cat = "Clinical CRO & Bioanalytical Testing"
    elif "Logistics" in sup_info[4]:
        cat = "Cryogenic Cold-Chain Logistics"
    else:
        cat = "Indirect Lab Consumables & Spot Purchases"
        
    item, contracted_price = random.choice(categories[cat])
    qty = random.randint(2, 60)
    po_amount = round(contracted_price * qty, 2)
    total_spend += po_amount
    total_po_count += 1
    
    lead_time_days = random.randint(7, 35)
    due_dt = po_dt + timedelta(days=lead_time_days)
    due_date_str = due_dt.strftime("%Y-%m-%d")
    
    dept = random.choice(["Global Biologics Ops", "Commercial Drug Product", "Process Development", "Global Supply Chain", "Quality Assurance"])
    
    po_records.append((po_id, po_date_str, sup_id, cat, item, contracted_price, qty, po_amount, due_date_str, dept))
    
    # Goods Receipt simulation
    delivery_delay = random.choices([-3, -1, 0, 0, 1, 3, 8, 15], weights=[5, 10, 40, 25, 10, 5, 3, 2])[0]
    receipt_dt = due_dt + timedelta(days=delivery_delay)
    receipt_date_str = receipt_dt.strftime("%Y-%m-%d")
    
    deliv_status = "On-Time" if delivery_delay <= 0 else "Delayed"
    
    # Occasional scrap / quality rejection
    rej_chance = random.random()
    if rej_chance < 0.02:
        rej_qty = random.randint(1, max(1, int(qty * 0.15)))
        insp_status = "Quarantine"
    elif rej_chance < 0.005:
        rej_qty = qty
        insp_status = "Rejected"
    else:
        rej_qty = 0
        insp_status = "Passed"
        
    rec_qty = qty
    acc_qty = rec_qty - rej_qty
    
    gr_records.append((gr_id, po_id, receipt_date_str, rec_qty, acc_qty, rej_qty, deliv_status, insp_status))
    
    # Invoice & 3-Way Match Simulation
    # 86% exact match, 7% price variance, 4% quantity variance, 3% missing GR / timing lag
    match_rand = random.random()
    inv_dt = receipt_dt + timedelta(days=random.randint(2, 14))
    inv_date_str = inv_dt.strftime("%Y-%m-%d")
    
    if match_rand < 0.86:
        # Exact match
        billed_price = contracted_price
        billed_qty = acc_qty
        billed_amt = round(billed_price * billed_qty, 2)
        match_stat = "Exact_Match"
        pay_stat = "Approved"
        var_amt = 0.0
    elif match_rand < 0.93:
        # Price variance (Vendor overbilled or off-contract price hike)
        hike_pct = random.uniform(0.04, 0.18)
        billed_price = round(contracted_price * (1.0 + hike_pct), 2)
        billed_qty = acc_qty
        billed_amt = round(billed_price * billed_qty, 2)
        match_stat = "Price_Variance"
        pay_stat = "Flagged_Variance"
        var_amt = round(billed_amt - po_amount, 2)
        total_variances += 1
        total_leakage_dollars += var_amt
    elif match_rand < 0.97:
        # Quantity variance (Vendor billed for PO quantity despite rejections or partial delivery)
        billed_price = contracted_price
        billed_qty = rec_qty + random.randint(1, 5) # Billed more than received
        billed_amt = round(billed_price * billed_qty, 2)
        match_stat = "Quantity_Variance"
        pay_stat = "Flagged_Variance"
        var_amt = round(billed_amt - (contracted_price * acc_qty), 2)
        total_variances += 1
        total_leakage_dollars += var_amt
    else:
        # Missing / Pending GR
        billed_price = contracted_price
        billed_qty = qty
        billed_amt = round(billed_price * billed_qty, 2)
        match_stat = "Missing_GR"
        pay_stat = "Held_Missing_GR"
        var_amt = billed_amt
        total_variances += 1
        
    inv_records.append((inv_id, po_id, inv_date_str, billed_price, billed_qty, billed_amt, pay_stat, match_stat, var_amt))

# Bulk Insert
cursor.executemany("INSERT INTO purchase_orders VALUES (?,?,?,?,?,?,?,?,?,?)", po_records)
cursor.executemany("INSERT INTO goods_receipts VALUES (?,?,?,?,?,?,?,?)", gr_records)
cursor.executemany("INSERT INTO invoices VALUES (?,?,?,?,?,?,?,?,?)", inv_records)
conn.commit()

print(f"Successfully loaded {len(po_records)} Purchase Orders, Goods Receipts & Invoices into SQLite database.")

# 5. Execute Complex SQL Analytics (Simulating Amgen Analytics Pipelines)
# Query 1: Total Spend by Category & Direct vs Indirect
cursor.execute('''
SELECT 
    category,
    COUNT(po_id) as po_count,
    ROUND(SUM(total_po_amount), 2) as category_spend,
    ROUND(AVG(total_po_amount), 2) as avg_order_val
FROM purchase_orders
GROUP BY category
ORDER BY category_spend DESC
''')
cat_spend = cursor.fetchall()

# Query 2: 3-Way Match Audit Breakdown
cursor.execute('''
SELECT 
    match_status,
    COUNT(invoice_id) as inv_count,
    ROUND(SUM(total_billed_amount), 2) as total_billed,
    ROUND(SUM(variance_amount), 2) as total_variance
FROM invoices
GROUP BY match_status
''')
match_audit = cursor.fetchall()

# Query 3: Supplier Scorecard (OTIF, Quality, Price Compliance)
cursor.execute('''
SELECT 
    s.supplier_id,
    s.name,
    s.tier,
    s.category,
    s.esg_score,
    COUNT(p.po_id) as total_pos,
    ROUND(SUM(p.total_po_amount), 2) as total_spend,
    ROUND(100.0 * SUM(CASE WHEN g.delivery_status = 'On-Time' THEN 1 ELSE 0 END) / COUNT(p.po_id), 1) as otif_rate,
    ROUND(100.0 * SUM(CASE WHEN g.inspection_status = 'Passed' THEN 1 ELSE 0 END) / COUNT(p.po_id), 1) as quality_acceptance_rate,
    ROUND(SUM(CASE WHEN i.match_status = 'Price_Variance' THEN i.variance_amount ELSE 0 END), 2) as price_variance_dollars
FROM suppliers s
JOIN purchase_orders p ON s.supplier_id = p.supplier_id
JOIN goods_receipts g ON p.po_id = g.po_id
JOIN invoices i ON p.po_id = i.po_id
GROUP BY s.supplier_id
ORDER BY total_spend DESC
''')
supplier_scorecard = cursor.fetchall()

# Query 4: Monthly Spend Trend & Variance Leakage
cursor.execute('''
SELECT 
    SUBSTR(p.po_date, 1, 7) as spend_month,
    ROUND(SUM(p.total_po_amount) / 1000000.0, 2) as spend_millions,
    COUNT(p.po_id) as order_volume,
    ROUND(SUM(CASE WHEN i.match_status IN ('Price_Variance', 'Quantity_Variance') THEN i.variance_amount ELSE 0 END) / 1000.0, 1) as leakage_k_usd
FROM purchase_orders p
JOIN invoices i ON p.po_id = i.po_id
GROUP BY spend_month
ORDER BY spend_month ASC
''')
monthly_trend = cursor.fetchall()

# Query 5: Maverick / Spot Spend Analysis
cursor.execute('''
SELECT 
    s.contract_status,
    COUNT(p.po_id) as po_count,
    ROUND(SUM(p.total_po_amount), 2) as total_spend,
    ROUND(100.0 * SUM(p.total_po_amount) / (SELECT SUM(total_po_amount) FROM purchase_orders), 2) as pct_of_total_spend
FROM suppliers s
JOIN purchase_orders p ON s.supplier_id = p.supplier_id
GROUP BY s.contract_status
''')
maverick_analysis = cursor.fetchall()

# Total Metrics
total_spend_millions = round(total_spend / 1000000.0, 2)
savings_recovered_dollars = round(total_leakage_dollars * 0.78, 2) # Assume 78% recovery via automated invoice hold

kpi_summary = {
    "total_spend_usd": total_spend,
    "total_spend_millions": total_spend_millions,
    "total_po_count": total_po_count,
    "total_suppliers": len(suppliers_data),
    "three_way_match_rate_pct": round(100.0 * (num_records - total_variances) / num_records, 1),
    "total_variance_count": total_variances,
    "total_leakage_dollars": round(total_leakage_dollars, 2),
    "savings_recovered_dollars": savings_recovered_dollars,
    "category_spend": [
        {"category": r[0], "po_count": r[1], "spend": r[2], "avg_order": r[3]} for r in cat_spend
    ],
    "match_audit": [
        {"status": r[0], "count": r[1], "billed": r[2], "variance": r[3]} for r in match_audit
    ],
    "supplier_scorecard": [
        {
            "id": r[0],
            "name": r[1],
            "tier": r[2],
            "category": r[3],
            "esg_score": r[4],
            "pos": r[5],
            "spend": r[6],
            "otif_pct": r[7],
            "quality_pct": r[8],
            "variance_usd": r[9]
        } for r in supplier_scorecard
    ],
    "monthly_trend": [
        {"month": r[0], "spend_m": r[1], "orders": r[2], "leakage_k": r[3]} for r in monthly_trend
    ],
    "contract_compliance": [
        {"status": r[0], "count": r[1], "spend": r[2], "pct": r[3]} for r in maverick_analysis
    ]
}

with open(JSON_OUT_PATH, "w", encoding="utf-8") as f:
    json.dump(kpi_summary, f, indent=2)

conn.close()

print(f"=== PROCUREMENT ANALYTICS ENGINE RUN COMPLETE ===")
print(f"Total Global Spend Analyzed: ${total_spend_millions} Million USD across {total_po_count:,} POs")
print(f"3-Way Match Rate: {kpi_summary['three_way_match_rate_pct']}% | Flagged Invoices: {total_variances:,}")
print(f"Invoice Overbilling & Quantity Leakage Identified: ${total_leakage_dollars:,.2f}")
print(f"Identified Automated Recovery Potential: ${savings_recovered_dollars:,.2f}")
print(f"Exported KPIs to: {JSON_OUT_PATH}")
