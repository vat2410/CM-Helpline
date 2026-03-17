const API_BASE = 'http://127.0.0.1:8000';

let authToken = localStorage.getItem('token');
let userRole = localStorage.getItem('role');
let userData = null;
let stateData = [];

document.addEventListener('DOMContentLoaded', () => {
    if(authToken) fetchUser();
    else renderAuthScreen();
});

const showToast = (title, desc, type = 'success') => {
    const toast = document.getElementById('toast');
    const toastIcon = document.getElementById('toast-icon');
    toast.className = `fixed top-5 right-5 z-50 transform transition-all duration-300 translate-x-[150%] opacity-0 max-w-sm w-full bg-white shadow-xl rounded-lg border-l-4 p-4 border-${type === 'success' ? 'green' : type==='error'?'red':'blue'}-500`;
    toastIcon.className = `fa-solid ${type==='success'?'fa-check-circle text-green-500':type==='error'?'fa-circle-exclamation text-red-500':'fa-info-circle text-blue-500'} mt-0.5`;
    
    document.getElementById('toast-title').innerText = title;
    document.getElementById('toast-desc').innerText = desc;
    
    toast.style.transform = 'translateX(0)';
    toast.style.opacity = '1';
    
    setTimeout(() => {
        toast.style.transform = 'translateX(150%)';
        toast.style.opacity = '0';
    }, 4000);
}

// ==========================================
// Authentication Logic
// ==========================================
async function fetchUser() {
    try {
        const res = await fetch(`${API_BASE}/auth/me`, {
            headers: {"Authorization": `Bearer ${authToken}`}
        });
        if(!res.ok) throw new Error("Invalid Session");
        userData = await res.json();
        
        document.getElementById('user-info').classList.remove('hidden');
        document.getElementById('logout-btn').classList.remove('hidden');
        document.getElementById('user-name-display').innerText = userData.name;
        
        renderDashboard();
    } catch (e) {
        logout(true);
    }
}

async function login(e) {
    e.preventDefault();
    const phone = document.getElementById('l-phone').value;
    const pwd = document.getElementById('l-pwd').value;
    
    const fd = new URLSearchParams();
    fd.append('username', phone);
    fd.append('password', pwd);

    try {
        const res = await fetch(`${API_BASE}/auth/login`, {
            method: 'POST',
            body: fd
        });
        if(!res.ok) throw new Error("Login failed");
        
        const data = await res.json();
        authToken = data.access_token;
        userRole = data.role;
        localStorage.setItem('token', authToken);
        localStorage.setItem('role', userRole);
        
        fetchUser();
    } catch(e) {
        showToast("Error", "Check credentials", "error");
    }
}

async function register(e) {
    e.preventDefault();
    const payload = {
        name: document.getElementById('r-name').value,
        phone: document.getElementById('r-phone').value,
        password: document.getElementById('r-pwd').value,
        role: document.getElementById('r-role').value
    };

    try {
        const res = await fetch(`${API_BASE}/auth/register`, {
            method: 'POST', headers: {'Content-Type': 'application/json'},
            body: JSON.stringify(payload)
        });
        if(!res.ok) throw new Error("Registration fail");
        
        showToast("Success", "Registered! Please login.");
        toggleAuthMode();
    } catch(e) {
        showToast("Error", "Phone may already be registered.", "error");
    }
}

function logout(silent = false) {
    authToken = null;
    userRole = null;
    userData = null;
    localStorage.removeItem('token');
    localStorage.removeItem('role');
    
    document.getElementById('user-info').classList.add('hidden');
    document.getElementById('logout-btn').classList.add('hidden');
    
    if(!silent) showToast("Logged Out", "See you next time", "info");
    renderAuthScreen();
}

function toggleAuthMode() {
    const isLogin = document.getElementById('login-form').classList.contains('hidden');
    if(isLogin) {
        document.getElementById('login-form').classList.remove('hidden');
        document.getElementById('register-form').classList.add('hidden');
    } else {
        document.getElementById('login-form').classList.add('hidden');
        document.getElementById('register-form').classList.remove('hidden');
    }
}

