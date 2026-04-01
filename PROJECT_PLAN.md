# WhatsApp AI Lead Filtering System - Implementation Plan

## System Architecture Overview

The system will be built using:

- **Backend**: Python with FastAPI framework
- **AI/NLP**: OpenAI GPT-4 for conversation handling and intent detection
- **Database**: PostgreSQL for primary data storage
- **Google Sheets**: Synchronized data export for easy access
- **WhatsApp API**: Official WhatsApp Business API via Meta
- **Hosting**: Cloud server (AWS/DigitalOcean) with webhook endpoints

## Architecture Flow

```mermaid
flowchart TD
    A[WhatsApp User] -->|Message| B[WhatsApp Business API]
    B -->|Webhook| C[FastAPI Server]
    C --> D[Conversation Manager]
    D --> E[AI Intent Classifier]
    D --> F[Lead Scoring Engine]
    E --> G[Conversation Flow Handler]
    G --> H[Qualification Steps]
    H --> I[Budget Question]
    H --> J[Timeline Question]
    H --> K[Decision Authority Question]
    I --> F
    J --> F
    K --> F
    F --> L{Route Decision}
    L -->|Hot Lead| M[Human Agent Queue]
    L -->|Warm Lead| N[Follow-up Automation]
    L -->|Cold Lead| O[Auto Response]
    D --> P[(PostgreSQL Database)]
    P --> Q[Google Sheets Sync]
    D --> R[Admin Dashboard API]
```

## Implementation Milestones

### MILESTONE 1: System Architecture & API Setup

**Files to create:**

- `requirements.txt` - Python dependencies
- `config.py` - Configuration management
- `database/models.py` - Database models
- `database/connection.py` - Database connection
- `whatsapp/api_client.py` - WhatsApp API wrapper
- `whatsapp/webhook.py` - Webhook handler
- `main.py` - FastAPI application entry point

**Tasks:**

1. Set up project structure and virtual environment
2. Configure WhatsApp Business API credentials
3. Set up PostgreSQL database with schema
4. Implement WhatsApp API client for sending/receiving messages
5. Create webhook endpoint for receiving WhatsApp messages
6. Test basic message sending and receiving
7. Set up environment variables and configuration management

**Time Estimate:**

- Development: 16-20 hours (2-2.5 days)
- Testing & Debugging: 4-6 hours
- **Total: 20-26 hours (2.5-3.5 days)**

**Expense Estimate:**

- Development Cost: $800 - $1,300 (at $40-50/hour)
- WhatsApp Business API Setup: $0 (free tier available, or $0.005-0.01 per conversation)
- Infrastructure (Server/DB): $20-50/month (DigitalOcean/AWS basic tier)
- **Total Milestone 1: $820 - $1,350 (one-time) + $20-50/month recurring**

**Deliverable**: Working WhatsApp API connection with message send/receive capability

---

### MILESTONE 2: Conversation Flow Development

**Files to create:**

- `conversation/flow_manager.py` - Main conversation orchestrator
- `conversation/states.py` - Conversation state definitions
- `conversation/welcome.py` - Welcome message handler
- `conversation/intent.py` - Intent qualification logic
- `conversation/budget.py` - Budget selection handler
- `conversation/timeline.py` - Timeline qualification handler
- `conversation/authority.py` - Decision authority handler
- `conversation/response_templates.py` - Message templates

**Tasks:**

1. Implement conversation state machine
2. Create welcome message flow
3. Build intent detection using AI (OpenAI GPT)
4. Implement budget qualification with structured buttons/options
5. Implement timeline qualification
6. Implement decision authority check
7. Create response templates for each stage
8. Handle conversation context and state persistence

**Time Estimate:**

- Development: 24-32 hours (3-4 days)
- AI Integration & Testing: 8-12 hours
- **Total: 32-44 hours (4-5.5 days)**

**Expense Estimate:**

