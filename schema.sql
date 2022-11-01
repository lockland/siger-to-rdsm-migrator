CREATE TABLE IF NOT EXISTS `system` (
  processed_at TEXT NOT NULL
);


CREATE TABLE IF NOT EXISTS `products` (
	siger_id INTEGER NOT NULL,
	crm_id TEXT NOT NULL,
	processed_at TEXT DEFAULT CURRENT_DATE,
  UNIQUE(siger_id, crm_id)
);

CREATE TABLE IF NOT EXISTS `customers` (
	siger_id INTEGER NOT NULL,
	crm_id TEXT NOT NULL,
	organization_id TEXT NOT NULL,
	processed_at TEXT DEFAULT CURRENT_DATE,
  UNIQUE(siger_id, crm_id, organization_id)
);

