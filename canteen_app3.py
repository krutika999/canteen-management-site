"""
====================================================
  COLLEGE CANTEEN MANAGEMENT SYSTEM
  Python Flask + HTML/CSS/JS + PostgreSQL

  SETUP:
    pip install flask psycopg2-binary
    python canteen_app.py
    Open: http://localhost:5000
    Admin: http://localhost:5000/admin
    Admin login: username=admin  password=admin123
====================================================
"""

from flask import Flask, render_template_string, request, jsonify
import psycopg2
from datetime import datetime

app = Flask(__name__)
app.secret_key = "canteen_secret_123"

# ── PostgreSQL Connection ──────────────────────────────────────────────────────
DB_CONFIG = {
    "host":     "localhost",
    "database": "kdb",
    "user":     "postgres",
    "password": "meeka9",
    "port":     "5432"
}

def get_connection():
    return psycopg2.connect(**DB_CONFIG)

# ── Create all Tables ──────────────────────────────────────────────────────────
def init_db():
    conn = get_connection()
    cur  = conn.cursor()

    # Users table
    cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id       SERIAL PRIMARY KEY,
            name     VARCHAR(100) NOT NULL,
            username VARCHAR(100) UNIQUE NOT NULL,
            password VARCHAR(100) NOT NULL,
            role     VARCHAR(20)  NOT NULL
        );
    """)

    # Orders table
    cur.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            id           SERIAL PRIMARY KEY,
            username     VARCHAR(100) NOT NULL,
            user_name    VARCHAR(100) NOT NULL,
            role         VARCHAR(20)  NOT NULL,
            items        TEXT         NOT NULL,
            subtotal     INTEGER      NOT NULL,
            gst          INTEGER      NOT NULL,
            total        INTEGER      NOT NULL,
            payment_mode VARCHAR(20)  NOT NULL,
            status       VARCHAR(20)  NOT NULL DEFAULT 'Confirmed',
            order_time   TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP
        );
    """)

    conn.commit()
    cur.close()
    conn.close()
    print("PostgreSQL connected! Tables ready.")

# ── Canteen Menu ───────────────────────────────────────────────────────────────
MENU = [
    {"id": 1,  "name": "Pohe",          "price": 15, "emoji": "🍛", "category": "Breakfast"},
    {"id": 2,  "name": "Upma",          "price": 20, "emoji": "🥣", "category": "Breakfast"},
    {"id": 3,  "name": "Shira",         "price": 25, "emoji": "🍮", "category": "Breakfast"},
    {"id": 4,  "name": "Tea",           "price": 12, "emoji": "🍵", "category": "Beverages"},
    {"id": 5,  "name": "Hot Coffee",    "price": 15, "emoji": "☕", "category": "Beverages"},
    {"id": 6,  "name": "Cold Coffee",   "price": 20, "emoji": "🧋", "category": "Beverages"},
    {"id": 7,  "name": "Noodles",       "price": 50, "emoji": "🍜", "category": "Chinese"},
    {"id": 8,  "name": "Fried Rice",    "price": 60, "emoji": "🍳", "category": "Chinese"},
    {"id": 9,  "name": "Schezwan Rice", "price": 55, "emoji": "🌶️", "category": "Chinese"},
    {"id": 10, "name": "Triple Rice",   "price": 65, "emoji": "🍚", "category": "Chinese"},
    {"id": 11, "name": "Mini Thali",    "price": 35, "emoji": "🥘", "category": "Meals"},
    {"id": 12, "name": "Lunch Thali",   "price": 50, "emoji": "🍱", "category": "Meals"},
    {"id": 13, "name": "Full Thali",    "price": 70, "emoji": "🫕", "category": "Meals"},
    {"id": 14, "name": "Maggie",        "price": 30, "emoji": "🍝", "category": "Others"},
    {"id": 15, "name": "Sandwich",      "price": 45, "emoji": "🥪", "category": "Others"},
    {"id": 16, "name": "Fries",         "price": 50, "emoji": "🍟", "category": "Others"},
    {"id": 17, "name": "Burger",        "price": 40, "emoji": "🍔", "category": "Others"},
    {"id": 18, "name": "Pizza",         "price": 60, "emoji": "🍕", "category": "Others"},
    {"id": 19, "name": "Coke",          "price": 20, "emoji": "🥤", "category": "Cold Drinks"},
    {"id": 20, "name": "Sprite",        "price": 20, "emoji": "🥤", "category": "Cold Drinks"},
    {"id": 21, "name": "Taak",          "price": 20, "emoji": "🥛", "category": "Cold Drinks"},
    {"id": 22, "name": "Maaza",         "price": 20, "emoji": "🥭", "category": "Cold Drinks"},
    {"id": 23, "name": "Frooti",        "price": 15, "emoji": "🍹", "category": "Cold Drinks"},
]