- Development Cost: $1,280 - $2,200 (at $40-50/hour)
- OpenAI API (GPT-4): $0.03-0.06 per 1K tokens (estimated $50-150/month for moderate usage)
- **Total Milestone 2: $1,280 - $2,200 (one-time) + $50-150/month recurring**

**Deliverable**: Complete conversation flow with all qualification steps

---

### MILESTONE 3: Lead Scoring Engine

**Files to create:**

- `scoring/engine.py` - Lead scoring calculation
- `scoring/criteria.py` - Scoring criteria definitions
- `scoring/routing.py` - Lead routing logic
- `scoring/weights.py` - Scoring weight configuration

**Tasks:**

1. Implement lead scoring algorithm based on:

   - Requirement clarity (0-25 points)
   - Budget selection (0-25 points)
   - Timeline definition (0-25 points)
   - Decision authority (0-25 points)

2. Define scoring thresholds:

   - Hot: 75-100 points
   - Warm: 50-74 points
   - Cold: 0-49 points

3. Implement routing logic based on scores
4. Create scoring configuration (adjustable weights)
5. Add scoring history tracking

**Time Estimate:**

- Development: 12-16 hours (1.5-2 days)
- Testing & Calibration: 4-6 hours
- **Total: 16-22 hours (2-3 days)**

**Expense Estimate:**

- Development Cost: $640 - $1,100 (at $40-50/hour)
- **Total Milestone 3: $640 - $1,100 (one-time)**

**Deliverable**: Functional lead scoring and routing system

---

### MILESTONE 4: Data Storage & Integration

**Files to create:**

- `database/schema.sql` - Database schema
- `database/lead_repository.py` - Lead data operations
- `database/conversation_repository.py` - Conversation history
- `integrations/google_sheets.py` - Google Sheets API integration
- `integrations/sync_service.py` - Data synchronization service

**Tasks:**

1. Design database schema for:

   - Leads table (contact info, scores, status)
   - Conversations table (message history)
   - Qualification responses table
   - Agent assignments table

2. Implement CRUD operations for leads
3. Set up Google Sheets API integration
4. Create sync service to push data to Google Sheets
5. Implement data export functionality
6. Add data validation and error handling

**Time Estimate:**

- Development: 20-28 hours (2.5-3.5 days)
- Integration Testing: 6-8 hours
- **Total: 26-36 hours (3.5-4.5 days)**

**Expense Estimate:**

- Development Cost: $1,040 - $1,800 (at $40-50/hour)
- Google Sheets API: Free (within quota limits)
- Database Storage: Included in infrastructure costs
- **Total Milestone 4: $1,040 - $1,800 (one-time)**

**Deliverable**: Complete data storage with Google Sheets sync

---

### MILESTONE 5: Human Takeover & Agent Routing

**Files to create:**

- `routing/agent_queue.py` - Agent assignment queue
- `routing/handoff.py` - Human takeover handler
- `routing/notification.py` - Agent notification system
- `routing/agent_manager.py` - Agent management

**Tasks:**

1. Implement hot lead queue system
2. Create agent assignment logic
3. Build human takeover module (only for hot leads)
4. Implement agent notification system
5. Create conversation handoff mechanism
6. Add agent availability tracking
7. Implement conversation context transfer to agent

**Time Estimate:**

- Development: 18-24 hours (2.5-3 days)
- Testing & Integration: 6-8 hours
- **Total: 24-32 hours (3-4 days)**

**Expense Estimate:**

- Development Cost: $960 - $1,600 (at $40-50/hour)
- Notification Service (Email/SMS): $10-30/month (optional, for agent alerts)
- **Total Milestone 5: $960 - $1,600 (one-time) + $10-30/month recurring (optional)**

**Deliverable**: Working human takeover system for qualified leads

---

### MILESTONE 6: Follow-up Automation

**Files to create:**

