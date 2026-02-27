from flask import Flask, render_template, request, jsonify, session, redirect
from PIL import Image, ImageDraw, ImageFont
import os
from datetime import datetime
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps

app = Flask(__name__)
app.secret_key = "super-secret-key"

# ================= DATABASE =================
def get_db():
    conn = sqlite3.connect("users.db")
    conn.row_factory = sqlite3.Row
    return conn

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if "user_id" not in session:
            return redirect("/login")
        return f(*args, **kwargs)
    return decorated_function

# ================= IMAGE FOLDER =================
UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), 'static', 'images', 'products')
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# ================= PRODUCTS =================
PRODUCTS = [
    # ===== เมาส์ =====
    {'id': 1, 'name': 'Grand Turismo', 'price': 1199, 'category': 'แผ่นเกมส์', 'description': 'PS5 : Gran Turismo 7 '},
    {'id': 2, 'name': 'Horizon Zero Dawn Remastered', 'price': 1299, 'category': 'แผ่นเกมส์', 'description': ' PS5 : Horizon Zero Dawn Remastered'},
    {'id': 3, 'name': 'GHOST OF YOTEI', 'price': 2199, 'category': 'แผ่นเกมส์', 'description': 'PS5 : GHOST OF YOTEI - STANDARD EDITION'},
    {'id': 4, 'name': 'The Last of Us Part II Remastered', 'price': 2390, 'category': 'แผ่นเกมส์', 'description': ' PS5 : The Last of Us Part II Remastered (Multi-Language)'},
    
    # ===== เครื่องเกมส์ =====
    {'id': 5, 'name': ' PlayStation 5 Slim Digital Edition', 'price': 13890, 'category': 'เครื่องเกมส์', 'description': '(NEW) PlayStation 5 Slim Digital Edition (TH) รุ่นดิจิทัลเวอร์ชั่นไทย'},
    {'id': 6, 'name': 'PlayStation®5 PRO', 'price': 27890, 'category': 'เครื่องเกมส์', 'description': 'PlayStation®5 PRO – พลังโปร กราฟิกขั้นเทพ ยกระดับทุกเกม'},
    {'id': 7, 'name': 'PS5 Sony PlayStation 5 Console Optical Disc Drive Edition and Digital Edition', 'price': 19900, 'category': 'เครื่องเกมส์', 'description': 'เครื่องเกม PS5 Sony PlayStation 5 Console Optical Disc Drive Edition and Digital Edition ประกัน1ปี'},
    {'id': 8, 'name': ' PlayStation Portal Remote Player for PS5', 'price': 7890, 'category': 'เครื่องเกมส์', 'description': 'PlayStation : PlayStation Portal Remote Player for PS5 * ประกันศูนย์ Sony ไทย 1 ปี'},

    # ===== จอยเกมส์ =====
    {'id': 9, 'name': 'PS5 : DualSense Wireless Controller - ASTRO BOT Limited Edition', 'price': 4290, 'category': 'จอยเกมส์', 'description': 'PS5 : DualSense Wireless Controller - ASTRO BOT Limited Edition รุ่นLimited'},
    {'id': 10, 'name': 'PS5 : DualSense Wireless Controller - Chroma Teal', 'price': 2590, 'category': 'จอยส์เกม', 'description': 'PS5 : DualSense Wireless Controller - Chroma Teal (TH)'},
    {'id': 11, 'name': 'PS5 DualSense Wireless Controller - God of War Ragnarök', 'price': 2990, 'category': 'จอยเกมส์', 'description': 'จอยลิมิเต็ด PS5 ลาย God of War Ragnarök'},
    {'id': 12, 'name': ' PS5 DualSense Wireless Controller - Fortnite Limited Edition', 'price': 4290, 'category': 'จอยเกมส์', 'description': ' PS5 DualSense Wireless Controller - Fortnite Limited Edition [PlayStation5] [มือ1] '},

    # ===== แท่นชาร์จจอย =====
    {'id': 13, 'name': 'Sony Dualsense Charging Station แท่นชาร์จจอย PS5 ', 'price': 999, 'category': 'แท่นชาร์จจอย', 'description': 'Sony Dualsense Charging Station แท่นชาร์จจอย PS5 (ประกันศูนย์ไทย 1ปี) - จอยเกม สำหรับ PC & Notebook ของแท้ 100%'},
    {'id': 14, 'name': ' Razer Quick Charging Stand for PS5 Charger', 'price': 1990, 'category': 'แท่นชาร์จจอย', 'description': 'แท่นชาร์จ Razer Quick Charging Stand for PS5 Charger'},
    {'id': 15, 'name': 'GameSir DSP503 PS5 Controller Charging Station', 'price': 990, 'category': 'แท่นชาร์จจอย', 'description': 'แท่นชาร์จจอยสติ๊ก GameSir DSP503 PS5 Controller Charging Station'},


]

CATEGORIES = [
    'ทั้งหมด',
    'เเผ่นเกมส์',
    'เครื่องเกมส์',
    'จอยส์เกม',
    'แท่นชาร์จจอย'
    
]