function renderAuthScreen() {
    document.getElementById('app-content').innerHTML = `
    <div class="max-w-md mx-auto mt-10 bg-white p-8 rounded-2xl shadow-sm border border-slate-200 fade-in">
        <div class="text-center mb-8">
            <h2 class="text-2xl font-bold text-slate-900">Welcome to GovLine</h2>
            <p class="text-sm text-slate-500 mt-1">Smart Government Helpline System</p>
        </div>
        
        <div id="login-form">
            <form onsubmit="login(event)" class="space-y-4">
                <div>
                    <label class="block text-sm font-medium text-slate-700 mb-1">Phone Number (मोबाइल नंबर)</label>
                    <input type="tel" id="l-phone" required class="w-full border-slate-300 rounded-lg p-2.5 border focus:ring-saffron focus:border-saffron bg-slate-50">
                </div>
                <div>
                    <label class="block text-sm font-medium text-slate-700 mb-1">Password (पासवर्ड)</label>
                    <input type="password" id="l-pwd" required class="w-full border-slate-300 rounded-lg p-2.5 border focus:ring-saffron focus:border-saffron bg-slate-50">
                </div>
                <button type="submit" class="w-full bg-[#FF9933] hover:bg-[#e68a2e] text-white font-bold py-3 rounded-lg shadow-sm transition">Sign In / प्रवेश करें</button>
            </form>
            <p class="mt-6 text-center text-sm text-slate-600">New citizen? <button onclick="toggleAuthMode()" class="text-[#000080] font-semibold hover:underline">Register here</button></p>
        </div>

        <div id="register-form" class="hidden">
            <form onsubmit="register(event)" class="space-y-4">
                <div>
                    <label class="block text-sm font-medium text-slate-700 mb-1">Full Name (पूरा नाम)</label>
                    <input type="text" id="r-name" required class="w-full border-slate-300 rounded-lg p-2.5 border focus:ring-saffron focus:border-saffron">
                </div>
                <div>
                    <label class="block text-sm font-medium text-slate-700 mb-1">10-Digit Phone (फ़ोन)</label>
                    <input type="tel" id="r-phone" required pattern="[0-9]{10}" class="w-full border-slate-300 rounded-lg p-2.5 border focus:ring-saffron focus:border-saffron">
                </div>
                <div>
                    <label class="block text-sm font-medium text-slate-700 mb-1">Create Password</label>
                    <input type="password" id="r-pwd" required class="w-full border-slate-300 rounded-lg p-2.5 border focus:ring-saffron focus:border-saffron">
                </div>
                <div>
                    <label class="block text-sm font-medium text-slate-700 mb-1">User Type</label>
                    <select id="r-role" class="w-full border-slate-300 rounded-lg p-2.5 border">
                        <option value="citizen">Citizen (नागरिक)</option>
                        <option value="staff">Government Staff (कर्मचारी)</option>
                        <option value="admin">Admin (प्रशासक)</option>
                    </select>
                </div>
                <button type="submit" class="w-full bg-[#138808] hover:bg-[#107006] text-white font-bold py-3 rounded-lg shadow-sm transition mt-2">Create Account</button>
            </form>
            <p class="mt-4 text-center text-sm text-slate-600">Already have account? <button onclick="toggleAuthMode()" class="text-[#000080] font-semibold hover:underline">Login</button></p>
        </div>
    </div>
    `;
}

// ==========================================
// Dashboard Logic
// ==========================================
async function fetchComplaints() {
    const res = await fetch(`${API_BASE}/complaints`, { headers: {"Authorization": `Bearer ${authToken}`} });
    stateData = await res.json();
}

async function renderDashboard() {
    const c = document.getElementById('app-content');
    c.innerHTML = '<div class="flex justify-center mt-20"><div class="loader w-10 h-10 border-4"></div></div>';
    await fetchComplaints();
    
    if(userRole === 'citizen') c.innerHTML = getCitizenUI();
    else if(userRole === 'staff') c.innerHTML = getStaffUI();
    else if(userRole === 'admin') c.innerHTML = getAdminUI();
}

