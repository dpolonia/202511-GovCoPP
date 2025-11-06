-- Initial database setup script
-- This script runs when the database container is first created

-- Create extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pgcrypto";

-- Set timezone
SET timezone = 'UTC';

-- Create initial tables (example)
-- Uncomment and modify as needed for your application

-- CREATE TABLE IF NOT EXISTS users (
--     id SERIAL PRIMARY KEY,
--     email VARCHAR(255) UNIQUE NOT NULL,
--     password_hash VARCHAR(255) NOT NULL,
--     name VARCHAR(255) NOT NULL,
--     role VARCHAR(50) DEFAULT 'user',
--     status VARCHAR(50) DEFAULT 'active',
--     created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
--     updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
-- );

-- CREATE INDEX idx_users_email ON users(email);
-- CREATE INDEX idx_users_status ON users(status);

-- Insert initial data (example)
-- INSERT INTO users (email, password_hash, name, role) VALUES
--     ('admin@example.gov', crypt('changeme', gen_salt('bf')), 'System Admin', 'admin')
-- ON CONFLICT DO NOTHING;

-- Grant permissions
-- GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO govcopp_user;
-- GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO govcopp_user;