- `automation/scheduler.py` - Follow-up scheduling
- `automation/messages.py` - Follow-up message templates
- `automation/triggers.py` - Follow-up trigger conditions
- `automation/campaign_manager.py` - Campaign management

**Tasks:**

1. Implement follow-up scheduling system
2. Create follow-up message templates for warm/cold leads
3. Set up automated triggers based on:

   - Lead score (warm leads)
   - Time since last contact
   - Lead status changes

4. Implement campaign management
5. Add follow-up tracking and analytics
6. Create unsubscribe/opt-out handling

**Time Estimate:**

- Development: 16-20 hours (2-2.5 days)
- Testing & Configuration: 4-6 hours
- **Total: 20-26 hours (2.5-3.5 days)**

**Expense Estimate:**

- Development Cost: $800 - $1,300 (at $40-50/hour)
- Scheduler Service: Included in infrastructure
- **Total Milestone 6: $800 - $1,300 (one-time)**

**Deliverable**: Automated follow-up system for warm and cold leads

---

### MILESTONE 7: Admin Dashboard & Analytics

**Files to create:**

- `dashboard/api.py` - Dashboard API endpoints
- `dashboard/analytics.py` - Analytics calculations
- `dashboard/reports.py` - Report generation
- `frontend/` - (Optional) Simple web dashboard or API-only

**Tasks:**

1. Create API endpoints for dashboard data:

   - Lead statistics (total, hot/warm/cold breakdown)
   - Conversion metrics
   - Agent performance
   - Conversation analytics

2. Implement analytics calculations
3. Create report generation functionality
4. Add real-time metrics endpoints
5. Implement filtering and date range queries
6. (Optional) Build simple web dashboard UI

**Time Estimate:**

- API Development: 12-16 hours (1.5-2 days)
- Analytics Logic: 8-12 hours
- (Optional) Frontend UI: 16-24 hours (2-3 days)
- **Total: 20-28 hours (API only) or 36-52 hours (with UI)**

**Expense Estimate:**

- Development Cost: $800 - $1,400 (API only) or $1,440 - $2,600 (with UI)
- **Total Milestone 7: $800 - $2,600 (one-time, depending on UI inclusion)**

**Deliverable**: Admin dashboard with basic analytics

---

### MILESTONE 8: Testing & Deployment

**Files to create:**

- `tests/` - Test suite
- `docker-compose.yml` - Containerization
- `deployment/` - Deployment scripts
- `.env.example` - Environment variables template
- `README.md` - Documentation

**Tasks:**

1. Write unit tests for core functionality
2. Write integration tests for API endpoints
3. Test conversation flows end-to-end
4. Set up Docker containerization
5. Configure production environment
6. Set up monitoring and logging
7. Create deployment documentation
8. Perform security audit

**Time Estimate:**

- Testing: 16-24 hours (2-3 days)
- Deployment Setup: 8-12 hours
- Documentation: 4-6 hours
- **Total: 28-42 hours (3.5-5.5 days)**

**Expense Estimate:**

- Development Cost: $1,120 - $2,100 (at $40-50/hour)
- Production Server Setup: $50-100 (one-time setup)
- Monitoring Tools: $10-30/month (optional)
- **Total Milestone 8: $1,170 - $2,200 (one-time) + $10-30/month recurring (optional)**

**Deliverable**: Production-ready system with documentation

---

## Project Summary: Time & Expense Overview

### Total Development Time Estimate

| Milestone | Hours | Days (8hr/day) |
|-----------|-------|----------------|
| Milestone 1: API Setup | 20-26 | 2.5-3.5 |
| Milestone 2: Conversation Flow | 32-44 | 4-5.5 |
| Milestone 3: Lead Scoring | 16-22 | 2-3 |
| Milestone 4: Data Storage | 26-36 | 3.5-4.5 |
| Milestone 5: Human Takeover | 24-32 | 3-4 |
| Milestone 6: Follow-up Automation | 20-26 | 2.5-3.5 |
| Milestone 7: Admin Dashboard | 20-52 | 2.5-6.5 |
| Milestone 8: Testing & Deployment | 28-42 | 3.5-5.5 |
| **TOTAL** | **186-280 hours** | **23-35 days** |

