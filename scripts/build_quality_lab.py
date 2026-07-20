from __future__ import annotations

import random
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
OUTPUT_DIR = ROOT / "analysis" / "outputs"
IMAGE_DIR = ROOT / "docs" / "images"
RNG = random.Random(20260720)
NP_RNG = np.random.default_rng(20260720)


PRODUCTS = [
    ("PCA-410", "Avionics control board", "Avionics", 2550, 0.985),
    ("RLY-220", "Power relay module", "Power", 1325, 0.972),
    ("SEN-118", "Pressure sensor assembly", "Sensors", 875, 0.964),
    ("COM-730", "Communication interface card", "Comms", 3110, 0.981),
    ("ACT-506", "Electromechanical actuator", "Actuation", 4680, 0.956),
    ("PSU-155", "Embedded power supply", "Power", 1960, 0.976),
]
SUPPLIERS = [
    ("SUP-101", "Aster Components", "connectors", 0.021),
    ("SUP-118", "Blue Ridge Micro", "microcontrollers", 0.013),
    ("SUP-124", "Canton Fasteners", "fasteners", 0.032),
    ("SUP-139", "Delta Plating", "surface treatment", 0.047),
    ("SUP-144", "Evergreen Circuits", "printed circuit boards", 0.028),
    ("SUP-152", "Falcon Optics", "sensor housings", 0.019),
    ("SUP-167", "Georgia Wireworks", "harnesses", 0.025),
    ("SUP-173", "Helix Metals", "machined housings", 0.038),
]
LINES = ["SMT-1", "SMT-2", "Assembly-1", "Assembly-2", "Final-Test"]
DATA_STEWARD_BY_TABLE = {
    "production_orders": "Operations planning",
    "quality_inspections": "Quality lab",
    "supplier_receipts": "Supply chain",
    "inventory_movements": "Inventory control",
    "accessibility_catalog": "Data governance",
}


def ensure_dirs() -> None:
    for directory in (DATA_DIR, OUTPUT_DIR, IMAGE_DIR):
        directory.mkdir(parents=True, exist_ok=True)


def date_range() -> list[pd.Timestamp]:
    return list(pd.date_range("2026-01-05", "2026-06-28", freq="D"))


def build_production_orders() -> pd.DataFrame:
    dates = date_range()
    rows = []
    for idx in range(720):
        product, description, family, unit_cost, base_yield = RNG.choice(PRODUCTS)
        planned_qty = RNG.choice([24, 36, 48, 60, 72, 96, 120, 144])
        start_date = RNG.choice(dates)
        late_days = max(0, int(NP_RNG.normal(1.2, 2.4)))
        due_date = start_date + pd.Timedelta(days=RNG.randint(3, 18))
        complete_date = due_date + pd.Timedelta(days=late_days - RNG.choice([0, 1, 2]))
        produced_qty = max(0, int(planned_qty * NP_RNG.normal(base_yield, 0.03)))
        scrap_qty = max(0, planned_qty - produced_qty + RNG.choice([0, 0, 0, 1, 2]))
        line = RNG.choice(LINES)
        rows.append(
            {
                "production_order_id": f"WO-{idx + 10001}",
                "product_id": product,
                "product_description": description,
                "product_family": family,
                "line": line,
                "planned_qty": planned_qty,
                "produced_qty": produced_qty,
                "scrap_qty": scrap_qty,
                "unit_cost_usd": unit_cost,
                "start_date": start_date.date().isoformat(),
                "due_date": due_date.date().isoformat(),
                "completed_date": complete_date.date().isoformat(),
                "planner": RNG.choice(["A. Patel", "M. Nguyen", "J. Robinson", "K. Shah"]),
                "order_status": RNG.choices(["Complete", "Complete", "Complete", "Hold", "Open"], weights=[72, 12, 6, 6, 4])[0],
            }
        )

    df = pd.DataFrame(rows)
    duplicate_sample = df.sample(18, random_state=12).copy()
    duplicate_sample["planned_qty"] = duplicate_sample["planned_qty"] + RNG.choice([0, 12, -12])
    duplicate_sample["order_status"] = "Duplicate extract"
    df = pd.concat([df, duplicate_sample], ignore_index=True)
    missing_planner_idx = df.sample(29, random_state=14).index
    df.loc[missing_planner_idx, "planner"] = ""
    return df


