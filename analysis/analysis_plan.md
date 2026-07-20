# Analysis Plan

## Objective

Build a reproducible quality lab for aerospace electronics manufacturing data that tests whether business data is accurate, traceable, accessible, and ready for stakeholder reporting.

## Business Questions

- Which source tables create the highest risk to production, quality, supplier, and inventory reporting?
- Which data owners need the first triage queue?
- Which defects should block certified scorecards until they are reconciled?
- Are datasets accessible enough to support recurring business oversight?

## Data-Generating Process

The data is deterministic synthetic data modeled after common manufacturing extracts:

- ERP production orders with planned quantity, completed quantity, scrap, planner, and line.
- QMS inspection records with stage, defect quantity, disposition, and MRB flags.
- Supplier receipt records with certificate evidence, rejected quantity, and lateness.
- Inventory movements with movement type, reference ID, physical/system variance, and owner.
- Accessibility metadata covering steward, refresh SLA, definition status, and access review status.

Controlled data defects are inserted so the lab can test duplicate keys, orphan references, missing ownership, supplier evidence gaps, inventory variance, stale refreshes, and uncertified datasets.

## Check Coverage

- Uniqueness: duplicate production order keys.
- Referential integrity: inspection records without matching work orders.
- Completeness: missing planner, defect mode, cycle-count owner, or reference ID.
- Accuracy: supplier receipt quantity mismatches and inventory physical/system variance.
- Integrity: certificate-of-analysis gaps, high rejection rates, late receipts, and unowned KPI definitions.
- Accessibility: stale refreshes, overdue access reviews, uncertified definitions, and owner coverage.

## Outputs

- `analysis/outputs/quality_scorecard.csv`
- `analysis/outputs/quality_scorecard.json`
- `analysis/outputs/exception_summary_by_issue.csv`
- `analysis/outputs/owner_triage_queue.csv`
- `analysis/outputs/supplier_integrity_scorecard.csv`
- `analysis/outputs/product_defect_rate_summary.csv`
- Rendered evidence images in `docs/images/`

## Decision Standard

A dataset is not ready for broader use when it contains high-severity duplicate keys, orphan references, missing ownership on operational exceptions, stale refresh metadata, uncertified definitions, or overdue access reviews.
