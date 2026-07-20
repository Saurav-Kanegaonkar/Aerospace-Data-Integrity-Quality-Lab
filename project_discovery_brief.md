# Project Discovery Brief

## JD Pain Point

The HEICO Data Analyst role emphasizes comprehensive business data oversight, data accuracy, data integrity, data accessibility, and actionable insight delivery. The strongest project signal is therefore not a generic dashboard; it is a reproducible quality lab that shows how messy source records become trustworthy operating information.

## Stakeholder Workflow

- Operations planning needs accurate production order counts and owner follow-up.
- Quality needs inspections tied to valid work orders and classifiable defect modes.
- Supply chain needs supplier receipt data that captures lateness, rejection, and certificate evidence.
- Inventory control needs traceable movements and variance ownership.
- Leadership needs certified definitions, current access reviews, and freshness metadata before using cross-functional scorecards.

## Decision Being Supported

The lab supports a readiness decision: which source data can be trusted for recurring business reporting, and which exception queues must be remediated before broader use?

## Data-Generating Process

The project uses deterministic synthetic extracts modeled after ERP, QMS, procurement, inventory, and governance metadata. Controlled defects are inserted so the analysis can test duplicate keys, orphan references, missing ownership, supplier evidence gaps, inventory variances, stale refreshes, uncertified definitions, and overdue access reviews.

## Public Or Synthetic Data Choice

Synthetic data is the right choice because public aerospace/electronics manufacturing ERP and QMS extracts are not available at the grain needed for integrity testing. The synthetic design is honest, documented, reproducible, and large enough to inspect.

## Artifact Alternatives Considered

- Dashboard: rejected because the JD centers on data trust and oversight more than visual consumption.
- Web command center: rejected because shadcn/web polish would add interface effort without strengthening the core evidence.
- Written-only brief: rejected because the role needs technical proof through data, checks, and reproducible outputs.

## Selected Format

A non-web Quality Lab is strongest because it combines source-style data, Python analysis, SQL checks, owner-ready outputs, executive findings, and rendered evidence images. It demonstrates the practical mechanics behind accuracy, integrity, accessibility, and actionability.

## Assumptions

- The role supports manufacturing-adjacent business data across operations, quality, supplier, inventory, and reporting domains.
- Synthetic dollar exposure is a triage proxy, not a claim about real financial impact.
- The lab focuses on reporting readiness and stewardship rather than production ETL infrastructure.
