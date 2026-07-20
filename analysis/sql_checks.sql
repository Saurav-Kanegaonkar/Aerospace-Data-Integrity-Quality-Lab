-- Aerospace Data Integrity Quality Lab
-- Equivalent SQL checks for source-style manufacturing extracts.

-- 1. Duplicate production order keys.
select
  production_order_id,
  count(*) as duplicate_rows,
  sum(planned_qty * unit_cost_usd) as estimated_order_exposure_usd
from production_orders
group by production_order_id
having count(*) > 1;

-- 2. Missing planner ownership on production orders.
select
  production_order_id,
  product_id,
  line,
  order_status
from production_orders
where planner is null or trim(planner) = '';

-- 3. Orphan quality inspection records.
select
  qi.inspection_id,
  qi.production_order_id,
  qi.product_id,
  qi.inspection_stage,
  qi.inspected_qty,
  qi.defect_qty
from quality_inspections qi
left join production_orders po
  on qi.production_order_id = po.production_order_id
where po.production_order_id is null;

-- 4. Defective inspections missing defect classification.
select
  inspection_id,
  production_order_id,
  product_id,
  defect_qty,
  disposition
from quality_inspections
where defect_qty > 0
  and (defect_mode is null or trim(defect_mode) = '');

-- 5. Supplier receipt integrity exceptions.
select
  receipt_id,
  supplier_id,
  supplier_name,
  ordered_qty,
  received_qty,
  rejected_qty,
  coa_on_file,
  julianday(receipt_date) - julianday(due_date) as late_days
from supplier_receipts
where coa_on_file = 'N'
   or rejected_qty > 8
   or abs(received_qty - ordered_qty) > 10
   or julianday(receipt_date) - julianday(due_date) > 5;

-- 6. Inventory traceability and accuracy exceptions.
select
  movement_id,
  warehouse,
  movement_type,
  reference_id,
  physical_qty_after - system_qty_after as variance_qty,
  cycle_count_owner
from inventory_movements
where reference_id is null
   or trim(reference_id) = ''
   or abs(physical_qty_after - system_qty_after) > 12
   or (movement_type = 'cycle_count' and (cycle_count_owner is null or trim(cycle_count_owner) = ''));

-- 7. Accessibility readiness gaps.
select
  dataset_id,
  table_name,
  source_system,
  data_steward,
  refresh_sla,
  last_refresh_utc,
  definition_status,
  access_review_status
from accessibility_catalog
where definition_status <> 'Certified'
   or access_review_status <> 'Current';

-- 8. Owner triage queue for recurring oversight.
select
  assigned_owner,
  severity,
  count(*) as exception_count,
  sum(estimated_exposure_usd) as estimated_exposure_usd
from data_quality_exceptions
group by assigned_owner, severity
order by estimated_exposure_usd desc;