def build_quality_inspections(orders: pd.DataFrame) -> pd.DataFrame:
    defect_modes = ["solder bridge", "torque drift", "dimensional miss", "functional fail", "cosmetic finish", "label mismatch"]
    rows = []
    order_ids = orders["production_order_id"].drop_duplicates().tolist()
    for idx in range(1450):
        order_id = RNG.choice(order_ids)
        order = orders[orders["production_order_id"] == order_id].iloc[0]
        inspected_qty = RNG.randint(8, max(12, min(72, int(order["planned_qty"]))))
        base_defect = {"Avionics": 0.012, "Power": 0.018, "Sensors": 0.026, "Comms": 0.015, "Actuation": 0.033}[order["product_family"]]
        defect_qty = int(NP_RNG.binomial(inspected_qty, base_defect))
        if order["product_id"] in ["ACT-506", "SEN-118"] and RNG.random() < 0.14:
            defect_qty += RNG.randint(1, 4)
        disposition = "Pass" if defect_qty == 0 else RNG.choices(["Rework", "Use-as-is", "Scrap", "MRB review"], weights=[50, 18, 16, 16])[0]
        inspection_date = pd.to_datetime(order["completed_date"]) + pd.Timedelta(days=RNG.randint(0, 6))
        rows.append(
            {
                "inspection_id": f"QI-{idx + 50001}",
                "production_order_id": order_id,
                "product_id": order["product_id"],
                "inspection_date": inspection_date.date().isoformat(),
                "inspection_stage": RNG.choice(["incoming", "in-process", "final", "dock audit"]),
                "inspector": RNG.choice(["L. Greene", "N. Wu", "C. Rivera", "T. Hall", "D. Singh"]),
                "inspected_qty": inspected_qty,
                "defect_qty": defect_qty,
                "defect_mode": "" if defect_qty == 0 else RNG.choice(defect_modes),
                "disposition": disposition,
                "mrb_required": "Y" if disposition == "MRB review" else "N",
            }
        )
    df = pd.DataFrame(rows)
    orphan_rows = df.sample(24, random_state=22).copy()
    orphan_rows["inspection_id"] = [f"QI-X{i:03d}" for i in range(1, len(orphan_rows) + 1)]
    orphan_rows["production_order_id"] = [f"WO-MISSING-{i:03d}" for i in range(1, len(orphan_rows) + 1)]
    df = pd.concat([df, orphan_rows], ignore_index=True)
    blank_mode_idx = df[df["defect_qty"] > 0].sample(34, random_state=25).index
    df.loc[blank_mode_idx, "defect_mode"] = ""
    return df


def build_supplier_receipts() -> pd.DataFrame:
    rows = []
    dates = date_range()
    for idx in range(620):
        supplier_id, supplier_name, material, defect_rate = RNG.choice(SUPPLIERS)
        ordered_qty = RNG.choice([50, 75, 100, 125, 150, 200, 250, 300])
        received_qty = max(0, ordered_qty + RNG.choice([-15, -10, -5, 0, 0, 0, 5, 10]))
        rejected_qty = int(NP_RNG.binomial(received_qty, defect_rate))
        if supplier_id in ["SUP-139", "SUP-173"] and RNG.random() < 0.18:
            rejected_qty += RNG.randint(3, 18)
        due_date = RNG.choice(dates)
        receipt_date = due_date + pd.Timedelta(days=int(NP_RNG.normal(1.4, 3.1)))
        rows.append(
            {
                "receipt_id": f"RCV-{idx + 30001}",
                "supplier_id": supplier_id,
                "supplier_name": supplier_name,
                "material_category": material,
                "purchase_order_id": f"PO-{RNG.randint(70000, 70999)}",
                "ordered_qty": ordered_qty,
                "received_qty": received_qty,
                "rejected_qty": rejected_qty,
                "due_date": due_date.date().isoformat(),
                "receipt_date": receipt_date.date().isoformat(),
                "coa_on_file": RNG.choices(["Y", "N"], weights=[91, 9])[0],
                "buyer": RNG.choice(["S. Brown", "A. Patel", "M. Ortiz", "H. Kim"]),
            }
        )
    df = pd.DataFrame(rows)
    no_coa = df.sample(21, random_state=31).index
    df.loc[no_coa, "coa_on_file"] = "N"
    return df


