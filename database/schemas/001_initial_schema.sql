-- =============================================================================
-- EAPH CASHFLOW SYSTEM - DATABASE SCHEMA
-- =============================================================================
-- Version: 1.0
-- Created: 2024-12-01
-- Description: Complete database schema for cashflow and expenditure system
-- =============================================================================

-- Enable UUID extension
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pgcrypto";

-- =============================================================================
-- CORE TABLES
-- =============================================================================

-- Users & Authentication
CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    email VARCHAR(255) UNIQUE NOT NULL,
    username VARCHAR(100) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    full_name VARCHAR(200),
    phone_number VARCHAR(15),
    role VARCHAR(50) DEFAULT 'user',
    is_active BOOLEAN DEFAULT true,
    is_verified BOOLEAN DEFAULT false,
    last_login TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT users_role_check CHECK (role IN ('super_admin', 'business_admin', 'accountant', 'manager', 'user'))
);

CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_users_username ON users(username);
CREATE INDEX idx_users_phone ON users(phone_number);

-- Business/Organization
CREATE TABLE businesses (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(200) NOT NULL,
    registration_number VARCHAR(100),
    tax_id VARCHAR(100),
    industry VARCHAR(100),
    mpesa_shortcode VARCHAR(20),
    mpesa_till_number VARCHAR(20),
    phone_number VARCHAR(15),
    email VARCHAR(255),
    address TEXT,
    city VARCHAR(100),
    country VARCHAR(100) DEFAULT 'Kenya',
    currency VARCHAR(3) DEFAULT 'KES',
    fiscal_year_start_month INT DEFAULT 1,
    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT businesses_fiscal_month_check CHECK (fiscal_year_start_month BETWEEN 1 AND 12)
);

CREATE INDEX idx_businesses_name ON businesses(name);
CREATE INDEX idx_businesses_mpesa_shortcode ON businesses(mpesa_shortcode);

-- User-Business Relationship
CREATE TABLE user_businesses (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    business_id UUID NOT NULL REFERENCES businesses(id) ON DELETE CASCADE,
    role VARCHAR(50) DEFAULT 'member',
    permissions JSONB,
    joined_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    is_active BOOLEAN DEFAULT true,

    UNIQUE(user_id, business_id),
    CONSTRAINT user_businesses_role_check CHECK (role IN ('owner', 'admin', 'accountant', 'member'))
);

CREATE INDEX idx_user_businesses_user ON user_businesses(user_id);
CREATE INDEX idx_user_businesses_business ON user_businesses(business_id);

-- Categories
CREATE TABLE categories (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    business_id UUID REFERENCES businesses(id),
    name VARCHAR(100) NOT NULL,
    type VARCHAR(20) NOT NULL,
    parent_id UUID REFERENCES categories(id),
    description TEXT,
    icon VARCHAR(50),
    color VARCHAR(20),
    is_system BOOLEAN DEFAULT false,
    is_active BOOLEAN DEFAULT true,
    display_order INT DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT categories_type_check CHECK (type IN ('income', 'expense'))
);

CREATE INDEX idx_categories_business ON categories(business_id);
CREATE INDEX idx_categories_type ON categories(type);
CREATE INDEX idx_categories_parent ON categories(parent_id);

-- =============================================================================
-- TRANSACTION TABLES
-- =============================================================================

CREATE TABLE transactions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id),
    business_id UUID NOT NULL REFERENCES businesses(id),
    amount DECIMAL(15,2) NOT NULL,
    type VARCHAR(20) NOT NULL,
    category_id UUID REFERENCES categories(id),
    sub_category_id UUID REFERENCES categories(id),
    payment_method VARCHAR(50),
    payment_reference VARCHAR(100),
    mpesa_receipt_number VARCHAR(50),
    description TEXT,
    notes TEXT,
    receipt_url VARCHAR(500),
    date TIMESTAMP NOT NULL,
    status VARCHAR(20) DEFAULT 'completed',
    tags TEXT[],
    metadata JSONB,
    is_recurring BOOLEAN DEFAULT false,
    recurring_id UUID,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    created_by UUID REFERENCES users(id),
    updated_by UUID REFERENCES users(id),

    CONSTRAINT transactions_amount_check CHECK (amount > 0),
    CONSTRAINT transactions_type_check CHECK (type IN ('income', 'expense')),
    CONSTRAINT transactions_status_check CHECK (status IN ('pending', 'completed', 'cancelled', 'reconciled'))
);

