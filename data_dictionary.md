# Data Dictionary

The project uses deterministic synthetic data. The files are designed to look like source extracts from ERP, QMS, procurement, inventory, and data-governance processes in an aerospace electronics manufacturing environment.

## `data/production_orders.csv`

| Field | Meaning |
| --- | --- |
| `production_order_id` | Work order key from the production planning system. |
| `product_id` | Manufactured product identifier. |
| `product_description` | Human-readable product description. |
| `product_family` | Product family used for segmentation. |
| `line` | Production or test line. |
| `planned_qty` | Planned build quantity. |
| `produced_qty` | Completed quantity. |
| `scrap_qty` | Scrapped quantity associated with the order. |
| `unit_cost_usd` | Synthetic unit cost for exposure estimation. |
| `start_date`, `due_date`, `completed_date` | Order schedule dates. |
| `planner` | Owner responsible for order follow-up. |
| `order_status` | Current order status or controlled duplicate marker. |

## `data/quality_inspections.csv`

| Field | Meaning |
| --- | --- |
| `inspection_id` | QMS inspection record key. |
| `production_order_id` | Work order reference expected to match `production_orders`. |
| `product_id` | Inspected product. |
| `inspection_date` | Date of inspection. |
| `inspection_stage` | Incoming, in-process, final, or dock-audit stage. |
| `inspector` | Inspector name. |
| `inspected_qty` | Quantity inspected. |
| `defect_qty` | Units with defects. |
| `defect_mode` | Defect classification for pareto analysis. |
| `disposition` | Pass, rework, scrap, use-as-is, or MRB review. |
| `mrb_required` | Whether material review board action is required. |

## `data/supplier_receipts.csv`

| Field | Meaning |
| --- | --- |
| `receipt_id` | Receiving transaction key. |
| `supplier_id`, `supplier_name` | Supplier identifier and display name. |
| `material_category` | Material category purchased. |
| `purchase_order_id` | PO reference. |
| `ordered_qty`, `received_qty`, `rejected_qty` | Quantity fields for receipt reconciliation. |
| `due_date`, `receipt_date` | Scheduled and actual receipt dates. |
| `coa_on_file` | Certificate-of-analysis evidence flag. |
| `buyer` | Buyer responsible for follow-up. |

## `data/inventory_movements.csv`

| Field | Meaning |
| --- | --- |
| `movement_id` | Inventory transaction key. |
| `movement_date` | Date of transaction. |
| `product_id`, `product_family` | Material moved. |
| `warehouse` | Inventory location. |
| `movement_type` | Issue, receipt, cycle count, scrap adjustment, or supplier return. |
| `reference_id` | Work order or receipt reference. |
| `quantity` | Movement quantity. |
| `system_qty_after`, `physical_qty_after` | System and physical balances after the transaction. |
| `unit_cost_usd` | Synthetic unit cost for variance exposure. |
| `cycle_count_owner` | Owner for cycle-count follow-up. |

## `data/accessibility_catalog.csv`

| Field | Meaning |
| --- | --- |
| `dataset_id` | Dataset metadata key. |
| `table_name` | Dataset or table covered by governance metadata. |
| `source_system` | ERP, QMS, derived layer, or BI semantic layer. |
| `data_steward`, `business_owner` | Technical and business owners. |
| `refresh_sla` | Expected refresh freshness. |
| `last_refresh_utc` | Last recorded refresh timestamp. |
| `definition_status` | Certification status for business definitions. |
| `access_review_status` | Current, due, or overdue access review status. |
| `primary_users` | Primary stakeholder group. |

## `data/data_quality_exceptions.csv`

| Field | Meaning |
| --- | --- |
| `exception_id` | Derived exception key. |
| `source_table` | Source table where the exception was detected. |
| `issue_type` | Standardized issue category. |
| `record_key` | Source record requiring review. |
| `severity` | Medium or High. |
| `issue_summary` | Plain-language explanation. |
| `estimated_exposure_usd` | Synthetic exposure estimate for triage ranking. |
| `assigned_owner` | Responsible operating group. |
| `recommended_action` | Action tied to the exception category. |