def build_inventory_movements(orders: pd.DataFrame, receipts: pd.DataFrame) -> pd.DataFrame:
    rows = []
    movement_types = ["issue_to_work_order", "receipt_to_stock", "cycle_count", "scrap_adjustment", "return_to_supplier"]
    references = list(orders["production_order_id"].drop_duplicates()) + list(receipts["receipt_id"])
    for idx in range(2150):
        movement_type = RNG.choices(movement_types, weights=[46, 25, 16, 9, 4])[0]
        product, _, family, unit_cost, _ = RNG.choice(PRODUCTS)
        quantity = abs(int(NP_RNG.normal(44, 28))) + 1
        system_qty_after = abs(int(NP_RNG.normal(240, 90))) + quantity
        physical_qty_after = system_qty_after + RNG.choice([-8, -5, -3, 0, 0, 0, 0, 2, 4, 7])
        if movement_type == "cycle_count" and RNG.random() < 0.11:
            physical_qty_after += RNG.choice([-30, -22, 25, 33])
        movement_date = RNG.choice(date_range())
        rows.append(
            {
                "movement_id": f"INV-{idx + 90001}",
                "movement_date": movement_date.date().isoformat(),
                "product_id": product,
                "product_family": family,
                "warehouse": RNG.choice(["Rockmart main", "Quality hold", "Line-side kanban", "Finished goods"]),
                "movement_type": movement_type,
                "reference_id": RNG.choice(references),
                "quantity": quantity,
                "system_qty_after": system_qty_after,
                "physical_qty_after": physical_qty_after,
                "unit_cost_usd": unit_cost,
                "cycle_count_owner": RNG.choice(["Inventory control", "Production", "Quality", "Supply chain", ""]),
            }
        )
    df = pd.DataFrame(rows)
    missing_ref_idx = df.sample(37, random_state=42).index
    df.loc[missing_ref_idx, "reference_id"] = ""
    owner_idx = df[df["movement_type"] == "cycle_count"].sample(26, random_state=44).index
    df.loc[owner_idx, "cycle_count_owner"] = ""
    return df


def build_accessibility_catalog() -> pd.DataFrame:
    tables = [
        ("production_orders", "ERP", "4h", "Operations planning"),
        ("quality_inspections", "QMS", "4h", "Quality lab"),
        ("supplier_receipts", "ERP procurement", "8h", "Supply chain"),
        ("inventory_movements", "ERP inventory", "4h", "Inventory control"),
        ("data_quality_exceptions", "Derived", "24h", "Data governance"),
        ("mrb_actions", "QMS", "24h", "Quality lab"),
        ("supplier_scorecard", "Derived", "24h", "Supply chain"),
        ("executive_ops_scorecard", "BI semantic layer", "8h", "Operations planning"),
    ]
    rows = []
    for idx, (table, source, refresh_sla, steward) in enumerate(tables, start=1):
        rows.append(
            {
                "dataset_id": f"DS-{idx:03d}",
                "table_name": table,
                "source_system": source,
                "data_steward": steward,
                "business_owner": RNG.choice(["Plant operations", "Quality leadership", "Supply chain", "Finance operations"]),
                "refresh_sla": refresh_sla,
                "last_refresh_utc": (pd.Timestamp("2026-06-29 06:00") - pd.Timedelta(hours=RNG.choice([2, 3, 6, 10, 18, 30, 42]))).isoformat(),
                "definition_status": RNG.choices(["Certified", "Draft", "Needs owner"], weights=[64, 24, 12])[0],
                "access_review_status": RNG.choices(["Current", "Due", "Overdue"], weights=[65, 22, 13])[0],
                "primary_users": RNG.choice(["Operations supervisors", "Quality engineers", "Buyers", "Inventory analysts", "Leadership"]),
            }
        )
    df = pd.DataFrame(rows)
    df.loc[df["table_name"].isin(["quality_inspections", "inventory_movements"]), "access_review_status"] = "Overdue"
    df.loc[df["table_name"].isin(["supplier_scorecard", "mrb_actions"]), "definition_status"] = "Needs owner"
    return df


