# Executive Findings

## Summary

The lab reviewed 5,539 source rows across production orders, quality inspections, supplier receipts, inventory movements, accessibility metadata, and the derived exception register. It found 549 data quality exceptions, including 242 high-severity records and $15,780,536 of estimated reporting exposure.

## What The Analysis Says

- The largest exposure class is `duplicate_work_order_key`, with $8,249,400 of estimated exposure.
- `Supply chain` owns the largest triage queue, with 257 exceptions and 112 high-severity items.
- `Delta Plating` has the highest supplier integrity risk score because lateness, rejection rate, and certificate gaps compound.
- `ACT-506` has the highest valid-inspection defect rate at 3.87%.
- Accessibility is not certification-ready until stale refreshes, missing metric ownership, and overdue access reviews are cleared.

## Recommendations

1. Block duplicate work-order keys and orphan QMS inspection records before publishing production yield or scrap reports.
2. Move quality lab and inventory-control exceptions into a daily owner queue with severity, record key, and recommended action.
3. Treat certificate-of-analysis gaps and late supplier receipts as reporting readiness blockers for supplier scorecards.
4. Certify dataset definitions and access-review status before broadening BI access to operations and leadership.
5. Re-measure exception closure rate, high-severity aging, data freshness SLA, and owner assignment completeness after remediation.

## Caveats

The data is deterministic synthetic data designed to emulate common aerospace electronics manufacturing records. It is not a claim about any company's internal operations, quality performance, suppliers, or systems.
