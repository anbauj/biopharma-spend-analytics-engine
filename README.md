# Global Biopharma Sourcing & Spend Analytics Intelligence Engine

> **Enterprise Procurement Data Mart · SQL 3-Way PO/GR/Invoice Reconciliation · Invoice Leakage Recovery · Interactive Executive Spend & OTIF Dashboard**

---

## Executive Summary

This project implements an institutional **Biopharma Sourcing & Spend Analytics Intelligence Engine** processing **12,500 transactional Purchase Orders, Goods Receipts, and Accounts Payable Invoices** totaling **$1.53B (`$1,528.61M`) in enterprise spend** across Direct Biologics, Clinical CRO/Bioanalytical Testing, Chromatography Resins, Single-Use Bioreactor Bags, and Indirect Lab Consumables.

### Verified Pipeline KPIs (`procurement_kpis.json`)
| Metric | Value |
| :--- | :---: |
| **Total Enterprise Spend Analyzed** | **$1,528.61M ($1.53B)** |
| **Purchase Orders & Invoices Reconciled** | **12,500** |
| **Automated SQL 3-Way Match Rate** | **85.5%** (`10,693` Exact Matches) |
| **Flagged Billing / Price / Quantity Variances** | **1,807 Exceptions** (`$18.74M` Invoice Leakage) |
| **Recovered Cost Savings** | **$14.61M** |
| **Master Agreement Contract Compliance** | **99.43%** (`$1,519.88M` On-Contract) |

### 3-Way Reconciliation Breakdown
* **Exact Match:** `10,693` orders (`$1,308.94M` billed, `$0` variance)
* **Price Variance:** `890` exceptions (`$11.75M` variance)
* **Quantity Variance:** `545` exceptions (`$6.99M` variance)
* **Missing Goods Receipt (`Missing_GR`):** `372` exceptions (`$41.66M` held prior to disbursement)

---

## Quickstart

### 1. Run the SQL Spend Cube & 3-Way Matching Pipeline
```bash
python procurement_pipeline.py
```
This builds the relational SQLite procurement data mart, executes automated 3-way reconciliation across POs, Goods Receipts, and Invoices, computes supplier OTIF/quality/ESG scorecards, and exports `procurement_kpis.json`.

### 2. Launch the Interactive Executive Spend Dashboard
Open `index.html` in any browser (or enable **GitHub Pages** on `main` / `/ (root)`) to explore:
* Category spend cube & tail-spend breakdown
* Monthly spend vs. invoice leakage trendlines
* Supplier concentration risk curves & On-Time In-Full (`OTIF`) / Quality / ESG performance scorecards
* Contract compliance vs. maverick spend tracking

---

## Repository Structure
```text
biopharma-spend-analytics-engine/
├── procurement_pipeline.py   # End-to-end Python + SQLite dimensional spend cube & 3-way matching engine
├── procurement_kpis.json     # Verified aggregated KPI, supplier scorecard & variance audit output
├── index.html                # Interactive Executive Spend Analytics & Supplier OTIF Dashboard
├── requirements.txt
└── README.md
```

---

## Author
**Daksh Jain**  
B.Tech Biomedical Engineering | Thapar Institute of Engineering & Technology (TIET)  
*Focus:* Data Engineering, SQL Analytics, Risk & Audit Automation, Business Intelligence