**Note**: Timeline assumes single developer. With parallel work or team, timeline can be reduced.

### Total Expense Estimate

#### One-Time Development Costs

| Milestone | Cost Range |
|-----------|------------|
| Milestone 1: API Setup | $820 - $1,350 |
| Milestone 2: Conversation Flow | $1,280 - $2,200 |
| Milestone 3: Lead Scoring | $640 - $1,100 |
| Milestone 4: Data Storage | $1,040 - $1,800 |
| Milestone 5: Human Takeover | $960 - $1,600 |
| Milestone 6: Follow-up Automation | $800 - $1,300 |
| Milestone 7: Admin Dashboard | $800 - $2,600 |
| Milestone 8: Testing & Deployment | $1,170 - $2,200 |
| **TOTAL ONE-TIME** | **$7,510 - $14,150** |

*Based on $40-50/hour development rate*

#### Monthly Recurring Costs

| Service | Cost Range |
|---------|------------|
| Infrastructure (Server/DB) | $20 - $50 |
| OpenAI API (GPT-4) | $50 - $150 |
| WhatsApp Business API | $0 - $100+ (usage-based) |
| Agent Notifications (optional) | $10 - $30 |
| Monitoring Tools (optional) | $10 - $30 |
| **TOTAL MONTHLY** | **$90 - $360** |

*WhatsApp costs vary based on conversation volume (typically $0.005-0.01 per conversation)*

---

## Detailed Monthly Running Costs (Post-Development)

### Monthly Cost Breakdown by Service

#### 1. Infrastructure (Required)
- **Server Hosting** (DigitalOcean/AWS): $20-40/month
  - Basic: 2GB RAM, 1 vCPU, 50GB storage
  - Scales with traffic
- **PostgreSQL Database**: $10-20/month
  - Managed database service
  - Or included in server if self-hosted
- **Total Infrastructure**: **$20-50/month**

#### 2. OpenAI API Costs (Required)
**GPT-4 Pricing**: ~$0.03 per 1K input tokens, ~$0.06 per 1K output tokens

**Estimated Monthly Costs by Volume:**

| Conversations/Month | Avg Tokens/Conv | Monthly Cost |
|---------------------|-----------------|--------------|
| 100 conversations | 500 tokens | $15-25 |
| 500 conversations | 500 tokens | $50-75 |
| 1,000 conversations | 500 tokens | $100-150 |
| 2,000+ conversations | 500 tokens | $200-300+ |

*Note: Costs scale with conversation complexity and length*

**Total OpenAI**: **$50-300/month** (depending on volume)

#### 3. WhatsApp Business API (Required)
**Pricing Model**: Pay per conversation

- **User-initiated**: $0.005-0.01 per conversation (24-hour window)
- **Business-initiated**: $0.01-0.02 per message
- **Free tier**: First 1,000 conversations/month often free

**Estimated Monthly Costs:**

| Conversations/Month | Monthly Cost |
|---------------------|--------------|
| 0-1,000 | $0 (free tier) |
| 1,000-5,000 | $20-50 |
| 5,000-10,000 | $50-100 |
| 10,000+ | $100-500+ |

**Total WhatsApp**: **$0-500+/month** (usage-based)

#### 4. Google Sheets API (Required)
- **Free tier**: 100 requests/100 seconds/user
- **Paid tier**: $0.01 per 1,000 requests (rarely needed)
- **Total Google Sheets**: **$0-5/month** (usually free)

#### 5. Optional Services

**Agent Notifications** (Email/SMS):
- Email: Free (SendGrid/Mailgun free tier)
- SMS: $10-30/month (Twilio, ~$0.0075 per SMS)
- **Total**: **$0-30/month**