# ================= IMAGE GENERATOR =================
def generate_product_images():
    colors = ['#FF6B6B', '#4ECDC4', '#45B7D1', '#FFA07A', '#98D8C8', '#F7DC6F']
    for idx, product in enumerate(PRODUCTS):
        image_path = os.path.join(UPLOAD_FOLDER, f'product_{product["id"]}.png')
        if not os.path.exists(image_path):
            img = Image.new('RGB', (400, 400), color=colors[idx % len(colors)])
            draw = ImageDraw.Draw(img)

            try:
                font = ImageFont.truetype("arial.ttf", 28)
                price_font = ImageFont.truetype("arial.ttf", 24)
            except:
                font = ImageFont.load_default()
                price_font = ImageFont.load_default()

            text = product['name']
            price_text = f"฿{product['price']:,}"

            bbox = draw.textbbox((0, 0), text, font=font)
            text_x = (400 - (bbox[2] - bbox[0])) // 2

            pbbox = draw.textbbox((0, 0), price_text, font=price_font)
            price_x = (400 - (pbbox[2] - pbbox[0])) // 2

            draw.text((text_x, 140), text, fill='white', font=font)
            draw.text((price_x, 240), price_text, fill='#FFD700', font=price_font)

            img.save(image_path)

# ================= AUTH =================
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")

        if not username or not password:
            return "กรอกข้อมูลไม่ครบ"

        hash_pw = generate_password_hash(password)

        try:
            db = get_db()
            db.execute(
                "INSERT INTO users (username, password) VALUES (?, ?)",
                (username, hash_pw)
            )
            db.commit()
            db.close()
        except:
            return "username ซ้ำ"

        return redirect("/login")

    return render_template("register.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")

        db = get_db()
        user = db.execute(
            "SELECT * FROM users WHERE username = ?",
            (username,)
        ).fetchone()
        db.close()

        if user is None or not check_password_hash(user["password"], password):
            return "username หรือ password ไม่ถูกต้อง"

        session["user_id"] = user["id"]
        session["username"] = user["username"]

        return redirect("/")

    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")

# ================= STORE =================
@app.route('/')
def index():
    category = request.args.get('category', 'ทั้งหมด')
    filtered_products = PRODUCTS if category == 'ทั้งหมด' else [
        p for p in PRODUCTS if p['category'] == category
    ]
    cart_count = len(session.get('cart', []))
    return render_template(
        'index.html',
        products=filtered_products,
        categories=CATEGORIES,
        current_category=category,
        cart_count=cart_count
    )

@app.route('/api/cart/add', methods=['POST'])
def add_to_cart():
    data = request.json
    product_id = data.get('product_id')
    quantity = data.get('quantity', 1)

    if 'cart' not in session:
        session['cart'] = []

    cart = session['cart']
    existing_item = next((item for item in cart if item['product_id'] == product_id), None)

    if existing_item:
        existing_item['quantity'] += quantity
    else:
        cart.append({'product_id': product_id, 'quantity': quantity})

    session.modified = True
    return jsonify(success=True, cart_count=len(cart))

@app.route('/api/cart/remove', methods=['POST'])
def remove_from_cart():
    data = request.json
    product_id = data.get('product_id')

    if 'cart' in session:
        session['cart'] = [
            item for item in session['cart']
            if item['product_id'] != product_id
        ]
        session.modified = True

    return jsonify(success=True)

@app.route('/api/cart/update', methods=['POST'])
def update_cart():
    data = request.json
    product_id = data.get('product_id')
    quantity = data.get('quantity')

    if 'cart' in session:
        item = next((item for item in session['cart'] if item['product_id'] == product_id), None)
        if item:
            if quantity <= 0:
                session['cart'] = [
                    i for i in session['cart']
                    if i['product_id'] != product_id
                ]
            else:
                item['quantity'] = quantity
            session.modified = True

    return jsonify(success=True)

@app.route('/cart')
def cart():
    cart = session.get('cart', [])
    cart_items = []

    for item in cart:
        product = next((p for p in PRODUCTS if p['id'] == item['product_id']), None)
        if product:
            cart_items.append({
                **product,
                'quantity': item['quantity'],
                'total': product['price'] * item['quantity']
            })

    subtotal = sum(item['total'] for item in cart_items)
    shipping = 50 if subtotal > 0 else 0
    total = subtotal + shipping

    return render_template(
        'cart.html',
        cart_items=cart_items,
        subtotal=subtotal,
        shipping=shipping,
        total=total
    )

@app.route('/checkout')
@login_required
def checkout():
    cart = session.get('cart', [])
    cart_items = []

    for item in cart:
        product = next((p for p in PRODUCTS if p['id'] == item['product_id']), None)
        if product:
            cart_items.append({
                **product,
                'quantity': item['quantity'],
                'total': product['price'] * item['quantity']
            })

    subtotal = sum(item['total'] for item in cart_items)
    shipping = 50 if subtotal > 0 else 0
    total = subtotal + shipping

    return render_template(
        'checkout.html',
        cart_items=cart_items,
        subtotal=subtotal,
        shipping=shipping,
        total=total
    )

@app.route('/api/order/place', methods=['POST'])
@login_required
def place_order():
    order_data = {
        'order_id': f"ORD-{datetime.now().strftime('%Y%m%d%H%M%S')}",
        'cart': session.get('cart', []),
        'created_at': datetime.now().isoformat()
    }

    session['cart'] = []
    session.modified = True

    return jsonify(success=True, order_id=order_data['order_id'])

@app.route('/success/<order_id>')
def order_success(order_id):
    return render_template('success.html', order_id=order_id)

# ================= RUN =================
if __name__ == '__main__':
    generate_product_images()
    app.run(debug=True, host='localhost', port=5000)