-- Indexes for transactions
CREATE INDEX idx_trans_user_date ON transactions(user_id, date DESC);
CREATE INDEX idx_trans_business_date ON transactions(business_id, date DESC);
CREATE INDEX idx_trans_payment_ref ON transactions(payment_reference);
CREATE INDEX idx_trans_mpesa_receipt ON transactions(mpesa_receipt_number);
CREATE INDEX idx_trans_status ON transactions(status);
CREATE INDEX idx_trans_type ON transactions(type);
CREATE INDEX idx_trans_category ON transactions(category_id);
CREATE INDEX idx_trans_date ON transactions(date DESC);
CREATE INDEX idx_trans_payment_method ON transactions(payment_method);
CREATE INDEX idx_trans_created_at ON transactions(created_at DESC);

-- Transaction Audit Log
CREATE TABLE transaction_audit (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    transaction_id UUID NOT NULL REFERENCES transactions(id) ON DELETE CASCADE,
    action VARCHAR(50) NOT NULL,
    old_data JSONB,
    new_data JSONB,
    performed_by UUID REFERENCES users(id),
    ip_address INET,
    user_agent TEXT,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT transaction_audit_action_check CHECK (action IN ('created', 'updated', 'deleted', 'reconciled'))
);

CREATE INDEX idx_trans_audit_transaction ON transaction_audit(transaction_id);
CREATE INDEX idx_trans_audit_timestamp ON transaction_audit(timestamp DESC);

-- =============================================================================
-- M-PESA TABLES
-- =============================================================================

-- STK Push Requests
CREATE TABLE mpesa_stk_requests (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    business_id UUID REFERENCES businesses(id),
    merchant_request_id VARCHAR(100) UNIQUE,
    checkout_request_id VARCHAR(100) UNIQUE,
    phone_number VARCHAR(15) NOT NULL,
    amount DECIMAL(15,2) NOT NULL,
    account_reference VARCHAR(100),
    transaction_desc VARCHAR(200),
    status VARCHAR(20) DEFAULT 'pending',
    result_code VARCHAR(10),
    result_desc TEXT,
    mpesa_receipt_number VARCHAR(50),
    transaction_date TIMESTAMP,
    callback_received BOOLEAN DEFAULT false,
    callback_data JSONB,
    transaction_id UUID REFERENCES transactions(id),
    retries INT DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT mpesa_stk_status_check CHECK (status IN ('pending', 'success', 'failed', 'cancelled'))
);

CREATE INDEX idx_stk_checkout_id ON mpesa_stk_requests(checkout_request_id);
CREATE INDEX idx_stk_merchant_id ON mpesa_stk_requests(merchant_request_id);
CREATE INDEX idx_stk_phone ON mpesa_stk_requests(phone_number);
CREATE INDEX idx_stk_status ON mpesa_stk_requests(status);
CREATE INDEX idx_stk_mpesa_receipt ON mpesa_stk_requests(mpesa_receipt_number);
CREATE INDEX idx_stk_created_at ON mpesa_stk_requests(created_at DESC);

