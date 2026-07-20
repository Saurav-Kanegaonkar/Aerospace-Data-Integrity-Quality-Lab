# Aerospace Data Integrity Quality Lab

## Motivation

Manufacturing leaders can only act on business data when production orders, quality inspections, supplier receipts, inventory movements, and dataset access rules agree with each other. In aerospace electronics, small data integrity gaps can turn into bigger operating questions: whether yield is certified, whether supplier scorecards are fair, whether inventory accuracy can be trusted, and whether the right teams can access the right definitions.

This project treats data quality as an operating system for decision-making, not as a cleanup task after reporting has already gone out.

## What This Project Is

This is a reproducible, non-web analytics quality lab for aerospace electronics manufacturing data. It generates source-style synthetic data, inserts controlled integrity defects, runs Python checks, provides equivalent SQL checks, writes owner-ready outputs, and renders evidence images for stakeholders who need a fast but inspectable readout.

## Why This Problem Matters

Production, quality, supply chain, inventory, and leadership teams often make decisions from the same data estate but at different grains. A duplicate work order can inflate production metrics. An orphan QMS inspection can distort defect rates. Missing certificate evidence can hide supplier risk. A stale dataset or overdue access review can make otherwise accurate data inaccessible or unsafe to use.

The lab is designed around the practical question: is the data accurate, traceable, accessible, and ready to support action?

## Data Or Evidence Used

The project uses deterministic synthetic data because real ERP, QMS, supplier, inventory, and access-control extracts are not public. The source-style tables are:

- `production_orders.csv`
- `quality_inspections.csv`
- `supplier_receipts.csv`
- `inventory_movements.csv`
- `accessibility_catalog.csv`
- `data_quality_exceptions.csv`

Together they contain 5,539 reviewed rows and controlled defects that mirror common business-data oversight issues: duplicate keys, missing owners, orphan references, supplier receipt mismatches, certificate gaps, inventory variance, stale refreshes, uncertified definitions, and overdue access reviews.

## How The Project Works

The build script:

1. Generates repeatable manufacturing source data.
2. Inserts controlled data quality defects.
3. Runs integrity, accuracy, completeness, accessibility, and owner-readiness checks.
4. Writes CSV and JSON outputs to `analysis/outputs/`.
5. Renders evidence images to `docs/images/`.
6. Writes an executive findings summary from the generated results.

## Outputs Or Views

### Data Integrity Exposure

![Estimated exposure by data integrity issue](docs/images/data_integrity_exposure_by_issue.png)

This chart ranks issue types by synthetic estimated exposure. Duplicate work-order keys are the largest blocker because they can double count planned and completed production quantities before yield, scrap, or delivery metrics are trusted.

### Owner Triage Queue

![Owner triage queue by exception volume](docs/images/owner_triage_queue.png)

This view turns data quality into an operating queue. Supply chain owns the largest triage volume, while inventory control and operations planning carry material high-severity exposure.

### Supplier Integrity Risk

![Supplier integrity risk map](docs/images/supplier_integrity_risk_map.png)

This view combines rejection rate, lateness, and certificate evidence gaps so supplier follow-up is based on multiple integrity signals rather than a single late-receipt metric.

### Accessibility Readiness

![Data accessibility readiness matrix](docs/images/accessibility_readiness_matrix.png)

The readiness matrix shows which datasets are certified, access-current, and fresh enough to support broader business use.

## What The Analysis Says

- 5,539 source and exception rows were reviewed.
- 549 data quality exceptions were detected.
- 242 exceptions were high severity.
- $15.8M of synthetic estimated reporting exposure was identified.
- Duplicate work-order keys represented the largest exposure class at $8.2M.
- Supply chain owned the largest triage queue with 257 exceptions and 112 high-severity records.
- ACT-506 had the highest valid-inspection defect rate at 3.87%.
- Only 4 of 8 cataloged datasets were both definition-certified or access-current in the generated readiness layer.

## Recommendations

- Quarantine duplicate production-order extracts and orphan QMS inspections before publishing yield, scrap, or production completion metrics.
- Convert the exception register into a daily owner queue with severity, record key, source table, and recommended action.
- Treat missing certificate evidence, late receipts, and elevated rejection volume as supplier scorecard readiness blockers.
- Require certified definitions, named stewards, current access reviews, and refresh SLA compliance before expanding dataset access.
- Re-measure high-severity exception aging, owner assignment completeness, defect classification completeness, and data freshness after remediation.

## Repository Structure

```text
.
├── README.md
├── STATUS.md
├── data/
├── data_dictionary.md
├── analysis/
│   ├── analysis_plan.md
│   ├── executive_findings.md
│   ├── sql_checks.sql
│   └── outputs/
├── docs/images/
├── scripts/
└── requirements.txt
```

## How To Run Or Inspect

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python scripts/build_quality_lab.py
```

After running, inspect:

- `analysis/outputs/quality_scorecard.csv`
- `analysis/outputs/exception_summary_by_issue.csv`
- `analysis/outputs/owner_triage_queue.csv`
- `analysis/outputs/supplier_integrity_scorecard.csv`
- `analysis/outputs/product_defect_rate_summary.csv`
- `analysis/executive_findings.md`
- `analysis/sql_checks.sql`

## Caveats And Limitations

The data is synthetic and intentionally includes controlled defects. It does not represent any company's internal systems, operations, suppliers, quality performance, access model, or financial exposure. The project demonstrates a practical quality lab pattern for manufacturing business-data oversight, not a production data warehouse.
