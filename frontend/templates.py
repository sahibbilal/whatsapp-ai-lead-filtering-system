"""
Frontend HTML templates with sidebar navigation
"""
def get_app_html():
    """Returns the complete application HTML with sidebar navigation"""
    return """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>WhatsApp AI Lead Filtering System</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            background: #f5f7fa;
            display: flex;
            min-height: 100vh;
        }
        .sidebar {
            width: 260px;
            background: linear-gradient(180deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 20px 0;
            position: fixed;
            height: 100vh;
            overflow-y: auto;
            box-shadow: 2px 0 10px rgba(0,0,0,0.1);
        }
        .sidebar-header {
            padding: 20px;
            border-bottom: 1px solid rgba(255,255,255,0.2);
            margin-bottom: 20px;
        }
        .sidebar-header h1 { font-size: 20px; margin-bottom: 5px; }
        .sidebar-header p { font-size: 12px; opacity: 0.8; }
        .nav-item {
            padding: 15px 20px;
            cursor: pointer;
            transition: background 0.2s;
            border-left: 3px solid transparent;
        }
        .nav-item:hover { background: rgba(255,255,255,0.1); }
        .nav-item.active {
            background: rgba(255,255,255,0.2);
            border-left-color: white;
        }
        .nav-item i { margin-right: 10px; width: 20px; }
        .main-content {
            margin-left: 260px;
            flex: 1;
            padding: 30px;
        }
        .page { display: none; }
        .page.active { display: block; }
        .page-header {
            background: white;
            padding: 25px;
            border-radius: 10px;
            margin-bottom: 25px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }
        .page-header h2 { color: #333; margin-bottom: 5px; }
        .page-header p { color: #666; font-size: 14px; }
        .card {
            background: white;
            padding: 25px;
            border-radius: 10px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
            margin-bottom: 20px;
        }
        .stats-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
            margin-bottom: 25px;
        }
        .stat-card {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 20px;
            border-radius: 10px;
        }
        .stat-card h3 { font-size: 12px; opacity: 0.9; margin-bottom: 10px; }
        .stat-card .value { font-size: 32px; font-weight: bold; }
        .btn {
            padding: 10px 20px;
            background: #667eea;
            color: white;
            border: none;
            border-radius: 5px;
            cursor: pointer;
            font-size: 14px;
            margin: 5px;
        }
        .btn:hover { background: #5568d3; }
        .btn-secondary { background: #6c757d; }
        .btn-secondary:hover { background: #5a6268; }
        table {
            width: 100%;
            border-collapse: collapse;
        }
        table th, table td {
            padding: 12px;
            text-align: left;
            border-bottom: 1px solid #eee;
        }
        table th {
            background: #f8f9fa;
            font-weight: 600;
            color: #333;
        }
        .badge {
            display: inline-block;
            padding: 4px 12px;
            border-radius: 20px;
            font-size: 12px;
            font-weight: 600;
        }
        .badge-hot { background: #fee; color: #c33; }
        .badge-warm { background: #ffeaa7; color: #d63031; }
        .badge-cold { background: #dfe6e9; color: #636e72; }
        .form-group {
            margin-bottom: 20px;
        }
        .form-group label {
            display: block;
            margin-bottom: 5px;
            color: #333;
            font-weight: 500;
        }
        .form-group input,
        .form-group select,
        .form-group textarea {
            width: 100%;
            padding: 10px;
            border: 1px solid #ddd;
            border-radius: 5px;
            font-size: 14px;
        }
        .form-group input:disabled {
            background: #f5f5f5;
            cursor: not-allowed;
        }
        .form-group textarea {
            min-height: 100px;
            resize: vertical;
        }
        .form-group input[type="checkbox"] {
            width: auto;
            margin-right: 8px;
        }
        .filter-bar {
            display: flex;
            gap: 10px;
            margin-bottom: 20px;
            flex-wrap: wrap;
        }
        .filter-bar select,
        .filter-bar input {
            padding: 8px 12px;
            border: 1px solid #ddd;
            border-radius: 5px;
        }
        .loading {
            text-align: center;
            padding: 40px;
            color: #666;
        }
        .error {
            background: #fee;
            color: #c33;
            padding: 15px;
            border-radius: 5px;
            margin: 10px 0;
        }
        .success {
            background: #d4edda;
            color: #155724;
            padding: 15px;
            border-radius: 5px;
            margin: 10px 0;
        }
        @media (max-width: 768px) {
            .sidebar { width: 70px; }
            .sidebar-header h1, .sidebar-header p { display: none; }
            .nav-item span { display: none; }
            .main-content { margin-left: 70px; padding: 15px; }
        }
    </style>
</head>
<body>
    <div class="sidebar">
        <div class="sidebar-header">
            <h1>🚀 Lead Filter</h1>
            <p>AI System</p>
        </div>
        <div class="nav-item active" onclick="showPage('dashboard')">
            <i>📊</i><span>Dashboard</span>
        </div>
        <div class="nav-item" onclick="showPage('settings')">
            <i>⚙️</i><span>Settings</span>
        </div>
        <div class="nav-item" onclick="showPage('messages')">
            <i>💬</i><span>Messages</span>
        </div>
        <div class="nav-item" onclick="showPage('calls')">
            <i>📞</i><span>Calls & Followup</span>
        </div>
    </div>
    
    <div class="main-content">
        <!-- Dashboard Page -->
        <div id="dashboard" class="page active">
            <div class="page-header">
                <h2>📊 Dashboard</h2>
                <p>Overview of leads and conversations</p>
            </div>
            <div class="stats-grid" id="statsGrid">
                <div class="stat-card"><h3>Total Leads</h3><div class="value" id="totalLeads">-</div></div>
                <div class="stat-card"><h3>Hot Leads</h3><div class="value" id="hotLeads">-</div></div>
                <div class="stat-card"><h3>Warm Leads</h3><div class="value" id="warmLeads">-</div></div>
                <div class="stat-card"><h3>Cold Leads</h3><div class="value" id="coldLeads">-</div></div>
                <div class="stat-card"><h3>Avg Score</h3><div class="value" id="avgScore">-</div></div>
                <div class="stat-card"><h3>Conversations</h3><div class="value" id="totalConversations">-</div></div>
            </div>
            <div class="card">
                <h3 style="margin-bottom: 15px;">Recent Leads</h3>
                <div id="leadsContent"><div class="loading">Loading...</div></div>
                <button class="btn" onclick="loadLeads()">Refresh</button>
            </div>
        </div>
        
        <!-- Settings Page -->
        <div id="settings" class="page">
            <div class="page-header">
                <h2>⚙️ Settings</h2>
                <p>Configure WhatsApp, OpenAI, and scoring parameters</p>
            </div>
            
            <!-- Add/Edit Setting Form -->
            <div class="card" id="settingFormCard" style="display: none;">
                <h3 style="margin-bottom: 20px;" id="formTitle">Add/Edit Setting</h3>
                <form id="settingForm" onsubmit="saveSetting(event)">
                    <div class="form-group">
                        <label>Setting Key *</label>
                        <select id="settingKey" required onchange="onKeyChange()">
                            <option value="">Select a setting key</option>
                            <optgroup label="WhatsApp Settings">
                                <option value="WHATSAPP_ACCESS_TOKEN">WHATSAPP_ACCESS_TOKEN</option>
                                <option value="WHATSAPP_PHONE_NUMBER_ID">WHATSAPP_PHONE_NUMBER_ID</option>
                                <option value="WHATSAPP_BUSINESS_ACCOUNT_ID">WHATSAPP_BUSINESS_ACCOUNT_ID</option>
                                <option value="WHATSAPP_APP_ID">WHATSAPP_APP_ID</option>
                                <option value="WHATSAPP_APP_SECRET">WHATSAPP_APP_SECRET</option>
                                <option value="WHATSAPP_VERIFY_TOKEN">WHATSAPP_VERIFY_TOKEN</option>
                            </optgroup>
                            <optgroup label="OpenAI Settings">
                                <option value="OPENAI_API_KEY">OPENAI_API_KEY</option>
                                <option value="OPENAI_MODEL">OPENAI_MODEL</option>
                            </optgroup>
                            <optgroup label="Database Settings">
                                <option value="DATABASE_URL">DATABASE_URL</option>
                                <option value="DB_HOST">DB_HOST</option>
                                <option value="DB_PORT">DB_PORT</option>
                                <option value="DB_NAME">DB_NAME</option>
                                <option value="DB_USER">DB_USER</option>
                                <option value="DB_PASSWORD">DB_PASSWORD</option>
                            </optgroup>
                            <optgroup label="Scoring Settings">
                                <option value="SCORE_REQUIREMENT_CLARITY_WEIGHT">SCORE_REQUIREMENT_CLARITY_WEIGHT</option>
                                <option value="SCORE_BUDGET_WEIGHT">SCORE_BUDGET_WEIGHT</option>
                                <option value="SCORE_TIMELINE_WEIGHT">SCORE_TIMELINE_WEIGHT</option>
                                <option value="SCORE_AUTHORITY_WEIGHT">SCORE_AUTHORITY_WEIGHT</option>
                                <option value="SCORE_HOT_THRESHOLD">SCORE_HOT_THRESHOLD</option>
                                <option value="SCORE_WARM_THRESHOLD">SCORE_WARM_THRESHOLD</option>
                            </optgroup>
                            <optgroup label="Google Sheets Settings">
                                <option value="GOOGLE_SHEETS_CREDENTIALS_FILE">GOOGLE_SHEETS_CREDENTIALS_FILE</option>
                                <option value="GOOGLE_SHEETS_SPREADSHEET_ID">GOOGLE_SHEETS_SPREADSHEET_ID</option>
                            </optgroup>
                            <optgroup label="Other Settings">
                                <option value="WEBHOOK_URL">WEBHOOK_URL</option>
                                <option value="WEBHOOK_SECRET">WEBHOOK_SECRET</option>
                                <option value="CONVERSATION_TIMEOUT_MINUTES">CONVERSATION_TIMEOUT_MINUTES</option>
                                <option value="MAX_CONVERSATION_HISTORY">MAX_CONVERSATION_HISTORY</option>
                            </optgroup>
                        </select>
                        <small id="keyExistsWarning" style="color: #dc3545; display: none;">This setting already exists. Editing will update the existing value.</small>
                    </div>
                    <div class="form-group">
                        <label>Setting Value *</label>
                        <input type="text" id="settingValue" required placeholder="Enter value">
                    </div>
                    <div class="form-group">
                        <label>Category</label>
                        <select id="settingCategory">
                            <option value="">Select category</option>
                            <option value="whatsapp">WhatsApp</option>
                            <option value="openai">OpenAI</option>
                            <option value="database">Database</option>
                            <option value="scoring">Scoring</option>
                            <option value="google_sheets">Google Sheets</option>
                            <option value="general">General</option>
                        </select>
                    </div>
                    <div class="form-group">
                        <label>Description</label>
                        <textarea id="settingDescription" placeholder="Optional description"></textarea>
                    </div>
                    <div class="form-group">
                        <label>
                            <input type="checkbox" id="settingSensitive"> Mark as sensitive (password/secret)
                        </label>
                    </div>
                    <button type="submit" class="btn" id="saveButton">Save Setting</button>
                    <button type="button" class="btn btn-secondary" onclick="cancelEdit()">Cancel</button>
                </form>
            </div>
            
            <!-- Add Setting Button -->
            <div class="card" style="background: #f8f9fa; margin-bottom: 20px;">
                <div style="display: flex; justify-content: space-between; align-items: center;">
                    <div>
                        <h3 style="margin: 0 0 5px 0;">Application Settings</h3>
                        <p style="margin: 0; color: #666; font-size: 14px;">Configure your application settings. Each setting can only have one value.</p>
                    </div>
                    <button class="btn" onclick="showAddForm()">+ Add/Edit Setting</button>
                </div>
            </div>
            
            <!-- Settings List -->
            <div class="card">
                <h3 style="margin-bottom: 20px;">Application Settings</h3>
                <div id="settingsContent"><div class="loading">Loading settings...</div></div>
                <button class="btn btn-secondary" onclick="loadSettings()" style="margin-top: 10px;">Refresh</button>
            </div>
        </div>
        
        <!-- Messages Page -->
        <div id="messages" class="page">
            <div class="page-header">
                <h2>💬 Messages</h2>
                <p>View and filter conversation messages</p>
            </div>
            <div class="card">
                <div class="filter-bar">
                    <select id="statusFilter" onchange="loadMessages()">
                        <option value="">All Status</option>
                        <option value="hot">Hot Leads</option>
                        <option value="warm">Warm Leads</option>
                        <option value="cold">Cold Leads</option>
                    </select>
                    <input type="text" id="phoneFilter" placeholder="Phone number..." onkeyup="loadMessages()">
                    <button class="btn" onclick="loadMessages()">Filter</button>
                    <button class="btn btn-secondary" onclick="clearFilters()">Clear</button>
                </div>
                <div id="messagesContent"><div class="loading">Loading messages...</div></div>
            </div>
        </div>
        
        <!-- Calls & Followup Page -->
        <div id="calls" class="page">
            <div class="page-header">
                <h2>📞 Calls & Followup</h2>
                <p>Manage call records and follow-up tasks</p>
            </div>
            <div class="card">
                <div class="filter-bar">
                    <button class="btn" onclick="loadCalls()">All Calls</button>
                    <button class="btn btn-secondary" onclick="loadFollowups()">Pending Followups</button>
                </div>
                <div id="callsContent"><div class="loading">Loading call records...</div></div>
            </div>
        </div>
    </div>
    
    <script>
        const API_BASE = window.location.origin;
        
        function showPage(pageId) {
            // Update URL hash
            window.location.hash = pageId;
            
            // Update active states
            document.querySelectorAll('.page').forEach(p => p.classList.remove('active'));
            document.querySelectorAll('.nav-item').forEach(n => n.classList.remove('active'));
            document.getElementById(pageId).classList.add('active');
            
            // Find and activate the corresponding nav item
            const navItems = document.querySelectorAll('.nav-item');
            navItems.forEach(item => {
                const onclick = item.getAttribute('onclick');
                if (onclick && onclick.includes(`'${pageId}'`)) {
                    item.classList.add('active');
                }
            });
            
            // Load page data
            if (pageId === 'dashboard') { loadStats(); loadLeads(); }
            else if (pageId === 'settings') loadSettings();
            else if (pageId === 'messages') loadMessages();
            else if (pageId === 'calls') loadCalls();
        }
        
        // Handle initial page load and hash changes
        function initRouting() {
            // Get page from hash or default to dashboard
            const hash = window.location.hash.substring(1) || 'dashboard';
            const validPages = ['dashboard', 'settings', 'messages', 'calls'];
            const pageId = validPages.includes(hash) ? hash : 'dashboard';
            
            showPage(pageId);
        }
        
        // Listen for hash changes (back/forward buttons)
        window.addEventListener('hashchange', () => {
            initRouting();
        });
        
        async function loadStats() {
            try {
                const res = await fetch(`${API_BASE}/dashboard/stats`);
                const data = await res.json();
                document.getElementById('totalLeads').textContent = data.leads?.total_leads || 0;
                document.getElementById('hotLeads').textContent = data.leads?.status_breakdown?.hot || 0;
                document.getElementById('warmLeads').textContent = data.leads?.status_breakdown?.warm || 0;
                document.getElementById('coldLeads').textContent = data.leads?.status_breakdown?.cold || 0;
                document.getElementById('avgScore').textContent = (data.leads?.score_statistics?.average || 0).toFixed(1);
                document.getElementById('totalConversations').textContent = data.conversations?.total_conversations || 0;
            } catch (e) { console.error('Error loading stats:', e); }
        }
        
        async function loadLeads() {
            const div = document.getElementById('leadsContent');
            div.innerHTML = '<div class="loading">Loading...</div>';
            try {
                const res = await fetch(`${API_BASE}/dashboard/leads?limit=10`);
                const data = await res.json();
                if (data.leads?.length > 0) {
                    let html = '<table><thead><tr><th>Phone</th><th>Score</th><th>Status</th><th>Created</th></tr></thead><tbody>';
                    data.leads.forEach(l => {
                        const cls = l.status === 'hot' ? 'badge-hot' : l.status === 'warm' ? 'badge-warm' : 'badge-cold';
                        html += `<tr><td>${l.phone_number || '-'}</td><td>${l.total_score || 0}</td><td><span class="badge ${cls}">${l.status || 'N/A'}</span></td><td>${l.created_at ? new Date(l.created_at).toLocaleDateString() : '-'}</td></tr>`;
                    });
                    div.innerHTML = html + '</tbody></table>';
                } else div.innerHTML = '<div class="loading">No leads found</div>';
            } catch (e) { div.innerHTML = `<div class="error">Error: ${e.message}</div>`; }
        }
        
        let editingKey = null;
        let existingSettings = [];
        
        // Auto-set category and sensitive flag based on selected key
        function onKeyChange() {
            const key = document.getElementById('settingKey').value;
            const categorySelect = document.getElementById('settingCategory');
            const sensitiveCheck = document.getElementById('settingSensitive');
            const warning = document.getElementById('keyExistsWarning');
            
            // Auto-set category based on key
            if (key.includes('WHATSAPP')) {
                categorySelect.value = 'whatsapp';
            } else if (key.includes('OPENAI')) {
                categorySelect.value = 'openai';
            } else if (key.includes('DB_') || key.includes('DATABASE')) {
                categorySelect.value = 'database';
            } else if (key.includes('SCORE')) {
                categorySelect.value = 'scoring';
            } else if (key.includes('GOOGLE_SHEETS')) {
                categorySelect.value = 'google_sheets';
            }
            
            // Auto-set sensitive flag for known sensitive keys
            const sensitiveKeys = ['WHATSAPP_ACCESS_TOKEN', 'WHATSAPP_APP_SECRET', 'WHATSAPP_VERIFY_TOKEN', 
                                 'OPENAI_API_KEY', 'DATABASE_URL', 'DB_PASSWORD', 'WEBHOOK_SECRET'];
            sensitiveCheck.checked = sensitiveKeys.includes(key);
            
            // Check if setting already exists
            const existing = existingSettings.find(s => s.key === key);
            if (existing && !editingKey) {
                warning.style.display = 'block';
                document.getElementById('saveButton').textContent = 'Update Existing Setting';
            } else {
                warning.style.display = 'none';
                document.getElementById('saveButton').textContent = 'Save Setting';
            }
        }
        
        function showAddForm() {
            editingKey = null;
            document.getElementById('formTitle').textContent = 'Add/Edit Setting';
            document.getElementById('settingForm').reset();
            document.getElementById('settingKey').disabled = false;
            document.getElementById('keyExistsWarning').style.display = 'none';
            document.getElementById('saveButton').textContent = 'Save Setting';
            document.getElementById('settingFormCard').style.display = 'block';
            document.getElementById('settingFormCard').scrollIntoView({ behavior: 'smooth' });
        }
        
        function cancelEdit() {
            document.getElementById('settingFormCard').style.display = 'none';
            editingKey = null;
            document.getElementById('keyExistsWarning').style.display = 'none';
        }
        
        async function editSetting(key) {
            try {
                const res = await fetch(`${API_BASE}/settings/${encodeURIComponent(key)}`);
                const data = await res.json();
                
                editingKey = key;
                document.getElementById('formTitle').textContent = 'Edit Setting';
                document.getElementById('settingKey').value = data.key;
                document.getElementById('settingKey').disabled = true;
                document.getElementById('settingValue').value = data.is_sensitive ? '' : (data.value || '');
                document.getElementById('settingCategory').value = data.category || '';
                document.getElementById('settingDescription').value = data.description || '';
                document.getElementById('settingSensitive').checked = data.is_sensitive || false;
                document.getElementById('keyExistsWarning').style.display = 'none';
                document.getElementById('saveButton').textContent = 'Update Setting';
                
                document.getElementById('settingFormCard').style.display = 'block';
                document.getElementById('settingFormCard').scrollIntoView({ behavior: 'smooth' });
            } catch (e) {
                alert('Error loading setting: ' + e.message);
            }
        }
        
        async function saveSetting(event) {
            event.preventDefault();
            const key = document.getElementById('settingKey').value;
            const value = document.getElementById('settingValue').value;
            const category = document.getElementById('settingCategory').value;
            const description = document.getElementById('settingDescription').value;
            const isSensitive = document.getElementById('settingSensitive').checked;
            
            if (!key) {
                alert('Please select a setting key');
                return;
            }
            
            try {
                // Check if setting already exists (for new settings)
                if (!editingKey) {
                    const existing = existingSettings.find(s => s.key === key);
                    if (existing) {
                        // Update existing instead of creating new
                        const update = confirm(`Setting "${key}" already exists. Do you want to update it?`);
                        if (!update) return;
                        editingKey = key;
                    }
                }
                
                const url = editingKey ? `${API_BASE}/settings/${encodeURIComponent(editingKey)}` : `${API_BASE}/settings`;
                const method = editingKey ? 'PUT' : 'POST';
                
                const body = {
                    value: value,
                    category: category || null,
                    description: description || null,
                    is_sensitive: isSensitive
                };
                
                if (!editingKey) {
                    body.key = key;
                }
                
                const res = await fetch(url, {
                    method: method,
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify(body)
                });
                
                if (!res.ok) {
                    const error = await res.json();
                    throw new Error(error.detail || 'Failed to save setting');
                }
                
                document.getElementById('settingFormCard').style.display = 'none';
                editingKey = null;
                loadSettings();
                
                // Show success message
                const div = document.getElementById('settingsContent');
                const successMsg = document.createElement('div');
                successMsg.className = 'success';
                successMsg.textContent = 'Setting saved successfully!';
                div.insertBefore(successMsg, div.firstChild);
                setTimeout(() => successMsg.remove(), 3000);
            } catch (e) {
                alert('Error saving setting: ' + e.message);
            }
        }
        
        async function deleteSetting(key) {
            if (!confirm(`Are you sure you want to delete setting "${key}"?`)) return;
            
            try {
                const res = await fetch(`${API_BASE}/settings/${encodeURIComponent(key)}`, {
                    method: 'DELETE'
                });
                
                if (!res.ok) throw new Error('Failed to delete setting');
                
                loadSettings();
            } catch (e) {
                alert('Error deleting setting: ' + e.message);
            }
        }
        
        async function loadSettings() {
            const div = document.getElementById('settingsContent');
            div.innerHTML = '<div class="loading">Loading...</div>';
            try {
                const res = await fetch(`${API_BASE}/settings`);
                const data = await res.json();
                
                // Store existing settings for duplicate checking
                existingSettings = data.settings || [];
                
                if (data.settings?.length > 0) {
                    // Group by category
                    const grouped = {};
                    data.settings.forEach(s => {
                        const cat = s.category || 'uncategorized';
                        if (!grouped[cat]) grouped[cat] = [];
                        grouped[cat].push(s);
                    });
                    
                    let html = '';
                    Object.keys(grouped).sort().forEach(cat => {
                        html += `<h4 style="margin: 20px 0 10px 0; color: #667eea; text-transform: capitalize;">${cat}</h4>`;
                        html += '<table><thead><tr><th>Key</th><th>Value</th><th>Description</th><th>Actions</th></tr></thead><tbody>';
                        grouped[cat].forEach(s => {
                            const valueDisplay = s.is_sensitive ? '<span style="color: #999;">*** (hidden)</span>' : (s.value || '-');
                            html += `<tr>
                                <td><strong>${s.key}</strong></td>
                                <td>${valueDisplay}</td>
                                <td>${s.description || '-'}</td>
                                <td>
                                    <button class="btn" onclick="editSetting('${s.key}')" style="padding: 5px 10px; font-size: 12px;">Edit</button>
                                    <button class="btn btn-secondary" onclick="deleteSetting('${s.key}')" style="padding: 5px 10px; font-size: 12px; background: #dc3545;">Delete</button>
                                </td>
                            </tr>`;
                        });
                        html += '</tbody></table>';
                    });
                    div.innerHTML = html;
                } else {
                    div.innerHTML = '<div class="loading">No settings found. Click "Add/Edit Setting" to create one.</div>';
                }
            } catch (e) {
                div.innerHTML = `<div class="error">Error: ${e.message}</div>`;
            }
        }
        
        async function loadMessages() {
            const div = document.getElementById('messagesContent');
            const status = document.getElementById('statusFilter').value;
            const phone = document.getElementById('phoneFilter').value;
            div.innerHTML = '<div class="loading">Loading...</div>';
            try {
                let url = `${API_BASE}/messages?limit=50`;
                if (status) url += `&status=${status}`;
                if (phone) url += `&phone_number=${phone}`;
                const res = await fetch(url);
                const data = await res.json();
                if (data.messages?.length > 0) {
                    let html = '<table><thead><tr><th>Phone</th><th>Status</th><th>Direction</th><th>Content</th><th>Time</th></tr></thead><tbody>';
                    data.messages.forEach(m => {
                        const cls = m.lead_status === 'hot' ? 'badge-hot' : m.lead_status === 'warm' ? 'badge-warm' : 'badge-cold';
                        html += `<tr><td>${m.phone_number}</td><td><span class="badge ${cls}">${m.lead_status || 'N/A'}</span></td><td>${m.direction}</td><td>${(m.content || '').substring(0, 50)}...</td><td>${m.timestamp ? new Date(m.timestamp).toLocaleString() : '-'}</td></tr>`;
                    });
                    div.innerHTML = html + '</tbody></table>';
                } else div.innerHTML = '<div class="loading">No messages found</div>';
            } catch (e) { div.innerHTML = `<div class="error">Error: ${e.message}</div>`; }
        }
        
        async function loadCalls() {
            const div = document.getElementById('callsContent');
            div.innerHTML = '<div class="loading">Loading...</div>';
            try {
                const res = await fetch(`${API_BASE}/calls?limit=50`);
                const data = await res.json();
                if (data.call_records?.length > 0) {
                    let html = '<table><thead><tr><th>Lead</th><th>Type</th><th>Outcome</th><th>Followup</th><th>Date</th></tr></thead><tbody>';
                    data.call_records.forEach(c => {
                        html += `<tr><td>${c.lead_phone || '-'}</td><td>${c.call_type}</td><td>${c.outcome || '-'}</td><td>${c.followup_required ? 'Yes' : 'No'}</td><td>${c.created_at ? new Date(c.created_at).toLocaleString() : '-'}</td></tr>`;
                    });
                    div.innerHTML = html + '</tbody></table>';
                } else div.innerHTML = '<div class="loading">No call records found</div>';
            } catch (e) { div.innerHTML = `<div class="error">Error: ${e.message}</div>`; }
        }
        
        async function loadFollowups() {
            const div = document.getElementById('callsContent');
            div.innerHTML = '<div class="loading">Loading...</div>';
            try {
                const res = await fetch(`${API_BASE}/calls/followups?pending_only=true`);
                const data = await res.json();
                if (data.followups?.length > 0) {
                    let html = '<table><thead><tr><th>Lead</th><th>Followup Date</th><th>Notes</th><th>Actions</th></tr></thead><tbody>';
                    data.followups.forEach(f => {
                        html += `<tr><td>${f.lead_phone || '-'}</td><td>${f.followup_date ? new Date(f.followup_date).toLocaleString() : '-'}</td><td>${f.notes || '-'}</td><td><button class="btn">Complete</button></td></tr>`;
                    });
                    div.innerHTML = html + '</tbody></table>';
                } else div.innerHTML = '<div class="loading">No pending followups</div>';
            } catch (e) { div.innerHTML = `<div class="error">Error: ${e.message}</div>`; }
        }
        
        function clearFilters() {
            document.getElementById('statusFilter').value = '';
            document.getElementById('phoneFilter').value = '';
            loadMessages();
        }
        
        
        window.addEventListener('DOMContentLoaded', () => {
            // Initialize routing - this will load the correct page based on URL hash
            initRouting();
            
            // Auto-refresh dashboard if it's active
            setInterval(() => { 
                if (document.getElementById('dashboard').classList.contains('active')) { 
                    loadStats(); 
                    loadLeads(); 
                } 
            }, 30000);
        });
    </script>
</body>
</html>"""