def write_source_data() -> dict[str, pd.DataFrame]:
    orders = build_production_orders()
    inspections = build_quality_inspections(orders)
    receipts = build_supplier_receipts()
    inventory = build_inventory_movements(orders, receipts)
    catalog = build_accessibility_catalog()
    frames = {
        "production_orders": orders,
        "quality_inspections": inspections,
        "supplier_receipts": receipts,
        "inventory_movements": inventory,
        "accessibility_catalog": catalog,
    }
    for name, frame in frames.items():
        frame.to_csv(DATA_DIR / f"{name}.csv", index=False)
    return frames


def build_exception_register(frames: dict[str, pd.DataFrame]) -> pd.DataFrame:
    orders = frames["production_orders"]
    inspections = frames["quality_inspections"]
    receipts = frames["supplier_receipts"]
    inventory = frames["inventory_movements"]
    catalog = frames["accessibility_catalog"]

    exceptions = []

    duplicate_orders = orders[orders.duplicated("production_order_id", keep=False)]
    for _, row in duplicate_orders.iterrows():
        exceptions.append(
            exception_row(
                "production_orders",
                "duplicate_work_order_key",
                row["production_order_id"],
                "High",
                "Duplicate production order keys can double count planned and completed quantities.",
                float(row["planned_qty"] * row["unit_cost_usd"]),
                "Operations planning",
            )
        )

    missing_planners = orders[orders["planner"].astype(str).str.len() == 0]
    for _, row in missing_planners.iterrows():
        exceptions.append(
            exception_row(
                "production_orders",
                "missing_data_owner",
                row["production_order_id"],
                "Medium",
                "Missing planner prevents follow-up on aging order status or master data repair.",
                float(row["planned_qty"] * row["unit_cost_usd"] * 0.12),
                "Operations planning",
            )
        )

    valid_orders = set(orders["production_order_id"])
    orphan_inspections = inspections[~inspections["production_order_id"].isin(valid_orders)]
    for _, row in orphan_inspections.iterrows():
        exceptions.append(
            exception_row(
                "quality_inspections",
                "orphan_quality_inspection",
                row["inspection_id"],
                "High",
                "Inspection record has no matching work order and should be blocked from certified yield metrics.",
                float(row["inspected_qty"] * 1200),
                "Quality lab",
            )
        )

    missing_defect_mode = inspections[(inspections["defect_qty"] > 0) & (inspections["defect_mode"].astype(str).str.len() == 0)]
    for _, row in missing_defect_mode.iterrows():
        exceptions.append(
            exception_row(
                "quality_inspections",
                "missing_defect_classification",
                row["inspection_id"],
                "Medium",
                "Defective units are not classifiable for pareto analysis or corrective action routing.",
                float(row["defect_qty"] * 1800),
                "Quality lab",
            )
        )

    receipts = receipts.assign(
        receipt_delta=lambda d: d["received_qty"] - d["ordered_qty"],
        late_days=lambda d: (pd.to_datetime(d["receipt_date"]) - pd.to_datetime(d["due_date"])).dt.days,
    )
    receipt_issues = receipts[(receipts["coa_on_file"] == "N") | (receipts["rejected_qty"] > 8) | (receipts["late_days"] > 5) | (receipts["receipt_delta"].abs() > 10)]
    for _, row in receipt_issues.iterrows():
        severity = "High" if row["coa_on_file"] == "N" or row["rejected_qty"] > 12 else "Medium"
        exceptions.append(
            exception_row(
                "supplier_receipts",
                "supplier_receipt_integrity",
                row["receipt_id"],
                severity,
                "Receipt is late, quantity-mismatched, missing certificate evidence, or has elevated rejection volume.",
                float(max(row["rejected_qty"], abs(row["receipt_delta"]), 1) * 950),
                "Supply chain",
            )
        )

    inventory = inventory.assign(variance_qty=lambda d: d["physical_qty_after"] - d["system_qty_after"])
    inventory_issues = inventory[(inventory["reference_id"].astype(str).str.len() == 0) | (inventory["variance_qty"].abs() > 12) | ((inventory["movement_type"] == "cycle_count") & (inventory["cycle_count_owner"].astype(str).str.len() == 0))]
    for _, row in inventory_issues.iterrows():
        severity = "High" if abs(row["variance_qty"]) > 20 or not row["reference_id"] else "Medium"
        exceptions.append(
            exception_row(
                "inventory_movements",
                "inventory_traceability_gap",
                row["movement_id"],
                severity,
                "Inventory movement has missing reference, cycle-count owner gap, or material quantity variance.",
                float(abs(row["variance_qty"]) * row["unit_cost_usd"]),
                "Inventory control",
            )
        )

    stale_time = pd.Timestamp("2026-06-29 06:00")
    for _, row in catalog.iterrows():
        hours_stale = (stale_time - pd.to_datetime(row["last_refresh_utc"])).total_seconds() / 3600
        sla_hours = int(str(row["refresh_sla"]).replace("h", ""))
        if row["access_review_status"] != "Current" or row["definition_status"] != "Certified" or hours_stale > sla_hours:
            exceptions.append(
                exception_row(
                    "accessibility_catalog",
                    "accessibility_readiness_gap",
                    row["table_name"],
                    "High" if row["access_review_status"] == "Overdue" or row["definition_status"] == "Needs owner" else "Medium",
                    "Dataset is stale, uncertified, missing ownership, or overdue for access review.",
                    float(max(hours_stale - sla_hours, 1) * 2500),
                    row["data_steward"],
                )
            )

    register = pd.DataFrame(exceptions)
    register["exception_id"] = [f"DQ-{i:05d}" for i in range(1, len(register) + 1)]
    register = register[
        [
            "exception_id",
            "source_table",
            "issue_type",
            "record_key",
            "severity",
            "issue_summary",
            "estimated_exposure_usd",
            "assigned_owner",
            "recommended_action",
        ]
    ]
    register.to_csv(DATA_DIR / "data_quality_exceptions.csv", index=False)
    return register