# ══════════════════════════════════════════════════════════════════════════════
#  MAIN APP HTML
# ══════════════════════════════════════════════════════════════════════════════
HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>College Canteen</title>
<link href="https://fonts.googleapis.com/css2?family=Poppins:wght@400;500;600;700;800&display=swap" rel="stylesheet">
<style>
  * { margin:0; padding:0; box-sizing:border-box; }
  body { font-family:'Poppins',sans-serif; background:#f0f4f8; color:#1a1a2e; min-height:100vh; }
  .page { display:none; min-height:100vh; }
  .page.active { display:flex; flex-direction:column; }

  .auth-wrap {
    min-height:100vh; display:flex; align-items:center; justify-content:center;
    background:linear-gradient(135deg,#ff6b35,#f7931e,#ffcd3c); padding:20px;
  }
  .auth-card {
    background:white; border-radius:24px; padding:40px 36px;
    width:100%; max-width:420px; box-shadow:0 20px 60px rgba(0,0,0,0.15);
  }
  .auth-logo { text-align:center; margin-bottom:28px; }
  .auth-logo .icon { font-size:56px; display:block; }
  .auth-logo h1 { font-size:26px; font-weight:800; margin-top:8px; }
  .auth-logo p  { color:#888; font-size:13px; margin-top:4px; }

  .role-grid { display:grid; grid-template-columns:1fr 1fr; gap:12px; margin-bottom:24px; }
  .role-btn {
    border:2px solid #eee; border-radius:14px; padding:18px 10px;
    background:white; cursor:pointer; text-align:center; transition:all 0.2s;
  }
  .role-btn .r-icon { font-size:32px; display:block; margin-bottom:6px; }
  .role-btn .r-name { font-weight:600; font-size:15px; color:#333; }
  .role-btn .r-sub  { font-size:11px; color:#999; margin-top:2px; }
  .role-btn:hover, .role-btn.selected {
    border-color:#ff6b35; background:#fff5f0;
    transform:translateY(-2px); box-shadow:0 4px 16px rgba(255,107,53,0.2);
  }
  label { display:block; font-size:13px; font-weight:600; color:#555; margin-bottom:6px; margin-top:16px; }
  input[type=text], input[type=password] {
    width:100%; padding:12px 16px; border:2px solid #eee; border-radius:10px;
    font-size:14px; font-family:'Poppins',sans-serif; outline:none; transition:border 0.2s;
  }
  input:focus { border-color:#ff6b35; }
  .btn {
    width:100%; padding:14px; border:none; border-radius:12px; font-size:16px;
    font-weight:700; font-family:'Poppins',sans-serif; cursor:pointer; margin-top:20px; transition:all 0.2s;
  }
  .btn-primary { background:linear-gradient(90deg,#ff6b35,#f7931e); color:white; }
  .btn-primary:hover { transform:translateY(-1px); box-shadow:0 6px 20px rgba(255,107,53,0.4); }
  .btn-outline { background:white; border:2px solid #ff6b35; color:#ff6b35; margin-top:10px; }
  .btn-outline:hover { background:#fff5f0; }
  .switch-link { text-align:center; margin-top:16px; font-size:13px; color:#888; }
  .switch-link a { color:#ff6b35; font-weight:600; cursor:pointer; }
  .msg { padding:10px 14px; border-radius:8px; font-size:13px; margin-top:12px; text-align:center; display:none; }
  .msg.error   { background:#fff0f0; color:#e53e3e; border:1px solid #fed7d7; }
  .msg.success { background:#f0fff4; color:#38a169; border:1px solid #c6f6d5; }

  .navbar {
    background:linear-gradient(90deg,#ff6b35,#f7931e);
    padding:0 20px; display:flex; align-items:center; justify-content:space-between;
    height:62px; position:sticky; top:0; z-index:100;
    box-shadow:0 2px 12px rgba(255,107,53,0.3);
  }
  .nav-brand  { color:white; font-size:20px; font-weight:800; }
  .nav-right  { display:flex; align-items:center; gap:14px; }
  .nav-badge  {
    background:white; color:#ff6b35; font-weight:700; font-size:13px;
    padding:6px 14px; border-radius:20px; cursor:pointer; transition:all 0.2s;
  }
  .nav-badge:hover { transform:scale(1.05); }
  .nav-user   { color:white; font-size:13px; }
  .nav-logout { color:rgba(255,255,255,0.85); font-size:12px; cursor:pointer; text-decoration:underline; }

  .menu-wrap { padding:20px; max-width:900px; margin:0 auto; width:100%; }
  .menu-welcome { margin-bottom:20px; }
  .menu-welcome h2 { font-size:22px; font-weight:800; }
  .menu-welcome p  { color:#888; font-size:13px; }
  .category-tabs { display:flex; gap:10px; flex-wrap:wrap; margin-bottom:20px; }
  .cat-tab {
    padding:8px 18px; border-radius:20px; border:2px solid #eee;
    background:white; font-size:13px; font-weight:600; cursor:pointer; transition:all 0.2s; color:#555;
  }
  .cat-tab.active,.cat-tab:hover { background:#ff6b35; border-color:#ff6b35; color:white; }
  .menu-grid { display:grid; grid-template-columns:repeat(auto-fill,minmax(200px,1fr)); gap:16px; }
  .menu-card {
    background:white; border-radius:18px; padding:20px 16px;
    text-align:center; box-shadow:0 2px 12px rgba(0,0,0,0.07);
    transition:all 0.2s; border:2px solid transparent;
  }
  .menu-card:hover { transform:translateY(-4px); box-shadow:0 8px 24px rgba(0,0,0,0.12); border-color:#ff6b35; }
  .item-emoji { font-size:44px; margin-bottom:8px; display:block; }
  .item-name  { font-weight:700; font-size:15px; margin-bottom:4px; }
  .item-price { color:#ff6b35; font-weight:800; font-size:16px; }
  .add-btn {
    margin-top:12px; width:100%; padding:8px; border:none;
    background:linear-gradient(90deg,#ff6b35,#f7931e); color:white;
    border-radius:8px; font-weight:700; font-size:14px;
    font-family:'Poppins',sans-serif; cursor:pointer; transition:all 0.2s;
  }
  .add-btn:hover { opacity:0.85; }

  .cart-wrap { padding:20px; max-width:700px; margin:0 auto; width:100%; }
  .cart-wrap h2 { font-size:22px; font-weight:800; margin-bottom:20px; }
  .empty-cart { text-align:center; padding:60px 20px; color:#aaa; }
  .empty-cart .e-icon { font-size:64px; margin-bottom:12px; }
  .cart-item {
    background:white; border-radius:16px; padding:16px 20px;
    display:flex; align-items:center; gap:14px;
    margin-bottom:12px; box-shadow:0 2px 8px rgba(0,0,0,0.06);
  }
  .ci-emoji { font-size:36px; }
  .ci-info  { flex:1; }
  .ci-name  { font-weight:700; font-size:15px; }
  .ci-price { color:#ff6b35; font-weight:600; font-size:14px; }
  .qty-ctrl { display:flex; align-items:center; gap:10px; }
  .qty-btn  {
    width:32px; height:32px; border-radius:8px; border:none;
    background:#ff6b35; color:white; font-size:18px; font-weight:700;
    cursor:pointer; font-family:'Poppins',sans-serif;
  }
  .qty-num  { font-weight:700; font-size:16px; min-width:24px; text-align:center; }
  .del-btn  { background:#fff0f0; border:none; color:#e53e3e; font-size:18px; width:36px; height:36px; border-radius:8px; cursor:pointer; }
  .cart-summary { background:white; border-radius:16px; padding:20px; box-shadow:0 2px 8px rgba(0,0,0,0.06); margin-top:16px; }
  .summary-row { display:flex; justify-content:space-between; margin-bottom:10px; font-size:15px; }
  .summary-row.total { font-size:20px; font-weight:800; border-top:2px dashed #eee; padding-top:14px; margin-top:4px; }
  .total-val { color:#ff6b35; }

  .pay-wrap { padding:20px; max-width:500px; margin:0 auto; width:100%; }
  .pay-wrap h2 { font-size:22px; font-weight:800; margin-bottom:20px; }
  .pay-methods { display:grid; grid-template-columns:1fr 1fr; gap:14px; margin-bottom:24px; }
  .pay-card { border:2px solid #eee; border-radius:16px; padding:20px 14px; text-align:center; cursor:pointer; transition:all 0.2s; background:white; }
  .pay-card .p-icon { font-size:36px; margin-bottom:8px; display:block; }
  .pay-card .p-name { font-weight:700; font-size:15px; color:#333; }
  .pay-card .p-sub  { font-size:11px; color:#999; margin-top:3px; }
  .pay-card.selected { border-color:#ff6b35; background:#fff5f0; }
  .qr-box { background:white; border-radius:16px; padding:24px; text-align:center; margin-bottom:20px; box-shadow:0 2px 12px rgba(0,0,0,0.08); }
  .qr-box h3 { font-size:16px; font-weight:700; margin-bottom:4px; }
  .qr-box p  { font-size:12px; color:#888; margin-bottom:16px; }
  .qr-img { width:200px; height:200px; margin:0 auto; background:linear-gradient(135deg,#1a73e8,#0d47a1); border-radius:16px; display:flex; align-items:center; justify-content:center; font-size:80px; box-shadow:0 8px 24px rgba(26,115,232,0.3); }
  .upi-id { background:#f5f5f5; border-radius:8px; padding:10px 16px; font-size:13px; margin-top:12px; }
  .upi-id span { font-weight:700; color:#1a73e8; }
  .cash-box { background:white; border-radius:16px; padding:24px; text-align:center; margin-bottom:20px; box-shadow:0 2px 12px rgba(0,0,0,0.08); }
  .cash-box .c-icon { font-size:56px; margin-bottom:12px; }
  .cash-box h3 { font-weight:700; font-size:18px; margin-bottom:8px; }
  .cash-box p  { font-size:13px; color:#666; line-height:1.6; }
  .pay-total-bar { background:white; border-radius:14px; padding:16px 20px; display:flex; justify-content:space-between; align-items:center; margin-bottom:16px; box-shadow:0 2px 8px rgba(0,0,0,0.06); }
  .pay-total-bar .label { font-size:13px; color:#888; font-weight:600; }
  .pay-total-bar .val   { font-size:22px; font-weight:800; color:#ff6b35; }

  .success-wrap { min-height:100vh; display:flex; align-items:center; justify-content:center; background:linear-gradient(135deg,#38a169,#276749); padding:20px; }
  .success-card { background:white; border-radius:28px; padding:48px 36px; max-width:420px; width:100%; text-align:center; box-shadow:0 20px 60px rgba(0,0,0,0.2); }
  .tick { font-size:80px; animation:pop 0.5s ease; }
  @keyframes pop { 0%{transform:scale(0)} 80%{transform:scale(1.2)} 100%{transform:scale(1)} }
  .success-card h1 { font-size:26px; font-weight:800; color:#276749; margin:16px 0 8px; }
  .success-card p  { color:#666; font-size:14px; line-height:1.6; }
  .order-num { background:#f0fff4; border-radius:10px; padding:10px 20px; margin:20px 0; font-size:18px; font-weight:800; color:#38a169; }
</style>
</head>
<body>

<!-- PAGE 1: ROLE SELECTION -->
<div id="page-role" class="page active">
  <div class="auth-wrap">
    <div class="auth-card">
      <div class="auth-logo">
        <span class="icon">🍽️</span>
        <h1>College Canteen</h1>
        <p>Welcome! Please select your role</p>
      </div>
      <div class="role-grid">
        <div class="role-btn" id="role-student" onclick="selectRole('student')">
          <span class="r-icon">🎓</span>
          <div class="r-name">Student</div>
          <div class="r-sub">Login / Register</div>
        </div>
        <div class="role-btn" id="role-staff" onclick="selectRole('staff')">
          <span class="r-icon">👔</span>
          <div class="r-name">Staff</div>
          <div class="r-sub">Login / Register</div>
        </div>
      </div>
      <button class="btn btn-primary" onclick="goToAuth()">Continue</button>
      <div id="role-msg" class="msg error">Please select a role first!</div>
    </div>
  </div>
</div>

<!-- PAGE 2: LOGIN -->
<div id="page-login" class="page">
  <div class="auth-wrap">
    <div class="auth-card">
      <div class="auth-logo">
        <span class="icon">🔑</span>
        <h1>Welcome Back!</h1>
        <p id="login-role-label">Login as Student</p>
      </div>
      <label>Username</label>
      <input type="text" id="login-user" placeholder="Enter your username">
      <label>Password</label>
      <input type="password" id="login-pass" placeholder="Enter your password">
      <div id="login-msg" class="msg"></div>
      <button class="btn btn-primary" onclick="doLogin()">Login</button>
      <button class="btn btn-outline" onclick="showPage('page-register')">Don't have an account? Register</button>
      <div class="switch-link"><a onclick="showPage('page-role')">Back to Role Selection</a></div>
    </div>
  </div>
</div>

<!-- PAGE 3: REGISTER -->
<div id="page-register" class="page">
  <div class="auth-wrap">
    <div class="auth-card">
      <div class="auth-logo">
        <span class="icon">📝</span>
        <h1>Create Account</h1>
        <p id="reg-role-label">Register as Student</p>
      </div>
      <label>Full Name</label>
      <input type="text" id="reg-name" placeholder="Your full name">
      <label>Username</label>
      <input type="text" id="reg-user" placeholder="Choose a username">
      <label>Password</label>
      <input type="password" id="reg-pass" placeholder="Choose a password">
      <div id="reg-msg" class="msg"></div>
      <button class="btn btn-primary" onclick="doRegister()">Register and Login</button>
      <button class="btn btn-outline" onclick="showPage('page-login')">Already have an account? Login</button>
      <div class="switch-link"><a onclick="showPage('page-role')">Back to Role Selection</a></div>
    </div>
  </div>
</div>

<!-- PAGE 4: MENU -->
<div id="page-menu" class="page">
  <nav class="navbar">
    <div class="nav-brand">🍽️ Canteen</div>
    <div class="nav-right">
      <div class="nav-user" id="nav-user-label"></div>
      <div class="nav-badge" onclick="showPage('page-cart')">🛒 Cart <span id="cart-count">0</span></div>
      <span class="nav-logout" onclick="doLogout()">Logout</span>
    </div>
  </nav>
  <div class="menu-wrap">
    <div class="menu-welcome">
      <h2 id="menu-greeting">Good morning! 👋</h2>
      <p>Fresh food, made with love. Order now!</p>
    </div>
    <div class="category-tabs" id="cat-tabs"></div>
    <div class="menu-grid"    id="menu-grid"></div>
  </div>
</div>

<!-- PAGE 5: CART -->
<div id="page-cart" class="page">
  <nav class="navbar">
    <div class="nav-brand" onclick="showPage('page-menu')" style="cursor:pointer">← Menu</div>
    <div class="nav-right">
      <div class="nav-user" id="nav-user-label2"></div>
      <span class="nav-logout" onclick="doLogout()">Logout</span>
    </div>
  </nav>
  <div class="cart-wrap">
    <h2>🛒 Your Cart</h2>
    <div id="cart-items"></div>
    <div id="cart-summary" style="display:none" class="cart-summary">
      <div class="summary-row"><span>Subtotal</span><span id="subtotal">0</span></div>
      <div class="summary-row"><span>GST (5%)</span><span id="gst">0</span></div>
      <div class="summary-row total"><span>Total</span><span class="total-val" id="grand-total">0</span></div>
      <button class="btn btn-primary" onclick="showPage('page-payment')" style="margin-top:16px">Proceed to Payment</button>
    </div>
  </div>
</div>

<!-- PAGE 6: PAYMENT -->
<div id="page-payment" class="page">
  <nav class="navbar">
    <div class="nav-brand" onclick="showPage('page-cart')" style="cursor:pointer">← Cart</div>
    <div class="nav-right">
      <span class="nav-logout" onclick="doLogout()">Logout</span>
    </div>
  </nav>
  <div class="pay-wrap">
    <h2>💳 Payment</h2>
    <div class="pay-total-bar">
      <div class="label">Amount to Pay</div>
      <div class="val" id="pay-amount">0</div>
    </div>
    <div class="pay-methods">
      <div class="pay-card selected" id="pm-online" onclick="selectPayment('online')">
        <span class="p-icon">📱</span>
        <div class="p-name">GPay / UPI</div>
        <div class="p-sub">Scan QR Code</div>
      </div>
      <div class="pay-card" id="pm-cash" onclick="selectPayment('cash')">
        <span class="p-icon">💵</span>
        <div class="p-name">Cash</div>
        <div class="p-sub">Pay at counter</div>
      </div>
    </div>
    <div id="online-section" class="qr-box">
      <h3>Scan to Pay via GPay / UPI</h3>
      <p>Open Google Pay, PhonePe, or any UPI app and scan</p>
      <div class="qr-img">📱</div>
      <div class="upi-id">UPI ID: <span>canteen@college.upi</span></div>
      <p style="font-size:12px;color:#aaa;margin-top:8px">After payment, click Confirm below</p>
    </div>
    <div id="cash-section" class="cash-box" style="display:none">
      <div class="c-icon">💵</div>
      <h3>Pay at the Counter</h3>
      <p>Go to the canteen counter and pay <strong id="cash-amount">0</strong> in cash.<br><br>Show this screen to canteen staff and collect your token.</p>
    </div>
    <button class="btn btn-primary" onclick="placeOrder()">Confirm Payment and Place Order</button>
  </div>
</div>

<!-- PAGE 7: SUCCESS -->
<div id="page-success" class="page">
  <div class="success-wrap">
    <div class="success-card">
      <div class="tick">✅</div>
      <h1>Order Placed!</h1>
      <p>Your order has been received by the canteen.<br>Please wait for your number to be called.</p>
      <div class="order-num" id="order-num">Order #0000</div>
      <p>🍽️ <strong>Take your food and enjoy your meal!</strong><br><br>Thank you for using College Canteen.</p>
      <button class="btn btn-primary" onclick="newOrder()">Order Again</button>
    </div>
  </div>
</div>

<script>
let selectedRole = null;
let currentUser  = null;
let cart         = [];
let payMethod    = 'online';
const MENU       = {{ menu | tojson }};

function showPage(id) {
  document.querySelectorAll('.page').forEach(p => p.classList.remove('active'));
  document.getElementById(id).classList.add('active');
  if (id==='page-menu')    renderMenu();
  if (id==='page-cart')    renderCart();
  if (id==='page-payment') renderPayment();
}

function selectRole(role) {
  selectedRole = role;
  document.querySelectorAll('.role-btn').forEach(b => b.classList.remove('selected'));
  document.getElementById('role-'+role).classList.add('selected');
  document.getElementById('role-msg').style.display='none';
}
function goToAuth() {
  if (!selectedRole) { document.getElementById('role-msg').style.display='block'; return; }
  document.getElementById('login-role-label').textContent = 'Login as '+cap(selectedRole);
  document.getElementById('reg-role-label').textContent   = 'Register as '+cap(selectedRole);
  showPage('page-login');
}
function cap(s) { return s.charAt(0).toUpperCase()+s.slice(1); }

async function doLogin() {
  const username = document.getElementById('login-user').value.trim();
  const password = document.getElementById('login-pass').value.trim();
  const msgEl    = document.getElementById('login-msg');
  if (!username||!password) { showMsg(msgEl,'error','Please fill all fields!'); return; }
  const res  = await fetch('/api/login',{ method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify({username,password,role:selectedRole}) });
  const data = await res.json();
  if (data.success) { currentUser=data.user; afterLogin(); }
  else              { showMsg(msgEl,'error',data.message); }
}

async function doRegister() {
  const name=document.getElementById('reg-name').value.trim();
  const username=document.getElementById('reg-user').value.trim();
  const password=document.getElementById('reg-pass').value.trim();
  const msgEl=document.getElementById('reg-msg');
  if (!name||!username||!password) { showMsg(msgEl,'error','Please fill all fields!'); return; }
  const res  = await fetch('/api/register',{ method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify({name,username,password,role:selectedRole}) });
  const data = await res.json();
  if (data.success) { currentUser=data.user; afterLogin(); }
  else              { showMsg(msgEl,'error',data.message); }
}

function afterLogin() {
  cart=[];
  const hour=new Date().getHours();
  const greet=hour<12?'Good morning':hour<17?'Good afternoon':'Good evening';
  document.getElementById('menu-greeting').textContent   = greet+', '+currentUser.name+'! 👋';
  document.getElementById('nav-user-label').textContent  = '👤 '+currentUser.name+' ('+cap(currentUser.role)+')';
  document.getElementById('nav-user-label2').textContent = '👤 '+currentUser.name;
  showPage('page-menu');
}
function doLogout() { currentUser=null; cart=[]; selectedRole=null; document.querySelectorAll('.role-btn').forEach(b=>b.classList.remove('selected')); showPage('page-role'); }
function showMsg(el,type,text) { el.className='msg '+type; el.textContent=text; el.style.display='block'; }

let activeCategory='All';
function renderMenu() {
  const cats=['All',...new Set(MENU.map(i=>i.category))];
  document.getElementById('cat-tabs').innerHTML=cats.map(c=>`<div class="cat-tab ${c===activeCategory?'active':''}" onclick="filterCat('${c}')">${c}</div>`).join('');
  renderMenuItems();
}
function filterCat(cat) { activeCategory=cat; document.querySelectorAll('.cat-tab').forEach(t=>t.classList.toggle('active',t.textContent===cat)); renderMenuItems(); }
function renderMenuItems() {
  const items=activeCategory==='All'?MENU:MENU.filter(i=>i.category===activeCategory);
  document.getElementById('menu-grid').innerHTML=items.map(item=>`
    <div class="menu-card">
      <span class="item-emoji">${item.emoji}</span>
      <div class="item-name">${item.name}</div>
      <div class="item-price">Rs.${item.price}</div>
      <button class="add-btn" onclick="addToCart(${item.id},this)">+ Add to Cart</button>
    </div>`).join('');
}
function addToCart(id,btn) {
  const item=MENU.find(i=>i.id===id); const existing=cart.find(i=>i.id===id);
  if (existing) existing.qty++; else cart.push({...item,qty:1});
  updateCartCount(); btn.textContent='Added!'; setTimeout(()=>{ btn.textContent='+ Add to Cart'; },1000);
}
function updateCartCount() { document.getElementById('cart-count').textContent=cart.reduce((s,i)=>s+i.qty,0); }

function renderCart() {
  const el=document.getElementById('cart-items');
  if (cart.length===0) {
    el.innerHTML=`<div class="empty-cart"><div class="e-icon">🛒</div><p>Your cart is empty!<br>Go to menu and add some items.</p><button class="btn btn-primary" onclick="showPage('page-menu')" style="width:auto;padding:12px 28px;margin-top:20px">Browse Menu</button></div>`;
    document.getElementById('cart-summary').style.display='none'; return;
  }
  el.innerHTML=cart.map(item=>`
    <div class="cart-item">
      <div class="ci-emoji">${item.emoji}</div>
      <div class="ci-info"><div class="ci-name">${item.name}</div><div class="ci-price">Rs.${item.price} each</div></div>
      <div class="qty-ctrl">
        <button class="qty-btn" onclick="changeQty(${item.id},-1)">-</button>
        <span class="qty-num">${item.qty}</span>
        <button class="qty-btn" onclick="changeQty(${item.id},+1)">+</button>
      </div>
      <span style="font-weight:700;min-width:60px;text-align:right">Rs.${item.price*item.qty}</span>
      <button class="del-btn" onclick="removeItem(${item.id})">X</button>
    </div>`).join('');
  const sub=cart.reduce((s,i)=>s+i.price*i.qty,0);
  const gst=Math.round(sub*0.05); const total=sub+gst;
  document.getElementById('subtotal').textContent='Rs.'+sub;
  document.getElementById('gst').textContent='Rs.'+gst;
  document.getElementById('grand-total').textContent='Rs.'+total;
  document.getElementById('cart-summary').style.display='block';
  updateCartCount();
}
function changeQty(id,delta) { const item=cart.find(i=>i.id===id); if(!item)return; item.qty+=delta; if(item.qty<=0) cart=cart.filter(i=>i.id!==id); renderCart(); }
function removeItem(id) { cart=cart.filter(i=>i.id!==id); renderCart(); }

function renderPayment() {
  const sub=cart.reduce((s,i)=>s+i.price*i.qty,0);
  const total=sub+Math.round(sub*0.05);
  document.getElementById('pay-amount').textContent='Rs.'+total;
  document.getElementById('cash-amount').textContent='Rs.'+total;
}
function selectPayment(method) {
  payMethod=method;
  document.getElementById('pm-online').classList.toggle('selected',method==='online');
  document.getElementById('pm-cash').classList.toggle('selected',method==='cash');
  document.getElementById('online-section').style.display=method==='online'?'block':'none';
  document.getElementById('cash-section').style.display=method==='cash'?'block':'none';
}

async function placeOrder() {
  const sub   = cart.reduce((s,i)=>s+i.price*i.qty,0);
  const gst   = Math.round(sub*0.05);
  const total = sub+gst;
  const items = cart.map(i=>i.name+' x'+i.qty).join(', ');
  const res   = await fetch('/api/place_order',{
    method:'POST', headers:{'Content-Type':'application/json'},
    body: JSON.stringify({ username:currentUser.username||currentUser.name, user_name:currentUser.name, role:currentUser.role, items, subtotal:sub, gst, total, payment_mode:payMethod })
  });
  const data = await res.json();
  document.getElementById('order-num').textContent = 'Order #' + (data.order_id || Math.floor(1000+Math.random()*9000));
  showPage('page-success');
}

function newOrder() { cart=[]; updateCartCount(); showPage('page-menu'); }
</script>
</body>
</html>
"""

# ══════════════════════════════════════════════════════════════════════════════
#  ADMIN HTML
# ══════════════════════════════════════════════════════════════════════════════
ADMIN_HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Admin Panel - College Canteen</title>
<link href="https://fonts.googleapis.com/css2?family=Poppins:wght@400;500;600;700;800&display=swap" rel="stylesheet">
<style>
  * { margin:0; padding:0; box-sizing:border-box; }
  body { font-family:'Poppins',sans-serif; background:#0f172a; color:#e2e8f0; min-height:100vh; }

  /* Login */
  .login-wrap { min-height:100vh; display:flex; align-items:center; justify-content:center; background:linear-gradient(135deg,#0f172a,#1e293b); padding:20px; }
  .login-card { background:#1e293b; border-radius:20px; padding:40px 36px; width:100%; max-width:400px; border:1px solid #334155; }
  .login-card .icon { font-size:48px; text-align:center; display:block; margin-bottom:8px; }
  .login-card h1 { text-align:center; font-size:22px; font-weight:800; margin-bottom:4px; }
  .login-card p  { text-align:center; color:#94a3b8; font-size:13px; margin-bottom:24px; }
  .a-label { display:block; font-size:13px; font-weight:600; color:#94a3b8; margin-bottom:6px; margin-top:16px; }
  .a-input {
    width:100%; padding:12px 16px; border:2px solid #334155; border-radius:10px;
    font-size:14px; font-family:'Poppins',sans-serif; outline:none; transition:border 0.2s;
    background:#0f172a; color:#e2e8f0;
  }
  .a-input:focus { border-color:#6366f1; }
  .a-btn { width:100%; padding:14px; border:none; border-radius:12px; font-size:16px; font-weight:700; font-family:'Poppins',sans-serif; cursor:pointer; margin-top:20px; background:linear-gradient(90deg,#6366f1,#8b5cf6); color:white; transition:all 0.2s; }
  .a-btn:hover { transform:translateY(-1px); box-shadow:0 6px 20px rgba(99,102,241,0.4); }
  .a-msg { padding:10px 14px; border-radius:8px; font-size:13px; margin-top:12px; text-align:center; display:none; background:#3f1a1a; color:#f87171; border:1px solid #7f1d1d; }

  /* Dashboard */
  .dash-wrap { display:none; }
  .dash-wrap.active { display:block; }

  .topbar {
    background:#1e293b; border-bottom:1px solid #334155;
    padding:0 24px; display:flex; align-items:center; justify-content:space-between;
    height:64px; position:sticky; top:0; z-index:100;
  }
  .topbar-brand { font-size:18px; font-weight:800; }
  .topbar-brand span { color:#6366f1; }
  .topbar-right { display:flex; align-items:center; gap:16px; }
  .topbar-user { font-size:13px; color:#94a3b8; }
  .topbar-logout { font-size:12px; color:#6366f1; cursor:pointer; text-decoration:underline; }
  .live-badge { background:#10b981; color:white; font-size:11px; font-weight:700; padding:4px 10px; border-radius:20px; }

  .dash-body { padding:24px; max-width:1200px; margin:0 auto; }

  /* Stats cards */
  .stats-grid { display:grid; grid-template-columns:repeat(auto-fill,minmax(200px,1fr)); gap:16px; margin-bottom:28px; }
  .stat-card { background:#1e293b; border-radius:16px; padding:20px; border:1px solid #334155; }
  .stat-card .s-label { font-size:12px; color:#94a3b8; font-weight:600; margin-bottom:8px; text-transform:uppercase; letter-spacing:0.5px; }
  .stat-card .s-value { font-size:28px; font-weight:800; }
  .stat-card .s-sub   { font-size:12px; color:#64748b; margin-top:4px; }
  .stat-card.green .s-value { color:#10b981; }
  .stat-card.blue  .s-value { color:#6366f1; }
  .stat-card.orange .s-value { color:#f59e0b; }
  .stat-card.red   .s-value { color:#ef4444; }

  /* Section */
  .section { background:#1e293b; border-radius:16px; border:1px solid #334155; margin-bottom:24px; overflow:hidden; }
  .section-head { padding:16px 20px; border-bottom:1px solid #334155; display:flex; align-items:center; justify-content:space-between; }
  .section-head h2 { font-size:16px; font-weight:700; }
  .refresh-btn { background:#334155; border:none; color:#94a3b8; font-size:12px; font-family:'Poppins',sans-serif; padding:6px 14px; border-radius:8px; cursor:pointer; transition:all 0.2s; font-weight:600; }
  .refresh-btn:hover { background:#475569; color:white; }

  /* Table */
  .table-wrap { overflow-x:auto; }
  table { width:100%; border-collapse:collapse; font-size:13px; }
  th { padding:12px 16px; text-align:left; font-weight:700; color:#64748b; text-transform:uppercase; font-size:11px; letter-spacing:0.5px; border-bottom:1px solid #334155; }
  td { padding:14px 16px; border-bottom:1px solid #1e293b; color:#cbd5e1; vertical-align:middle; }
  tr:hover td { background:#0f172a; }
  tr:last-child td { border-bottom:none; }

  /* Status badges */
  .status-badge { padding:4px 12px; border-radius:20px; font-size:11px; font-weight:700; text-transform:uppercase; }
  .status-Confirmed  { background:#1e3a5f; color:#60a5fa; }
  .status-Processing { background:#3b2a00; color:#f59e0b; }
  .status-Served     { background:#052e16; color:#10b981; }
  .status-Cancelled  { background:#3f1a1a; color:#f87171; }

  /* Status dropdown */
  .status-select {
    background:#0f172a; border:1px solid #334155; color:#e2e8f0;
    font-family:'Poppins',sans-serif; font-size:12px; padding:6px 10px;
    border-radius:8px; cursor:pointer; outline:none;
  }
  .status-select:focus { border-color:#6366f1; }

  /* Payment badge */
  .pay-badge { padding:3px 10px; border-radius:20px; font-size:11px; font-weight:600; }
  .pay-online { background:#1e3a5f; color:#93c5fd; }
  .pay-cash   { background:#14532d; color:#86efac; }

  /* Sales chart bars */
  .sales-grid { display:grid; grid-template-columns:repeat(auto-fill,minmax(120px,1fr)); gap:12px; padding:20px; }
  .sales-bar-wrap { text-align:center; }
  .sales-bar-outer { height:100px; background:#0f172a; border-radius:8px; display:flex; align-items:flex-end; overflow:hidden; margin-bottom:8px; }
  .sales-bar-inner { background:linear-gradient(180deg,#6366f1,#8b5cf6); width:100%; border-radius:8px 8px 0 0; transition:height 0.5s ease; min-height:4px; }
  .sales-label { font-size:11px; color:#64748b; font-weight:600; }
  .sales-val   { font-size:13px; color:#e2e8f0; font-weight:700; }

  .empty-state { text-align:center; padding:40px; color:#475569; }
  .empty-state .em-icon { font-size:48px; margin-bottom:12px; }

  .toast { position:fixed; bottom:24px; right:24px; background:#10b981; color:white; padding:12px 20px; border-radius:12px; font-weight:600; font-size:14px; display:none; z-index:999; box-shadow:0 4px 20px rgba(16,185,129,0.4); }
</style>
</head>
<body>

<!-- ADMIN LOGIN -->
<div id="admin-login">
  <div class="login-wrap">
    <div class="login-card">
      <span class="icon">🔐</span>
      <h1>Admin Panel</h1>
      <p>College Canteen Management</p>
      <div class="a-label">Username</div>
      <input class="a-input" type="text" id="a-user" placeholder="Enter admin username">
      <div class="a-label">Password</div>
      <input class="a-input" type="password" id="a-pass" placeholder="Enter admin password">
      <div id="a-msg" class="a-msg"></div>
      <button class="a-btn" onclick="adminLogin()">Login to Admin Panel</button>
    </div>
  </div>
</div>

<!-- ADMIN DASHBOARD -->
<div id="admin-dash" class="dash-wrap">
  <div class="topbar">
    <div class="topbar-brand">🍽️ Canteen <span>Admin</span></div>
    <div class="topbar-right">
      <span class="live-badge">● LIVE</span>
      <span class="topbar-user">Admin Panel</span>
      <span class="topbar-logout" onclick="adminLogout()">Logout</span>
    </div>
  </div>

  <div class="dash-body">

    <!-- Stats -->
    <div class="stats-grid" id="stats-grid">
      <div class="stat-card blue">
        <div class="s-label">Total Orders Today</div>
        <div class="s-value" id="stat-total">-</div>
        <div class="s-sub">all statuses</div>
      </div>
      <div class="stat-card green">
        <div class="s-label">Total Sales Today</div>
        <div class="s-value" id="stat-sales">-</div>
        <div class="s-sub">Rs. collected</div>
      </div>
      <div class="stat-card orange">
        <div class="s-label">Processing</div>
        <div class="s-value" id="stat-processing">-</div>
        <div class="s-sub">being prepared</div>
      </div>
      <div class="stat-card green">
        <div class="s-label">Served</div>
        <div class="s-value" id="stat-served">-</div>
        <div class="s-sub">completed</div>
      </div>
      <div class="stat-card red">
        <div class="s-label">Cancelled</div>
        <div class="s-value" id="stat-cancelled">-</div>
        <div class="s-sub">today</div>
      </div>
    </div>

    <!-- Daily Sales Overview (bar chart) -->
    <div class="section">
      <div class="section-head">
        <h2>📊 Daily Sales Overview (Last 7 Days)</h2>
        <button class="refresh-btn" onclick="loadSales()">Refresh</button>
      </div>
      <div class="sales-grid" id="sales-chart">
        <div class="empty-state"><div class="em-icon">📊</div><p>Loading...</p></div>
      </div>
    </div>

    <!-- Order Management -->
    <div class="section">
      <div class="section-head">
        <h2>📋 All Orders — Today</h2>
        <button class="refresh-btn" onclick="loadOrders()">Refresh</button>
      </div>
      <div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th>Order ID</th>
              <th>Customer</th>
              <th>Role</th>
              <th>Items</th>
              <th>Total</th>
              <th>Payment</th>
              <th>Time</th>
              <th>Status</th>
              <th>Update</th>
            </tr>
          </thead>
          <tbody id="orders-body">
            <tr><td colspan="9" style="text-align:center;padding:30px;color:#475569">Loading orders...</td></tr>
          </tbody>
        </table>
      </div>
    </div>

    <!-- Full Order History -->
    <div class="section">
      <div class="section-head">
        <h2>🗂️ Full Order History</h2>
        <button class="refresh-btn" onclick="loadHistory()">Refresh</button>
      </div>
      <div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th>Order ID</th>
              <th>Customer</th>
              <th>Items</th>
              <th>Total</th>
              <th>Payment</th>
              <th>Date & Time</th>
              <th>Status</th>
            </tr>
          </thead>
          <tbody id="history-body">
            <tr><td colspan="7" style="text-align:center;padding:30px;color:#475569">Loading history...</td></tr>
          </tbody>
        </table>
      </div>
    </div>

  </div>
</div>

<!-- Toast notification -->
<div class="toast" id="toast">Status updated!</div>

<script>
const ADMIN_USER = 'admin';
const ADMIN_PASS = 'admin123';

function adminLogin() {
  const u = document.getElementById('a-user').value.trim();
  const p = document.getElementById('a-pass').value.trim();
  const m = document.getElementById('a-msg');
  if (!u||!p) { m.textContent='Please enter username and password!'; m.style.display='block'; return; }
  if (u===ADMIN_USER && p===ADMIN_PASS) {
    document.getElementById('admin-login').style.display='none';
    document.getElementById('admin-dash').classList.add('active');
    loadAll();
  } else {
    m.textContent='Wrong username or password!';
    m.style.display='block';
  }
}

function adminLogout() {
  document.getElementById('admin-login').style.display='flex';
  document.getElementById('admin-dash').classList.remove('active');
  document.getElementById('a-user').value='';
  document.getElementById('a-pass').value='';
  document.getElementById('a-msg').style.display='none';
}

function loadAll() { loadStats(); loadOrders(); loadHistory(); loadSales(); }

// ── Load Stats ────────────────────────────────────────────────────────────────
async function loadStats() {
  const res  = await fetch('/api/admin/stats');
  const data = await res.json();
  document.getElementById('stat-total').textContent      = data.total      || 0;
  document.getElementById('stat-sales').textContent      = 'Rs.'+(data.sales||0);
  document.getElementById('stat-processing').textContent = data.processing  || 0;
  document.getElementById('stat-served').textContent     = data.served      || 0;
  document.getElementById('stat-cancelled').textContent  = data.cancelled   || 0;
}

// ── Load Today Orders ─────────────────────────────────────────────────────────
async function loadOrders() {
  const res  = await fetch('/api/admin/orders_today');
  const data = await res.json();
  const tbody = document.getElementById('orders-body');
  if (data.orders.length===0) {
    tbody.innerHTML=`<tr><td colspan="9"><div class="empty-state"><div class="em-icon">🛒</div><p>No orders today yet</p></div></td></tr>`;
    return;
  }
  tbody.innerHTML = data.orders.map(o => `
    <tr>
      <td><strong>#${o.id}</strong></td>
      <td>${o.user_name}</td>
      <td><span style="color:#94a3b8;font-size:12px">${o.role}</span></td>
      <td style="max-width:220px;font-size:12px;color:#94a3b8">${o.items}</td>
      <td><strong style="color:#10b981">Rs.${o.total}</strong></td>
      <td><span class="pay-badge ${o.payment_mode==='online'?'pay-online':'pay-cash'}">${o.payment_mode==='online'?'GPay':'Cash'}</span></td>
      <td style="font-size:12px;color:#64748b">${o.order_time}</td>
      <td><span class="status-badge status-${o.status}">${o.status}</span></td>
      <td>
        <select class="status-select" onchange="updateStatus(${o.id}, this.value)">
          <option value="Confirmed"  ${o.status==='Confirmed' ?'selected':''}>Confirmed</option>
          <option value="Processing" ${o.status==='Processing'?'selected':''}>Processing</option>
          <option value="Served"     ${o.status==='Served'    ?'selected':''}>Served</option>
          <option value="Cancelled"  ${o.status==='Cancelled' ?'selected':''}>Cancelled</option>
        </select>
      </td>
    </tr>
  `).join('');
}

// ── Load Full History ─────────────────────────────────────────────────────────
async function loadHistory() {
  const res  = await fetch('/api/admin/history');
  const data = await res.json();
  const tbody = document.getElementById('history-body');
  if (data.orders.length===0) {
    tbody.innerHTML=`<tr><td colspan="7"><div class="empty-state"><div class="em-icon">🗂️</div><p>No order history found</p></div></td></tr>`;
    return;
  }
  tbody.innerHTML = data.orders.map(o => `
    <tr>
      <td><strong>#${o.id}</strong></td>
      <td>${o.user_name}</td>
      <td style="max-width:220px;font-size:12px;color:#94a3b8">${o.items}</td>
      <td><strong style="color:#10b981">Rs.${o.total}</strong></td>
      <td><span class="pay-badge ${o.payment_mode==='online'?'pay-online':'pay-cash'}">${o.payment_mode==='online'?'GPay':'Cash'}</span></td>
      <td style="font-size:12px;color:#64748b">${o.order_time}</td>
      <td><span class="status-badge status-${o.status}">${o.status}</span></td>
    </tr>
  `).join('');
}

// ── Load Sales Chart ──────────────────────────────────────────────────────────
async function loadSales() {
  const res  = await fetch('/api/admin/daily_sales');
  const data = await res.json();
  const el   = document.getElementById('sales-chart');
  if (!data.sales||data.sales.length===0) {
    el.innerHTML=`<div class="empty-state"><div class="em-icon">📊</div><p>No sales data yet</p></div>`;
    return;
  }
  const maxVal = Math.max(...data.sales.map(s=>s.total),1);
  el.innerHTML = data.sales.map(s => {
    const pct = Math.round((s.total/maxVal)*100);
    return `
      <div class="sales-bar-wrap">
        <div class="sales-bar-outer">
          <div class="sales-bar-inner" style="height:${pct}%"></div>
        </div>
        <div class="sales-label">${s.day}</div>
        <div class="sales-val">Rs.${s.total}</div>
        <div class="sales-label" style="margin-top:2px">${s.orders} orders</div>
      </div>`;
  }).join('');
}

// ── Update Order Status ───────────────────────────────────────────────────────
async function updateStatus(orderId, newStatus) {
  const res  = await fetch('/api/admin/update_status',{
    method:'POST', headers:{'Content-Type':'application/json'},
    body: JSON.stringify({ order_id: orderId, status: newStatus })
  });
  const data = await res.json();
  if (data.success) {
    showToast('Order #'+orderId+' marked as '+newStatus);
    loadStats();
    loadOrders();
  }
}

function showToast(msg) {
  const t = document.getElementById('toast');
  t.textContent = msg;
  t.style.display = 'block';
  setTimeout(() => { t.style.display='none'; }, 3000);
}

// Allow Enter key on login
document.addEventListener('keydown', function(e) {
  if (e.key==='Enter' && document.getElementById('admin-login').style.display!=='none') adminLogin();
});
</script>
</body>
</html>
"""

# ══════════════════════════════════════════════════════════════════════════════
#  FLASK ROUTES
# ══════════════════════════════════════════════════════════════════════════════

@app.route("/")
def index():
    return render_template_string(HTML, menu=MENU)

@app.route("/admin")
def admin():
    return render_template_string(ADMIN_HTML)

# ── Register ──────────────────────────────────────────────────────────────────
@app.route("/api/register", methods=["POST"])
def register():
    data     = request.json
    name     = data.get("name","").strip()
    username = data.get("username","").strip().lower()
    password = data.get("password","").strip()
    role     = data.get("role","student")
    if not name or not username or not password:
        return jsonify({"success":False,"message":"All fields are required!"})
    try:
        conn = get_connection(); cur = conn.cursor()
        cur.execute("SELECT id FROM users WHERE username=%s",(username,))
        if cur.fetchone():
            cur.close(); conn.close()
            return jsonify({"success":False,"message":"Username already taken. Try another!"})
        cur.execute("INSERT INTO users(name,username,password,role) VALUES(%s,%s,%s,%s)",(name,username,password,role))
        conn.commit(); cur.close(); conn.close()
        return jsonify({"success":True,"user":{"name":name,"username":username,"role":role}})
    except Exception as e:
        return jsonify({"success":False,"message":"Database error: "+str(e)})

# ── Login ─────────────────────────────────────────────────────────────────────
@app.route("/api/login", methods=["POST"])
def login():
    data     = request.json
    username = data.get("username","").strip().lower()
    password = data.get("password","").strip()
    role     = data.get("role","student")
    try:
        conn = get_connection(); cur = conn.cursor()
        cur.execute("SELECT name,password,role FROM users WHERE username=%s",(username,))
        user = cur.fetchone(); cur.close(); conn.close()
        if not user:
            return jsonify({"success":False,"message":"User not found! Please register first."})
        db_name, db_pass, db_role = user
        if db_pass != password:
            return jsonify({"success":False,"message":"Wrong password! Please try again."})
        if db_role != role:
            return jsonify({"success":False,"message":"This account is registered as '"+db_role+"'. Please select the correct role."})
        return jsonify({"success":True,"user":{"name":db_name,"username":username,"role":db_role}})
    except Exception as e:
        return jsonify({"success":False,"message":"Database error: "+str(e)})

# ── Place Order ───────────────────────────────────────────────────────────────
@app.route("/api/place_order", methods=["POST"])
def place_order():
    data = request.json
    try:
        conn = get_connection(); cur = conn.cursor()
        cur.execute("""
            INSERT INTO orders(username,user_name,role,items,subtotal,gst,total,payment_mode,status)
            VALUES(%s,%s,%s,%s,%s,%s,%s,%s,'Confirmed') RETURNING id
        """,(
            data.get("username","guest"),
            data.get("user_name","Guest"),
            data.get("role","student"),
            data.get("items",""),
            data.get("subtotal",0),
            data.get("gst",0),
            data.get("total",0),
            data.get("payment_mode","cash")
        ))
        order_id = cur.fetchone()[0]
        conn.commit(); cur.close(); conn.close()
        return jsonify({"success":True,"order_id":order_id})
    except Exception as e:
        return jsonify({"success":False,"message":str(e)})

# ── Admin: Stats ──────────────────────────────────────────────────────────────
@app.route("/api/admin/stats")
def admin_stats():
    try:
        conn = get_connection(); cur = conn.cursor()
        cur.execute("SELECT COUNT(*), COALESCE(SUM(total),0) FROM orders WHERE order_time::date = CURRENT_DATE")
        total, sales = cur.fetchone()
        cur.execute("SELECT COUNT(*) FROM orders WHERE status='Processing' AND order_time::date=CURRENT_DATE")
        processing = cur.fetchone()[0]
        cur.execute("SELECT COUNT(*) FROM orders WHERE status='Served' AND order_time::date=CURRENT_DATE")
        served = cur.fetchone()[0]
        cur.execute("SELECT COUNT(*) FROM orders WHERE status='Cancelled' AND order_time::date=CURRENT_DATE")
        cancelled = cur.fetchone()[0]
        cur.close(); conn.close()
        return jsonify({"total":total,"sales":int(sales),"processing":processing,"served":served,"cancelled":cancelled})
    except Exception as e:
        return jsonify({"total":0,"sales":0,"processing":0,"served":0,"cancelled":0})

# ── Admin: Today Orders ───────────────────────────────────────────────────────
@app.route("/api/admin/orders_today")
def admin_orders_today():
    try:
        conn = get_connection(); cur = conn.cursor()
        cur.execute("""
            SELECT id,user_name,role,items,subtotal,gst,total,payment_mode,status,
                   TO_CHAR(order_time,'HH12:MI AM') as order_time
            FROM orders WHERE order_time::date=CURRENT_DATE ORDER BY id DESC
        """)
        rows = cur.fetchall(); cur.close(); conn.close()
        orders = [{"id":r[0],"user_name":r[1],"role":r[2],"items":r[3],"subtotal":r[4],"gst":r[5],"total":r[6],"payment_mode":r[7],"status":r[8],"order_time":r[9]} for r in rows]
        return jsonify({"orders":orders})
    except Exception as e:
        return jsonify({"orders":[]})

# ── Admin: Full History ───────────────────────────────────────────────────────
@app.route("/api/admin/history")
def admin_history():
    try:
        conn = get_connection(); cur = conn.cursor()
        cur.execute("""
            SELECT id,user_name,items,total,payment_mode,status,
                   TO_CHAR(order_time,'DD Mon YYYY HH12:MI AM') as order_time
            FROM orders ORDER BY id DESC LIMIT 100
        """)
        rows = cur.fetchall(); cur.close(); conn.close()
        orders = [{"id":r[0],"user_name":r[1],"items":r[2],"total":r[3],"payment_mode":r[4],"status":r[5],"order_time":r[6]} for r in rows]
        return jsonify({"orders":orders})
    except Exception as e:
        return jsonify({"orders":[]})

# ── Admin: Daily Sales (last 7 days) ─────────────────────────────────────────
@app.route("/api/admin/daily_sales")
def admin_daily_sales():
    try:
        conn = get_connection(); cur = conn.cursor()
        cur.execute("""
            SELECT TO_CHAR(order_time::date,'DD Mon') as day,
                   COUNT(*) as orders,
                   COALESCE(SUM(total),0) as total
            FROM orders
            WHERE order_time >= CURRENT_DATE - INTERVAL '6 days'
            GROUP BY order_time::date, TO_CHAR(order_time::date,'DD Mon')
            ORDER BY order_time::date ASC
        """)
        rows = cur.fetchall(); cur.close(); conn.close()
        sales = [{"day":r[0],"orders":r[1],"total":int(r[2])} for r in rows]
        return jsonify({"sales":sales})
    except Exception as e:
        return jsonify({"sales":[]})

# ── Admin: Update Order Status ────────────────────────────────────────────────
@app.route("/api/admin/update_status", methods=["POST"])
def update_status():
    data     = request.json
    order_id = data.get("order_id")
    status   = data.get("status")
    allowed  = ["Confirmed","Processing","Served","Cancelled"]
    if status not in allowed:
        return jsonify({"success":False,"message":"Invalid status"})
    try:
        conn = get_connection(); cur = conn.cursor()
        cur.execute("UPDATE orders SET status=%s WHERE id=%s",(status,order_id))
        conn.commit(); cur.close(); conn.close()
        return jsonify({"success":True})
    except Exception as e:
        return jsonify({"success":False,"message":str(e)})

# ══════════════════════════════════════════════════════════════════════════════
if __name__ == "__main__":
    init_db()
    print("="*55)
    print("  College Canteen Management System")
    print("  Student App  -> http://localhost:5000")
    print("  Admin Panel  -> http://localhost:5000/admin")
    print("  Admin Login  -> username: admin | password: admin123")
    print("="*55)
    app.run(debug=True)
