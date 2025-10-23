-- Create Alert Management Tables
-- Run this SQL script in your PostgreSQL database

-- Create alert_thresholds table
CREATE TABLE alert_thresholds (
    id SERIAL PRIMARY KEY,
    environmental_factor_id INTEGER REFERENCES environmental_factors(id) ON DELETE SET NULL,
    threshold_type VARCHAR(100) NOT NULL,
    min_value DECIMAL(10,2),
    max_value DECIMAL(10,2),
    severity VARCHAR(50) NOT NULL,
    notification_message VARCHAR(500),
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW(),
    tenant_id VARCHAR(36) NOT NULL
);

-- Create indexes for alert_thresholds
CREATE INDEX idx_alert_thresholds_factor ON alert_thresholds(environmental_factor_id);
CREATE INDEX idx_alert_thresholds_tenant ON alert_thresholds(tenant_id);
CREATE INDEX idx_alert_thresholds_type ON alert_thresholds(threshold_type);
CREATE INDEX idx_alert_thresholds_severity ON alert_thresholds(severity);
CREATE INDEX idx_alert_thresholds_active ON alert_thresholds(is_active);
CREATE INDEX ix_alert_thresholds_id ON alert_thresholds(id);

-- Create generated_alerts table
CREATE TABLE generated_alerts (
    id SERIAL PRIMARY KEY,
    alert_threshold_id INTEGER REFERENCES alert_thresholds(id) ON DELETE SET NULL,
    acknowledged_by UUID REFERENCES users(id) ON DELETE SET NULL,
    alert_type VARCHAR(100) NOT NULL,
    severity VARCHAR(50) NOT NULL,
    message VARCHAR(1000) NOT NULL,
    related_entity_type VARCHAR(100),
    related_entity_id INTEGER,
    triggered_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW(),
    status VARCHAR(50) NOT NULL DEFAULT 'open',
    acknowledged_at TIMESTAMP WITH TIME ZONE,
    resolved_at TIMESTAMP WITH TIME ZONE,
    notes VARCHAR(2000),
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW(),
    tenant_id VARCHAR(36) NOT NULL
);

-- Create indexes for generated_alerts
CREATE INDEX idx_generated_alerts_threshold ON generated_alerts(alert_threshold_id);
CREATE INDEX idx_generated_alerts_status ON generated_alerts(status);
CREATE INDEX idx_generated_alerts_triggered ON generated_alerts(triggered_at);
CREATE INDEX idx_generated_alerts_acknowledged_by ON generated_alerts(acknowledged_by);
CREATE INDEX idx_generated_alerts_tenant ON generated_alerts(tenant_id);
CREATE INDEX idx_generated_alerts_severity ON generated_alerts(severity);
CREATE INDEX idx_generated_alerts_type ON generated_alerts(alert_type);
CREATE INDEX ix_generated_alerts_id ON generated_alerts(id);

-- Update alembic version table (if using alembic)
-- INSERT INTO alembic_version VALUES ('alert_mgmt_001');

-- Verify tables were created
SELECT 'alert_thresholds' as table_name, COUNT(*) as row_count FROM alert_thresholds
UNION ALL
SELECT 'generated_alerts' as table_name, COUNT(*) as row_count FROM generated_alerts;