def exception_row(source_table: str, issue_type: str, record_key: str, severity: str, summary: str, exposure: float, owner: str) -> dict[str, object]:
    action_map = {
        "duplicate_work_order_key": "Quarantine duplicate work-order extracts before the production scorecard refresh.",
        "missing_data_owner": "Assign planner ownership before aging-order metrics are distributed.",
        "orphan_quality_inspection": "Reconcile QMS inspection keys to ERP work orders before yield certification.",
        "missing_defect_classification": "Require defect-mode completion before corrective-action pareto reporting.",
        "supplier_receipt_integrity": "Review receipt evidence and supplier scorecard impact before month-end reporting.",
        "inventory_traceability_gap": "Reconcile reference IDs and variance quantities before inventory accuracy reporting.",
        "accessibility_readiness_gap": "Update owner, certification, refresh, and access-review metadata before broader access.",
    }
    return {
        "source_table": source_table,
        "issue_type": issue_type,
        "record_key": record_key,
        "severity": severity,
        "issue_summary": summary,
        "estimated_exposure_usd": round(max(exposure, 0), 2),
        "assigned_owner": owner,
        "recommended_action": action_map[issue_type],
    }


def analyze(frames: dict[str, pd.DataFrame], exceptions: pd.DataFrame) -> None:
    orders = frames["production_orders"].drop_duplicates("production_order_id", keep="first").copy()
    inspections = frames["quality_inspections"].copy()
    receipts = frames["supplier_receipts"].copy()
    inventory = frames["inventory_movements"].copy()
    catalog = frames["accessibility_catalog"].copy()

    total_rows = sum(len(frame) for frame in frames.values()) + len(exceptions)
    high_sev = int((exceptions["severity"] == "High").sum())
    total_exposure = float(exceptions["estimated_exposure_usd"].sum())
    certified_tables = int((catalog["definition_status"] == "Certified").sum())
    access_current = int((catalog["access_review_status"] == "Current").sum())

    scorecard = pd.DataFrame(
        [
            {"metric": "source_rows_reviewed", "value": total_rows, "threshold": ">= 1000", "status": "Pass"},
            {"metric": "exceptions_detected", "value": len(exceptions), "threshold": "triage required", "status": "Action"},
            {"metric": "high_severity_exceptions", "value": high_sev, "threshold": "0 before certification", "status": "Blocker"},
            {"metric": "estimated_exposure_usd", "value": round(total_exposure, 2), "threshold": "review by owner", "status": "Action"},
            {"metric": "certified_dataset_count", "value": certified_tables, "threshold": f"{len(catalog)} expected", "status": "Gap"},
            {"metric": "current_access_review_count", "value": access_current, "threshold": f"{len(catalog)} expected", "status": "Gap"},
        ]
    )
    scorecard.to_csv(OUTPUT_DIR / "quality_scorecard.csv", index=False)

    issue_summary = (
        exceptions.groupby(["issue_type", "severity"], as_index=False)
        .agg(exception_count=("exception_id", "count"), estimated_exposure_usd=("estimated_exposure_usd", "sum"))
        .sort_values(["estimated_exposure_usd", "exception_count"], ascending=False)
    )
    issue_summary.to_csv(OUTPUT_DIR / "exception_summary_by_issue.csv", index=False)

    owner_summary = (
        exceptions.groupby("assigned_owner", as_index=False)
        .agg(exception_count=("exception_id", "count"), high_severity=("severity", lambda s: int((s == "High").sum())), estimated_exposure_usd=("estimated_exposure_usd", "sum"))
        .sort_values(["high_severity", "estimated_exposure_usd"], ascending=False)
    )
    owner_summary.to_csv(OUTPUT_DIR / "owner_triage_queue.csv", index=False)

    supplier_summary = receipts.assign(
        late_days=lambda d: (pd.to_datetime(d["receipt_date"]) - pd.to_datetime(d["due_date"])).dt.days,
        rejection_rate=lambda d: np.where(d["received_qty"] > 0, d["rejected_qty"] / d["received_qty"], 0),
    ).groupby(["supplier_id", "supplier_name"], as_index=False).agg(
        receipts=("receipt_id", "count"),
        avg_late_days=("late_days", "mean"),
        rejection_rate=("rejection_rate", "mean"),
        missing_coa=("coa_on_file", lambda s: int((s == "N").sum())),
    )
    supplier_summary["supplier_risk_score"] = (
        supplier_summary["avg_late_days"].clip(lower=0) * 2
        + supplier_summary["rejection_rate"] * 100
        + supplier_summary["missing_coa"] * 0.9
    ).round(2)
    supplier_summary.sort_values("supplier_risk_score", ascending=False).to_csv(OUTPUT_DIR / "supplier_integrity_scorecard.csv", index=False)

    valid_orders = set(orders["production_order_id"])
    joined_inspections = inspections[inspections["production_order_id"].isin(valid_orders)].copy()
    defect_by_product = (
        joined_inspections.groupby("product_id", as_index=False)
        .agg(inspected_qty=("inspected_qty", "sum"), defect_qty=("defect_qty", "sum"))
    )
    defect_by_product["defect_rate"] = np.where(defect_by_product["inspected_qty"] > 0, defect_by_product["defect_qty"] / defect_by_product["inspected_qty"], 0)
    defect_by_product.sort_values("defect_rate", ascending=False).to_csv(OUTPUT_DIR / "product_defect_rate_summary.csv", index=False)

    render_images(issue_summary, owner_summary, supplier_summary, defect_by_product, catalog, inventory)
    write_findings(scorecard, issue_summary, owner_summary, supplier_summary, defect_by_product, total_rows, total_exposure, high_sev)


