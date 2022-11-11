CREATE TABLE IF NOT EXISTS `system` (
    id INTEGER NOT NULL PRIMARY KEY,
    processed_at TEXT NOT NULL
);


CREATE TABLE IF NOT EXISTS `products` (
    id INTEGER NOT NULL,
    crm_id TEXT NOT NULL,
    processed_at TEXT DEFAULT CURRENT_DATE,
    UNIQUE(id, crm_id)
);


CREATE TABLE IF NOT EXISTS `customers` (
    customer_code INTEGER NOT NULL,
    crm_id TEXT NOT NULL,
    processed_at TEXT DEFAULT CURRENT_DATE,
    UNIQUE(customer_code, crm_id)
);

CREATE TABLE IF NOT EXISTS `organizations` (
    id INTEGER NOT NULL,
    crm_id TEXT NOT NULL,
    name TEXT NOT NULL,
    processed_at TEXT DEFAULT CURRENT_DATE,
    UNIQUE(id, crm_id)
);

REPLACE INTO products VALUES (1, "63612edae073540014f3686e", "2022-11-01"), (2, "63618b9dee9d740020423457", "2022-11-01");

DELETE FROM system;
INSERT INTO system (id, processed_at) VALUES (1, datetime(CURRENT_TIMESTAMP, 'localtime'));
