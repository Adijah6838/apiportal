CREATE TABLE apis (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    target_url VARCHAR(255) NOT NULL,
    status VARCHAR(20) DEFAULT 'ACTIVE'
);

CREATE TABLE api_keys (
    id SERIAL PRIMARY KEY,
    api_id INT REFERENCES apis(id),
    key_hash VARCHAR(255) NOT NULL,
    status VARCHAR(20) DEFAULT 'ACTIVE', -- ACTIVE, REVOKED
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE request_logs (
    id SERIAL PRIMARY KEY,
    api_id INT REFERENCES apis(id),
    status_code INT,
    latency_ms INT,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

INSERT INTO apis (name, target_url) VALUES ('Test Echo API', 'https://httpbin.org/get');