def render_images(
    issue_summary: pd.DataFrame,
    owner_summary: pd.DataFrame,
    supplier_summary: pd.DataFrame,
    defect_by_product: pd.DataFrame,
    catalog: pd.DataFrame,
    inventory: pd.DataFrame,
) -> None:
    plt.style.use("seaborn-v0_8-whitegrid")

    issue_plot = issue_summary.groupby("issue_type", as_index=False).agg(estimated_exposure_usd=("estimated_exposure_usd", "sum"), exception_count=("exception_count", "sum"))
    issue_plot = issue_plot.sort_values("estimated_exposure_usd", ascending=True)
    fig, ax = plt.subplots(figsize=(10.5, 6.2))
    colors = ["#2f6f73" if "accessibility" not in issue else "#b4553c" for issue in issue_plot["issue_type"]]
    ax.barh(issue_plot["issue_type"].str.replace("_", " "), issue_plot["estimated_exposure_usd"] / 1000, color=colors)
    ax.set_title("Estimated Exposure by Data Integrity Issue", fontsize=16, weight="bold")
    ax.set_xlabel("Estimated exposure ($000s)")
    ax.set_ylabel("")
    for idx, value in enumerate(issue_plot["estimated_exposure_usd"] / 1000):
        ax.text(value + 5, idx, f"${value:,.0f}k", va="center", fontsize=9)
    fig.tight_layout()
    fig.savefig(IMAGE_DIR / "data_integrity_exposure_by_issue.png", dpi=180)
    plt.close(fig)

    owner_plot = owner_summary.sort_values("high_severity", ascending=True)
    fig, ax = plt.subplots(figsize=(10.5, 5.8))
    ax.barh(owner_plot["assigned_owner"], owner_plot["exception_count"], color="#3a6ea5", label="All exceptions")
    ax.barh(owner_plot["assigned_owner"], owner_plot["high_severity"], color="#c94f4f", label="High severity")
    ax.set_title("Owner Triage Queue by Exception Volume", fontsize=16, weight="bold")
    ax.set_xlabel("Exception records")
    ax.set_ylabel("")
    ax.legend(loc="lower right")
    fig.tight_layout()
    fig.savefig(IMAGE_DIR / "owner_triage_queue.png", dpi=180)
    plt.close(fig)

    supplier_plot = supplier_summary.sort_values("supplier_risk_score", ascending=False).head(8)
    fig, ax = plt.subplots(figsize=(10.5, 5.8))
    ax.scatter(supplier_plot["rejection_rate"] * 100, supplier_plot["avg_late_days"], s=(supplier_plot["missing_coa"] + 1) * 90, c=supplier_plot["supplier_risk_score"], cmap="viridis")
    for _, row in supplier_plot.iterrows():
        ax.text(row["rejection_rate"] * 100 + 0.05, row["avg_late_days"] + 0.05, row["supplier_name"], fontsize=8)
    ax.set_title("Supplier Integrity Risk: Rejections, Lateness, and Evidence Gaps", fontsize=14, weight="bold")
    ax.set_xlabel("Average rejection rate (%)")
    ax.set_ylabel("Average late days")
    fig.tight_layout()
    fig.savefig(IMAGE_DIR / "supplier_integrity_risk_map.png", dpi=180)
    plt.close(fig)

    defect_plot = defect_by_product.sort_values("defect_rate", ascending=True)
    fig, ax = plt.subplots(figsize=(9.8, 5.5))
    ax.barh(defect_plot["product_id"], defect_plot["defect_rate"] * 100, color="#7868a6")
    ax.axvline(2.5, color="#b4553c", linestyle="--", linewidth=1.4, label="2.5% review threshold")
    ax.set_title("Product Defect Rate from Valid Work-Order Inspections", fontsize=15, weight="bold")
    ax.set_xlabel("Defect rate (%)")
    ax.set_ylabel("")
    ax.legend()
    fig.tight_layout()
    fig.savefig(IMAGE_DIR / "product_defect_rate_evidence.png", dpi=180)
    plt.close(fig)

    catalog_plot = catalog.copy()
    catalog_plot["refresh_age_hours"] = (pd.Timestamp("2026-06-29 06:00") - pd.to_datetime(catalog_plot["last_refresh_utc"])).dt.total_seconds() / 3600
    readiness = pd.DataFrame(
        {
            "Certified": (catalog_plot["definition_status"] == "Certified").astype(int),
            "Access current": (catalog_plot["access_review_status"] == "Current").astype(int),
            "Fresh": (catalog_plot["refresh_age_hours"] <= catalog_plot["refresh_sla"].str.replace("h", "").astype(int)).astype(int),
        },
        index=catalog_plot["table_name"],
    )
    fig, ax = plt.subplots(figsize=(8.8, 5.6))
    ax.imshow(readiness.values, cmap=plt.get_cmap("RdYlGn"), vmin=0, vmax=1)
    ax.set_xticks(range(readiness.shape[1]), readiness.columns, rotation=25, ha="right")
    ax.set_yticks(range(readiness.shape[0]), readiness.index)
    ax.set_title("Data Accessibility Readiness by Dataset", fontsize=15, weight="bold")
    for i in range(readiness.shape[0]):
        for j in range(readiness.shape[1]):
            ax.text(j, i, "OK" if readiness.iloc[i, j] else "Gap", ha="center", va="center", color="black", fontsize=8)
    fig.tight_layout()
    fig.savefig(IMAGE_DIR / "accessibility_readiness_matrix.png", dpi=180)
    plt.close(fig)

    inventory_plot = inventory.assign(variance_qty=lambda d: d["physical_qty_after"] - d["system_qty_after"])
    inventory_plot = inventory_plot.groupby("warehouse", as_index=False).agg(total_abs_variance=("variance_qty", lambda s: int(s.abs().sum())))
    inventory_plot = inventory_plot.sort_values("total_abs_variance", ascending=True)
    fig, ax = plt.subplots(figsize=(9.8, 5.2))
    ax.barh(inventory_plot["warehouse"], inventory_plot["total_abs_variance"], color="#577b57")
    ax.set_title("Inventory Quantity Variance by Warehouse", fontsize=15, weight="bold")
    ax.set_xlabel("Absolute variance quantity")
    ax.set_ylabel("")
    fig.tight_layout()
    fig.savefig(IMAGE_DIR / "inventory_variance_by_warehouse.png", dpi=180)
    plt.close(fig)