**Monitoring & Logging**:
- Basic: Free (self-hosted)
- Advanced: $10-30/month (Datadog, New Relic, etc.)
- **Total**: **$0-30/month**

**Backup Services**:
- Automated backups: $5-15/month
- **Total**: **$0-15/month**

---

### Monthly Cost Scenarios

#### Scenario 1: Low Volume (100-500 conversations/month)
- Infrastructure: $25
- OpenAI API: $25-50
- WhatsApp API: $0-25
- Google Sheets: $0
- Optional services: $0-10
- **TOTAL: $50-110/month**

#### Scenario 2: Medium Volume (500-2,000 conversations/month)
- Infrastructure: $35
- OpenAI API: $75-150
- WhatsApp API: $25-100
- Google Sheets: $0
- Optional services: $10-20
- **TOTAL: $145-305/month**

#### Scenario 3: High Volume (2,000-10,000 conversations/month)
- Infrastructure: $50
- OpenAI API: $150-300
- WhatsApp API: $100-500
- Google Sheets: $0-5
- Optional services: $20-40
- **TOTAL: $320-895/month**

#### Scenario 4: Enterprise Volume (10,000+ conversations/month)
- Infrastructure: $100-200 (scaled)
- OpenAI API: $300-600
- WhatsApp API: $500-2,000+
- Google Sheets: $5-10
- Optional services: $40-60
- **TOTAL: $945-2,870+/month**

---

### Cost Optimization Tips

1. **Use GPT-3.5-turbo** instead of GPT-4 for simple intents: **50-70% cost reduction**
2. **Cache common responses**: Reduce API calls
3. **Optimize token usage**: Shorter prompts, efficient context
4. **WhatsApp free tier**: Maximize user-initiated conversations
5. **Self-hosted monitoring**: Use free/open-source tools
6. **Batch Google Sheets updates**: Reduce API calls

### Minimum Viable Monthly Cost
**$50-90/month** (low volume, minimal optional services)

### Typical Monthly Cost
**$150-300/month** (medium volume, standard setup)

### Annual Running Cost Estimate

| Scenario | Monthly | Annual |
|----------|---------|--------|
| Low Volume | $50-110 | $600-1,320 |
| Medium Volume | $145-305 | $1,740-3,660 |
| High Volume | $320-895 | $3,840-10,740 |
| Enterprise | $945-2,870+ | $11,340-34,440+ |

---

### Cost Breakdown by Category

- **Development**: $7,510 - $14,150 (one-time)
- **Infrastructure**: $20-50/month
- **AI/API Services**: $50-250/month (depending on usage)
- **Optional Services**: $20-60/month

### Timeline Options

1. **Fast Track (Parallel Development)**: 12-18 weeks
2. **Standard (Sequential)**: 23-35 weeks (5.5-8.5 months)
3. **Extended (Part-time)**: 35-50 weeks (8-12 months)

---

## Key Technical Decisions

1. **Conversation State Management**: Use Redis or database to track conversation state per user
2. **AI Integration**: OpenAI GPT-4 for intent classification and natural conversation handling
3. **Message Format**: Support both structured buttons and free-text NLP responses
4. **Webhook Security**: Implement signature verification for WhatsApp webhooks
5. **Error Handling**: Comprehensive error handling with fallback responses
6. **Scalability**: Design for horizontal scaling with stateless API design

## Configuration Requirements

- WhatsApp Business API credentials
- OpenAI API key
- PostgreSQL database connection
- Google Sheets API credentials
- Server hosting configuration
- Webhook URL for WhatsApp

## Success Criteria

- ✅ All incoming messages handled by AI first
- ✅ Lead scoring accurately identifies qualified leads
- ✅ Only hot leads (75+ score) reach human agents
- ✅ Complete conversation flow implemented
- ✅ Data stored in database and synced to Google Sheets
- ✅ Admin dashboard shows key metrics
- ✅ Follow-up automation works for warm/cold leads
