-- Database schema for WhatsApp AI Lead Filtering System
-- This file contains the SQL schema definitions
-- Note: SQLAlchemy models in models.py are the source of truth, this is for reference

-- Leads table
CREATE TABLE IF NOT EXISTS leads (
    id SERIAL PRIMARY KEY,
    phone_number VARCHAR(20) UNIQUE NOT NULL,
    name VARCHAR(255),
    email VARCHAR(255),
    
    -- Qualification scores
    requirement_clarity_score INTEGER DEFAULT 0,
    budget_selected VARCHAR(100),
    budget_score INTEGER DEFAULT 0,
    timeline_selected VARCHAR(100),
    timeline_score INTEGER DEFAULT 0,
    decision_authority BOOLEAN DEFAULT FALSE,
    authority_score INTEGER DEFAULT 0,
    
    -- Lead scoring
    total_score INTEGER DEFAULT 0,
    status VARCHAR(20) DEFAULT 'cold',
    
    -- Agent assignment
    assigned_agent_id INTEGER,
    assigned_at TIMESTAMP,
    
    -- Timestamps
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_contacted_at TIMESTAMP,
    
    FOREIGN KEY (assigned_agent_id) REFERENCES agents(id)
);

-- Conversations table
CREATE TABLE IF NOT EXISTS conversations (
    id SERIAL PRIMARY KEY,
    lead_id INTEGER NOT NULL,
    phone_number VARCHAR(20) NOT NULL,
    
    -- Message data
    message_id VARCHAR(255) UNIQUE NOT NULL,
    message_type VARCHAR(50) NOT NULL,
    direction VARCHAR(20) NOT NULL,
    content TEXT NOT NULL,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    -- Conversation state
    state VARCHAR(50) DEFAULT 'initial',
    
    FOREIGN KEY (lead_id) REFERENCES leads(id)
);

-- Qualification responses table
CREATE TABLE IF NOT EXISTS qualification_responses (
    id SERIAL PRIMARY KEY,
    lead_id INTEGER NOT NULL,
    
    -- Response data
    question_type VARCHAR(50) NOT NULL,
    question_text TEXT NOT NULL,
    response_text TEXT NOT NULL,
    score INTEGER DEFAULT 0,
    
    -- Timestamp
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    FOREIGN KEY (lead_id) REFERENCES leads(id)
);

-- Agents table
CREATE TABLE IF NOT EXISTS agents (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    phone VARCHAR(20),
    
    -- Agent status
    is_active BOOLEAN DEFAULT TRUE,
    is_available BOOLEAN DEFAULT TRUE,
    current_conversations INTEGER DEFAULT 0,
    max_conversations INTEGER DEFAULT 5,
    
    -- Timestamps
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_active_at TIMESTAMP
);

-- Agent assignments table
CREATE TABLE IF NOT EXISTS agent_assignments (
    id SERIAL PRIMARY KEY,
    lead_id INTEGER NOT NULL,
    agent_id INTEGER NOT NULL,
    
    -- Assignment data
    assigned_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    status VARCHAR(50) DEFAULT 'pending',
    notes TEXT,
    
    FOREIGN KEY (lead_id) REFERENCES leads(id),
    FOREIGN KEY (agent_id) REFERENCES agents(id)
);

-- Indexes for performance
CREATE INDEX IF NOT EXISTS idx_leads_phone ON leads(phone_number);
CREATE INDEX IF NOT EXISTS idx_leads_status ON leads(status);
CREATE INDEX IF NOT EXISTS idx_leads_score ON leads(total_score);
CREATE INDEX IF NOT EXISTS idx_conversations_phone ON conversations(phone_number);
CREATE INDEX IF NOT EXISTS idx_conversations_lead ON conversations(lead_id);
CREATE INDEX IF NOT EXISTS idx_conversations_state ON conversations(state);
CREATE INDEX IF NOT EXISTS idx_qualification_lead ON qualification_responses(lead_id);
CREATE INDEX IF NOT EXISTS idx_agents_active ON agents(is_active);
CREATE INDEX IF NOT EXISTS idx_agents_available ON agents(is_available);
CREATE INDEX IF NOT EXISTS idx_assignments_lead ON agent_assignments(lead_id);
CREATE INDEX IF NOT EXISTS idx_assignments_agent ON agent_assignments(agent_id);