def write_findings(
    scorecard: pd.DataFrame,
    issue_summary: pd.DataFrame,
    owner_summary: pd.DataFrame,
    supplier_summary: pd.DataFrame,
    defect_by_product: pd.DataFrame,
    total_rows: int,
    total_exposure: float,
    high_sev: int,
) -> None:
    top_issue = issue_summary.groupby("issue_type", as_index=False)["estimated_exposure_usd"].sum().sort_values("estimated_exposure_usd", ascending=False).iloc[0]
    top_owner = owner_summary.iloc[0]
    top_supplier = supplier_summary.sort_values("supplier_risk_score", ascending=False).iloc[0]
    top_product = defect_by_product.sort_values("defect_rate", ascending=False).iloc[0]
    markdown = f"""# Executive Findings

## Summary

The lab reviewed {total_rows:,} source rows across production orders, quality inspections, supplier receipts, inventory movements, accessibility metadata, and the derived exception register. It found {len(pd.read_csv(DATA_DIR / "data_quality_exceptions.csv")):,} data quality exceptions, including {high_sev:,} high-severity records and ${total_exposure:,.0f} of estimated reporting exposure.

## What The Analysis Says

- The largest exposure class is `{top_issue["issue_type"]}`, with ${top_issue["estimated_exposure_usd"]:,.0f} of estimated exposure.
- `{top_owner["assigned_owner"]}` owns the largest triage queue, with {int(top_owner["exception_count"]):,} exceptions and {int(top_owner["high_severity"]):,} high-severity items.
- `{top_supplier["supplier_name"]}` has the highest supplier integrity risk score because lateness, rejection rate, and certificate gaps compound.
- `{top_product["product_id"]}` has the highest valid-inspection defect rate at {top_product["defect_rate"] * 100:.2f}%.
- Accessibility is not certification-ready until stale refreshes, missing metric ownership, and overdue access reviews are cleared.

## Recommendations

1. Block duplicate work-order keys and orphan QMS inspection records before publishing production yield or scrap reports.
2. Move quality lab and inventory-control exceptions into a daily owner queue with severity, record key, and recommended action.
3. Treat certificate-of-analysis gaps and late supplier receipts as reporting readiness blockers for supplier scorecards.
4. Certify dataset definitions and access-review status before broadening BI access to operations and leadership.
5. Re-measure exception closure rate, high-severity aging, data freshness SLA, and owner assignment completeness after remediation.

## Caveats

The data is deterministic synthetic data designed to emulate common aerospace electronics manufacturing records. It is not a claim about any company's internal operations, quality performance, suppliers, or systems.
"""
    (ROOT / "analysis" / "executive_findings.md").write_text(markdown, encoding="utf-8")

    scorecard.to_json(OUTPUT_DIR / "quality_scorecard.json", orient="records", indent=2)


def main() -> None:
    ensure_dirs()
    frames = write_source_data()
    exceptions = build_exception_register(frames)
    analyze(frames, exceptions)
    print(f"Generated {sum(len(frame) for frame in frames.values()) + len(exceptions):,} total source and exception rows")
    print(f"Wrote data to {DATA_DIR}")
    print(f"Wrote outputs to {OUTPUT_DIR}")
    print(f"Wrote images to {IMAGE_DIR}")


if __name__ == "__main__":
    main()