// ==========================================
// UIs
// ==========================================
const getStatusBadge = (status) => {
    if(status.toLowerCase().includes('pending')) return `<span class="bg-yellow-100 text-yellow-800 border-yellow-200 border px-2 py-0.5 rounded text-xs font-bold">Pending (लंबित)</span>`;
    if(status.toLowerCase().includes('progress')) return `<span class="bg-blue-100 text-blue-800 border-blue-200 border px-2 py-0.5 rounded text-xs font-bold">In Progress (प्रगति पर)</span>`;
    return `<span class="bg-green-100 text-green-800 border-green-200 border px-2 py-0.5 rounded text-xs font-bold">Resolved (समाधान हो गया)</span>`;
}

const getPriBadge = (pri) => pri.toLowerCase() === 'high' ? `<span class="text-red-600 font-bold text-xs"><i class="fa-solid fa-fire"></i> HIGH (जरूरी)</span>` : `<span class="text-slate-500 font-semibold text-xs">NORMAL</span>`;

async function submitComplaint(e) {
    e.preventDefault();
    const btn = document.getElementById('sub-btn');
    btn.innerHTML = 'Sending...'; btn.disabled = true;
    
    try {
        await fetch(`${API_BASE}/complaint`, {
            method: 'POST',
            headers: {'Content-Type':'application/json', 'Authorization': `Bearer ${authToken}`},
            body: JSON.stringify({description: document.getElementById('c-desc').value})
        });
        showToast("Success", "Complaint registered and routed by AI!");
        renderDashboard();
    } catch(e) { showToast("Error", "Failed to send"); }
}

function getCitizenUI() {
    const list = stateData.map(c => `
        <div class="bg-white p-4 rounded-xl border border-slate-200 mb-3 shadow-sm hover:shadow-md transition">
            <p class="text-sm font-medium text-slate-900 mb-2">"${c.description}"</p>
            <div class="flex flex-wrap items-center justify-between gap-2 mt-3">
                <div class="flex gap-2 items-center">
                    <span class="bg-slate-100 px-2 py-1 rounded text-xs font-semibold text-slate-700"><i class="fa-solid fa-tag"></i> ${c.category}</span>
                    <span class="text-xs text-slate-500"><i class="fa-solid fa-building"></i> ${c.assigned_to}</span>
                </div>
                <div class="flex items-center gap-3">
                    ${getPriBadge(c.priority)}
                    ${getStatusBadge(c.status)}
                </div>
            </div>
        </div>
    `).join('') || '<p class="text-slate-500 text-center py-6">No complaints found. (कोई शिकायत नहीं मिली)</p>';

    return `
    <div class="max-w-3xl mx-auto space-y-6 fade-in">
        <div class="bg-white p-6 rounded-2xl shadow-sm border border-slate-200">
            <h2 class="text-xl font-bold text-[#000080] mb-1">📝 Submit Complaint (शिकायत दर्ज करें)</h2>
            <p class="text-xs text-slate-500 mb-4">Our AI will automatically scan and route your issue to the correct department.</p>
            <form onsubmit="submitComplaint(event)">
                <textarea id="c-desc" required rows="4" placeholder="Describe your issue detailedly... (e.g. Traffic light broken at XYZ junction)" class="w-full border-slate-300 rounded-xl p-4 border focus:ring-[#FF9933] focus:border-[#FF9933] bg-slate-50 text-sm mb-3"></textarea>
                <div class="flex justify-end">
                    <button type="submit" id="sub-btn" class="bg-[#138808] hover:bg-[#107006] text-white font-bold py-2.5 px-6 rounded-lg transition shadow-sm w-full sm:w-auto">
                        Submit Issue <i class="fa-solid fa-paper-plane ml-1"></i>
                    </button>
                </div>
            </form>
        </div>

        <div>
            <h3 class="text-lg font-bold text-slate-800 mb-3">Your History (इतिहास)</h3>
            ${list}
        </div>
    </div>`;
}