-- C2B Payments (PayBill/Till)
CREATE TABLE mpesa_c2b_payments (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    business_id UUID REFERENCES businesses(id),
    transaction_type VARCHAR(50),
    trans_id VARCHAR(50) UNIQUE NOT NULL,
    trans_time TIMESTAMP NOT NULL,
    trans_amount DECIMAL(15,2) NOT NULL,
    business_short_code VARCHAR(20) NOT NULL,
    bill_ref_number VARCHAR(100),
    invoice_number VARCHAR(100),
    org_account_balance DECIMAL(15,2),
    third_party_trans_id VARCHAR(100),
    msisdn VARCHAR(15) NOT NULL,
    first_name VARCHAR(100),
    middle_name VARCHAR(100),
    last_name VARCHAR(100),
    processed BOOLEAN DEFAULT false,
    transaction_id UUID REFERENCES transactions(id),
    raw_data JSONB,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_c2b_trans_id ON mpesa_c2b_payments(trans_id);
CREATE INDEX idx_c2b_bill_ref ON mpesa_c2b_payments(bill_ref_number);
CREATE INDEX idx_c2b_msisdn ON mpesa_c2b_payments(msisdn);
CREATE INDEX idx_c2b_processed ON mpesa_c2b_payments(processed);
CREATE INDEX idx_c2b_business ON mpesa_c2b_payments(business_id);
CREATE INDEX idx_c2b_trans_time ON mpesa_c2b_payments(trans_time DESC);

-- B2C Payments (Disbursements)
CREATE TABLE mpesa_b2c_requests (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    business_id UUID REFERENCES businesses(id),
    conversation_id VARCHAR(100) UNIQUE,
    originator_conversation_id VARCHAR(100) UNIQUE,
    command_id VARCHAR(50),
    amount DECIMAL(15,2) NOT NULL,
    party_a VARCHAR(20),
    party_b VARCHAR(15),
    remarks VARCHAR(200),
    occasion VARCHAR(200),
    result_type INT,
    result_code INT,
    result_desc TEXT,
    transaction_id VARCHAR(50),
    transaction_receipt VARCHAR(50),
    transaction_completed_time TIMESTAMP,
    receiver_party_public_name VARCHAR(200),
    b2c_charges_paid_amount DECIMAL(15,2),
    b2c_recipient_amount DECIMAL(15,2),
    b2c_utility_account_funds DECIMAL(15,2),
    b2c_working_account_funds DECIMAL(15,2),
    status VARCHAR(20) DEFAULT 'pending',
    system_transaction_id UUID REFERENCES transactions(id),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT mpesa_b2c_status_check CHECK (status IN ('pending', 'success', 'failed'))
);

CREATE INDEX idx_b2c_conversation ON mpesa_b2c_requests(conversation_id);
CREATE INDEX idx_b2c_party_b ON mpesa_b2c_requests(party_b);
CREATE INDEX idx_b2c_status ON mpesa_b2c_requests(status);
CREATE INDEX idx_b2c_created_at ON mpesa_b2c_requests(created_at DESC);

-- B2B Payments
CREATE TABLE mpesa_b2b_requests (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    business_id UUID REFERENCES businesses(id),
    conversation_id VARCHAR(100) UNIQUE,
    originator_conversation_id VARCHAR(100) UNIQUE,
    command_id VARCHAR(50),
    sender_identifier_type INT,
    receiver_identifier_type INT,
    amount DECIMAL(15,2) NOT NULL,
    party_a VARCHAR(20),
    party_b VARCHAR(20),
    account_reference VARCHAR(100),
    requester VARCHAR(15),
    remarks VARCHAR(200),
    result_code INT,
    result_desc TEXT,
    transaction_id VARCHAR(50),
    debit_account_balance DECIMAL(15,2),
    debit_party_charges DECIMAL(15,2),
    receiver_party_public_name VARCHAR(200),
    status VARCHAR(20) DEFAULT 'pending',
    system_transaction_id UUID REFERENCES transactions(id),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT mpesa_b2b_status_check CHECK (status IN ('pending', 'success', 'failed'))
);

CREATE INDEX idx_b2b_conversation ON mpesa_b2b_requests(conversation_id);
CREATE INDEX idx_b2b_status ON mpesa_b2b_requests(status);

-- M-Pesa Reconciliation
CREATE TABLE mpesa_reconciliation (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    reconciliation_date DATE NOT NULL,
    mpesa_transaction_id VARCHAR(50) NOT NULL,
    system_transaction_id UUID REFERENCES transactions(id),
    match_status VARCHAR(20),
    discrepancy_reason TEXT,
    resolved BOOLEAN DEFAULT false,
    resolved_by UUID REFERENCES users(id),
    resolved_at TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT mpesa_recon_status_check CHECK (match_status IN ('matched', 'unmatched', 'discrepancy'))
);

CREATE INDEX idx_recon_date ON mpesa_reconciliation(reconciliation_date DESC);
CREATE INDEX idx_recon_status ON mpesa_reconciliation(match_status);
CREATE INDEX idx_recon_resolved ON mpesa_reconciliation(resolved);

-- =============================================================================
-- BUDGET TABLES
-- =============================================================================

CREATE TABLE budgets (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    business_id UUID NOT NULL REFERENCES businesses(id),
    name VARCHAR(200) NOT NULL,
    description TEXT,
    period_type VARCHAR(20),
    start_date DATE NOT NULL,
    end_date DATE NOT NULL,
    total_amount DECIMAL(15,2) NOT NULL,
    status VARCHAR(20) DEFAULT 'active',
    created_by UUID REFERENCES users(id),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT budgets_period_check CHECK (period_type IN ('monthly', 'quarterly', 'yearly', 'custom')),
    CONSTRAINT budgets_status_check CHECK (status IN ('draft', 'active', 'completed', 'archived')),
    CONSTRAINT budgets_date_check CHECK (end_date > start_date)
);

CREATE INDEX idx_budgets_business ON budgets(business_id);
CREATE INDEX idx_budgets_status ON budgets(status);
CREATE INDEX idx_budgets_dates ON budgets(start_date, end_date);

CREATE TABLE budget_items (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    budget_id UUID NOT NULL REFERENCES budgets(id) ON DELETE CASCADE,
    category_id UUID REFERENCES categories(id),
    allocated_amount DECIMAL(15,2) NOT NULL,
    spent_amount DECIMAL(15,2) DEFAULT 0,
    remaining_amount DECIMAL(15,2),
    alert_threshold DECIMAL(5,2) DEFAULT 80,
    alert_triggered BOOLEAN DEFAULT false,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT budget_items_threshold_check CHECK (alert_threshold BETWEEN 0 AND 100)
);

CREATE INDEX idx_budget_items_budget ON budget_items(budget_id);
CREATE INDEX idx_budget_items_category ON budget_items(category_id);

-- =============================================================================
-- NOTIFICATION TABLES
-- =============================================================================

CREATE TABLE notifications (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    type VARCHAR(50) NOT NULL,
    channel VARCHAR(50),
    subject VARCHAR(200),
    message TEXT NOT NULL,
    data JSONB,
    status VARCHAR(20) DEFAULT 'pending',
    sent_at TIMESTAMP,
    delivered_at TIMESTAMP,
    read_at TIMESTAMP,
    error_message TEXT,
    retry_count INT DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT notifications_channel_check CHECK (channel IN ('email', 'sms', 'push', 'in_app', 'whatsapp')),
    CONSTRAINT notifications_status_check CHECK (status IN ('pending', 'sent', 'delivered', 'failed', 'read'))
);

CREATE INDEX idx_notif_user_status ON notifications(user_id, status);
CREATE INDEX idx_notif_created ON notifications(created_at DESC);
CREATE INDEX idx_notif_type ON notifications(type);
CREATE INDEX idx_notif_channel ON notifications(channel);

CREATE TABLE notification_preferences (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    notification_type VARCHAR(50) NOT NULL,
    email_enabled BOOLEAN DEFAULT true,
    sms_enabled BOOLEAN DEFAULT false,
    push_enabled BOOLEAN DEFAULT true,
    in_app_enabled BOOLEAN DEFAULT true,
    frequency VARCHAR(20) DEFAULT 'realtime',
    quiet_hours_start TIME,
    quiet_hours_end TIME,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    UNIQUE(user_id, notification_type),
    CONSTRAINT notif_pref_frequency_check CHECK (frequency IN ('realtime', 'hourly', 'daily', 'weekly'))
);

CREATE INDEX idx_notif_pref_user ON notification_preferences(user_id);

-- =============================================================================
-- REPORT TABLES
-- =============================================================================

CREATE TABLE generated_reports (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    business_id UUID NOT NULL REFERENCES businesses(id),
    report_type VARCHAR(50) NOT NULL,
    title VARCHAR(200) NOT NULL,
    description TEXT,
    format VARCHAR(10),
    parameters JSONB,
    file_path VARCHAR(500),
    file_size BIGINT,
    generated_by UUID REFERENCES users(id),
    generated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    start_date DATE,
    end_date DATE,
    status VARCHAR(20) DEFAULT 'completed',
    error_message TEXT,
    download_count INT DEFAULT 0,
    expires_at TIMESTAMP,

    CONSTRAINT reports_format_check CHECK (format IN ('pdf', 'xlsx', 'csv', 'json')),
    CONSTRAINT reports_status_check CHECK (status IN ('generating', 'completed', 'failed'))
);

CREATE INDEX idx_reports_business ON generated_reports(business_id);
CREATE INDEX idx_reports_type ON generated_reports(report_type);
CREATE INDEX idx_reports_generated_at ON generated_reports(generated_at DESC);

-- =============================================================================
-- SYSTEM TABLES
-- =============================================================================

CREATE TABLE api_logs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES users(id),
    endpoint VARCHAR(500) NOT NULL,
    method VARCHAR(10) NOT NULL,
    request_body JSONB,
    response_status INT,
    response_time_ms INT,
    ip_address INET,
    user_agent TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_api_logs_created ON api_logs(created_at DESC);
CREATE INDEX idx_api_logs_user ON api_logs(user_id);
CREATE INDEX idx_api_logs_endpoint ON api_logs(endpoint);

-- System Settings
CREATE TABLE system_settings (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    key VARCHAR(100) UNIQUE NOT NULL,
    value JSONB NOT NULL,
    description TEXT,
    updated_by UUID REFERENCES users(id),
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_system_settings_key ON system_settings(key);

-- =============================================================================
-- TRIGGERS
-- =============================================================================

-- Function to update updated_at timestamp
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Apply updated_at trigger to relevant tables
CREATE TRIGGER update_users_updated_at BEFORE UPDATE ON users
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_businesses_updated_at BEFORE UPDATE ON businesses
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_transactions_updated_at BEFORE UPDATE ON transactions
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_budgets_updated_at BEFORE UPDATE ON budgets
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_budget_items_updated_at BEFORE UPDATE ON budget_items
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- Trigger to calculate remaining amount in budget items
CREATE OR REPLACE FUNCTION calculate_budget_remaining()
RETURNS TRIGGER AS $$
BEGIN
    NEW.remaining_amount = NEW.allocated_amount - COALESCE(NEW.spent_amount, 0);
    RETURN NEW;
END;
$$ language 'plpgsql';

CREATE TRIGGER calculate_budget_remaining_trigger
    BEFORE INSERT OR UPDATE ON budget_items
    FOR EACH ROW EXECUTE FUNCTION calculate_budget_remaining();

-- =============================================================================
-- VIEWS
-- =============================================================================

-- View for transaction summary by category
CREATE OR REPLACE VIEW transaction_summary_by_category AS
SELECT
    t.business_id,
    c.name AS category_name,
    t.type AS transaction_type,
    COUNT(*) AS transaction_count,
    SUM(t.amount) AS total_amount,
    AVG(t.amount) AS average_amount,
    DATE_TRUNC('month', t.date) AS month
FROM transactions t
LEFT JOIN categories c ON t.category_id = c.id
WHERE t.status = 'completed'
GROUP BY t.business_id, c.name, t.type, DATE_TRUNC('month', t.date);

-- View for monthly cashflow
CREATE OR REPLACE VIEW monthly_cashflow AS
SELECT
    business_id,
    DATE_TRUNC('month', date) AS month,
    SUM(CASE WHEN type = 'income' THEN amount ELSE 0 END) AS total_income,
    SUM(CASE WHEN type = 'expense' THEN amount ELSE 0 END) AS total_expenses,
    SUM(CASE WHEN type = 'income' THEN amount ELSE -amount END) AS net_cashflow
FROM transactions
WHERE status = 'completed'
GROUP BY business_id, DATE_TRUNC('month', date);

-- =============================================================================
-- SEED DATA - Default Categories
-- =============================================================================

-- Insert system categories for expenses
INSERT INTO categories (name, type, description, icon, color, is_system, is_active) VALUES
('Rent & Utilities', 'expense', 'Office rent, electricity, water, internet', 'home', '#FF6B6B', true, true),
('Salaries & Wages', 'expense', 'Employee salaries and wages', 'users', '#4ECDC4', true, true),
('Supplies & Materials', 'expense', 'Office supplies and raw materials', 'box', '#FFE66D', true, true),
('Marketing & Advertising', 'expense', 'Marketing campaigns and advertising', 'megaphone', '#95E1D3', true, true),
('Transportation', 'expense', 'Vehicle fuel, maintenance, public transport', 'truck', '#F38181', true, true),
('Professional Services', 'expense', 'Legal, accounting, consulting fees', 'briefcase', '#AA96DA', true, true),
('Equipment & Assets', 'expense', 'Purchase of equipment and assets', 'monitor', '#FCBAD3', true, true),
('Insurance', 'expense', 'Business insurance premiums', 'shield', '#FFFFD2', true, true),
('Taxes & Licenses', 'expense', 'Government taxes and business licenses', 'file-text', '#A8D8EA', true, true),
('Miscellaneous', 'expense', 'Other expenses', 'more-horizontal', '#CCCCCC', true, true);

-- Insert system categories for income
INSERT INTO categories (name, type, description, icon, color, is_system, is_active) VALUES
('Product Sales', 'income', 'Revenue from product sales', 'shopping-cart', '#6BCF7F', true, true),
('Service Revenue', 'income', 'Revenue from services provided', 'briefcase', '#4EA8DE', true, true),
('Consulting Fees', 'income', 'Consulting and advisory fees', 'users', '#F4A261', true, true),
('Interest Income', 'income', 'Interest from savings and investments', 'trending-up', '#2A9D8F', true, true),
('Other Income', 'income', 'Other sources of income', 'dollar-sign', '#E76F51', true, true);

-- =============================================================================
-- GRANTS
-- =============================================================================

-- Grant appropriate permissions (adjust as needed)
-- GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA public TO cashflow_user;
-- GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA public TO cashflow_user;

-- =============================================================================
-- END OF SCHEMA
-- =============================================================================