async function updateStatus(id, stat) {
    await fetch(`${API_BASE}/complaint/${id}`, {
        method: 'PATCH',
        headers: {'Content-Type':'application/json', 'Authorization': `Bearer ${authToken}`},
        body: JSON.stringify({status: stat})
    });
    showToast("Updated", `Marked as ${stat}`);
    renderDashboard();
}

function getStaffUI() {
    const list = stateData.map(c => `
        <tr class="border-b last:border-0 hover:bg-slate-50">
            <td class="p-3 text-sm">${c.description}<br><span class="text-xs text-slate-400">ID: ${c.id.substring(0,8)}</span></td>
            <td class="p-3 text-sm font-semibold">${c.category}</td>
            <td class="p-3">${getPriBadge(c.priority)}</td>
            <td class="p-3">${getStatusBadge(c.status)}</td>
            <td class="p-3">
                <select onchange="updateStatus('${c.id}', this.value)" class="text-xs border-slate-300 rounded p-1 cursor-pointer">
                    <option value="" disabled selected>Update...</option>
                    <option value="Pending">Pending</option>
                    <option value="In Progress">In Progress</option>
                    <option value="Resolved">Resolved</option>
                </select>
            </td>
        </tr>
    `).join('') || '<tr><td colspan="5" class="py-10 text-center">No assigned complaints.</td></tr>';

    return `
    <div class="fade-in max-w-6xl mx-auto">
        <h2 class="text-2xl font-bold text-slate-900 mb-4">Department Inbox</h2>
        <div class="bg-white border rounded-xl overflow-hidden shadow-sm">
            <table class="w-full text-left border-collapse">
                <thead class="bg-slate-100 text-slate-600 text-xs uppercase font-semibold">
                    <tr><th class="p-3">Issue Details</th><th class="p-3">AI Tag</th><th class="p-3">Priority</th><th class="p-3">State</th><th class="p-3">Actions</th></tr>
                </thead>
                <tbody>${list}</tbody>
            </table>
        </div>
    </div>`;
}

function getAdminUI() {
    const t=stateData.length, r=stateData.filter(x=>x.status==='Resolved').length;
    return `
    <div class="fade-in max-w-6xl mx-auto space-y-6">
        <h2 class="text-2xl font-bold text-slate-900">National Overview (प्रशासनिक डैशबोर्ड)</h2>
        <div class="grid grid-cols-3 gap-4">
            <div class="bg-white p-6 rounded-xl border shadow-sm text-center">
                <div class="text-3xl font-bold text-slate-800">${t}</div><div class="text-sm text-slate-500 font-medium">Total Cases</div>
            </div>
            <div class="bg-white p-6 rounded-xl border shadow-sm text-center">
                <div class="text-3xl font-bold text-[#FF9933]">${t-r}</div><div class="text-sm text-slate-500 font-medium">Pending Action</div>
            </div>
            <div class="bg-white p-6 rounded-xl border shadow-sm text-center">
                <div class="text-3xl font-bold text-[#138808]">${r}</div><div class="text-sm text-slate-500 font-medium">Resolved</div>
            </div>
        </div>
        <div class="bg-white p-6 border rounded-xl shadow-sm">
            <h3 class="font-bold text-slate-800 mb-4">Live System Stream</h3>
            <div class="space-y-3 max-h-96 overflow-y-auto pr-2">
                ${stateData.map(c=> `
                    <div class="bg-slate-50 p-3 rounded flex justify-between items-center text-sm border border-slate-100">
                        <div>
                            <span class="font-bold text-[#000080]">Citizen (${c.user_id.substring(0,4)})</span> 
                            reported <span class="font-semibold text-slate-700">${c.category}</span> routed to ${c.assigned_to}.
                            <br><span class="text-xs text-slate-500">"${c.description}"</span>
                        </div>
                        <div class="text-right">
                            ${getPriBadge(c.priority)}<br>${getStatusBadge(c.status)}
                        </div>
                    </div>
                `).join('')}
            </div>
        </div>
    </div>`;
}
