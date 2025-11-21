import io
import os
import re
import uuid
import pathlib
import hashlib
from functools import wraps
from datetime import datetime, timedelta
from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify, send_file
from flask_mysqldb import MySQL
import MySQLdb.cursors
from werkzeug.utils import secure_filename
import requests
from google.oauth2 import id_token
from google.auth.transport import requests as google_requests
from google_auth_oauthlib.flow import Flow
from flask_mail import Mail, Message
from itsdangerous import URLSafeTimedSerializer
from PIL import Image
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_RIGHT
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.platypus import Image as RLImage


app = Flask(__name__) 
app.secret_key = 'EL_RINCON_DE_DON_BIRRIA'

#...............................................................
app.config['MYSQL_HOST'] = 'localhost'
app.config['MYSQL_USER'] = 'root'
app.config['MYSQL_PASSWORD'] = ''
app.config['MYSQL_DB'] = 'donbirriadb'
mysql = MySQL(app) 


#...............................................................

app.config['RECAPTCHA_SITE_KEY'] = '6LemYwgsAAAAAFJ_UQyEongRYAh9EWDpNOro49Rn'
app.config['RECAPTCHA_SECRET_KEY'] = '6LemYwgsAAAAABZzjklUqdO-DBJjXCAbIHnyHUSQ'

app.config['MAIL_SERVER'] = 'smtp.gmail.com'
app.config['MAIL_PORT'] = 587
app.config['MAIL_USE_TLS'] = True
app.config['MAIL_USERNAME'] = 'alejandrohernandez133418@gmail.com'
app.config['MAIL_PASSWORD'] = 'qekx pbjh lhxc bagg'
app.config['MAIL_DEFAULT_SENDER'] = ('Don Birria Restaurant', 'alejandrohernandez133418@gmail.com')

mail = Mail(app)


GOOGLE_CLIENT_ID = "614123084481-tq4di6b5gheeu4ohkukv9drsq3rsit83.apps.googleusercontent.com"
GOOGLE_CLIENT_SECRET = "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"

#...............................................................


app.config['PAYPAL_CLIENT_ID'] = 'ASg_OthhNBOUcsyK3UG2Bgk7Aw-UadP2EQTXHBhbkByo6hBkaYdaO_5fG63K1YClRmL74xTAOp8m-TlS'
app.config['PAYPAL_CLIENT_SECRET'] = 'EK759R4P4fhH9EvFLjm8Hr3p85-GZCjrb8sOgT6EKp2gjtpXH2unhywHNjk4pWs7ndgy-8NoIu8PPLlw'
app.config['PAYPAL_API_BASE_URL'] = 'https://api-m.sandbox.paypal.com' 

#...............................................................

os.environ["OAUTHLIB_INSECURE_TRANSPORT"] = "1"

#...............................................................

serializer = URLSafeTimedSerializer(app.secret_key)


#...............................................................

client_secrets_config = {
    "web": {
        "client_id": GOOGLE_CLIENT_ID,
        "client_secret": GOOGLE_CLIENT_SECRET,
        "auth_uri": "https://accounts.google.com/o/oauth2/auth",
        "token_uri": "https://oauth2.googleapis.com/token",
        "redirect_uris": ["http://localhost:5000/callback"]
    }
}

#...............................................................

UPLOAD_FOLDER = 'static/uploads/platillos'
MAX_IMAGE_SIZE_BYTES = 5 * 1024 * 1024  
ALLOWED_EXTENSIONS = {'jpg', 'jpeg', 'png', 'gif'}
ALLOWED_IMAGE_IMGHDR = {'jpeg', 'png', 'gif'}  
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

def allowed_file_extension(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

#...............................................................

def detect_image_type(file_storage):
    try:
        file_bytes = file_storage.read()  
        file_storage.seek(0) 
        img = Image.open(io.BytesIO(file_bytes))
        return img.format.lower() 
    except:
        return None
    

#...............................................................

def save_image_secure(file_storage, folder='platillos'):
    if file_storage.filename == '':
        raise Exception("No selected file.")

    if not allowed_file_extension(file_storage.filename):
        raise Exception("Invalid image extension. Allowed: jpg, jpeg, png, gif.")

    try:
        pos = file_storage.stream.tell()
        file_storage.stream.seek(0, os.SEEK_END)
        size = file_storage.stream.tell()
        file_storage.stream.seek(pos)
    except Exception:
        size = getattr(file_storage, 'content_length', None)

    if size is not None and size > MAX_IMAGE_SIZE_BYTES:
        raise Exception("File too large (max 5 MB).")

    img_type = detect_image_type(file_storage)
    if img_type not in ALLOWED_IMAGE_IMGHDR:
        raise Exception("Uploaded file is not a valid image.")

    ext = file_storage.filename.rsplit('.', 1)[1].lower()
    new_name = f"{uuid.uuid4().hex}.{ext}"

    upload_path = os.path.join(app.root_path, 'static', 'uploads', folder)
    os.makedirs(upload_path, exist_ok=True)

    save_path = os.path.join(upload_path, new_name)
    file_storage.save(save_path)

    return f"uploads/{folder}/{new_name}"

#...............................................................

def generate_recovery_token(email):
    return serializer.dumps(email, salt='password-recovery')

#...............................................................

def confirm_recovery_token(token, expiration=3600):  
    try:
        email = serializer.loads(token, salt='password-recovery', max_age=expiration)
        return email
    except Exception:
        return None

#...............................................................

def allowed_file(filename):
    return '.' in filename and \
        filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


#...............................................................
def verify_recaptcha(response_token):
    secret_key = app.config['RECAPTCHA_SECRET_KEY']
    
    payload = {
        'secret': secret_key,
        'response': response_token
    }
    
    try:
        response = requests.post('https://www.google.com/recaptcha/api/siteverify', data=payload)
        result = response.json()
        return result.get('success', False)
    except Exception as e:
        print(f"Error verificando reCAPTCHA: {e}")
        return False
    


@app.after_request
def add_header(response):
    response.headers['Cache-Control'] = 'no-store, no-cache, must-revalidate, post-check=0, pre-check=0, max-age=0'
    response.headers['Pragma'] = 'no-cache'
    response.headers['Expires'] = '-1'
    return response
#...............................................................

@app.context_processor
def inject_recaptcha():
    return dict(recaptcha_site_key=app.config['RECAPTCHA_SITE_KEY'])

#...............................................................
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'username' not in session or 'loggedin' not in session:
            flash('Please log in to access this page.', 'warning')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function


#...............................................................

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'username' not in session or 'loggedin' not in session:
            flash('Please log in.', 'warning')
            return redirect(url_for('login'))
        if session.get('rol') != 'admin':
            flash('You do not have permission to view this page.', 'danger')
            return redirect(url_for('home'))
        return f(*args, **kwargs)
    return decorated_function

#...............................................................

@app.context_processor
def inject_cart_count():
    cart = session.get('cart', {})
    cart_count = len(cart)
    return dict(cart_count=cart_count)


#...............................................................

def send_order_confirmation_email(order, order_items, user_email):
    try:
        problematic_domains = ['.edu.sv', '.edu', '.gob.sv', '.mil']
        is_institutional = any(domain in user_email.lower() for domain in problematic_domains)
        
        if is_institutional:
            print(f"⚠️ WARNING: Sending to institutional email: {user_email}")
            print(f"⚠️ Gmail SMTP may have issues with .edu domains")
        
        email_html = f"""<!DOCTYPE html>
<html><head><meta charset="UTF-8"><style>
body{{font-family:Arial,sans-serif;background:#f4f4f4;margin:0;padding:0}}
.email-container{{max-width:600px;margin:20px auto;background:#fff;border-radius:10px;overflow:hidden;box-shadow:0 4px 6px rgba(0,0,0,.1)}}
.header{{background:linear-gradient(135deg,#D43F54 0%,#b8354a 100%);color:#fff;padding:30px;text-align:center}}
.header h1{{margin:0;font-size:28px}}.header p{{margin:10px 0 0;font-size:16px;opacity:.9}}
.content{{padding:30px}}
.success-badge{{background:#28a745;color:#fff;padding:8px 16px;border-radius:20px;display:inline-block;margin-bottom:20px;font-weight:700}}
.order-info{{background:#f8f9fa;border-left:4px solid #D43F54;padding:15px;margin:20px 0;border-radius:5px}}
.order-info-{{display:flex;justify-content:space-between;padding:8px 0;border-bottom:1px solid #dee2e6}}
.order-info-:last-child{{border-bottom:none}}.label{{font-weight:600;color:#555}}.value{{color:#333}}
.items-table{{width:100%;border-collapse:collapse;margin:20px 0}}
.items-table th{{background:#D43F54;color:#fff;padding:12px;text-align:left}}
.items-table td{{padding:12px;border-bottom:1px solid #dee2e6}}
.total-section{{background:#D43F54;color:#fff;padding:20px;border-radius:8px;margin-top:20px;text-align:right}}
.total-label{{font-size:18px;font-weight:700}}.total-amount{{font-size:28px;font-weight:700;margin-top:5px}}
.footer{{background:#2d2d2d;color:#fff;padding:20px;text-align:center;font-size:14px}}.footer p{{margin:5px 0}}
.divider{{height:1px;background:#dee2e6;margin:20px 0}}
</style></head><body><div class="email-container">
<div class="header"><h1>🍴 Don Birria Restaurant</h1><p>Order Confirmation</p></div>
<div class="content"><div style="text-align:center">
<span class="success-badge">✓ ORDER CONFIRMED</span>
<h2 style="color:#333;margin-top:10px">Thank you for your order!</h2>
<p style="color:#666">Your payment has been successfully processed.</p></div>
<div class="order-info">
<div class="order-info-"><span class="label">Order Number:</span><span class="value">#{order['id_orden']}</span></div>
<div class="order-info-"><span class="label">Transaction ID:</span><span class="value">{order['paypal_order_id'][:20]}...</span></div>
<div class="order-info-"><span class="label">Date:</span><span class="value">{order['fecha_creacion'].strftime('%B %d, %Y at %I:%M %p')}</span></div>
<div class="order-info-"><span class="label">Payment Method:</span><span class="value">PayPal</span></div>
</div><div class="divider"></div>
<h3 style="color:#333">Order Details</h3><table class="items-table"><thead><tr>
<th>Item</th><th style="text-align:center">Qty</th><th style="text-align:right">Price</th><th style="text-align:right">Subtotal</th>
</tr></thead><tbody>"""
        
        for item in order_items:
            email_html += f"""<tr><td>{item['nombre_platillo']}</td><td style="text-align:center">{item['cantidad']}</td>
<td style="text-align:right">${float(item['precio_unitario']):.2f}</td>
<td style="text-align:right">${float(item['subtotal']):.2f}</td></tr>"""
        
        email_html += f"""</tbody></table>
<div class="total-section"><div class="total-label">TOTAL PAID</div>
<div class="total-amount">${float(order['total']):.2f}</div></div>
<div style="text-align:center;margin-top:30px">
<p style="color:#666">Need help? Contact us at <a href="mailto:info@donbirria.com" style="color:#D43F54">info@donbirria.com</a></p>
</div></div>
<div class="footer"><p><strong>Don Birria Mexican Restaurant</strong></p>
<p>123 Main Street, San Salvador, El Salvador</p><p>Phone: +503 1234-5678</p>
<p style="margin-top:15px;opacity:.8">© 2024 Don Birria Restaurant. All rights reserved.</p>
</div></div></body></html>"""
        
        msg = Message(
            subject=f'Order Confirmation #{order["id_orden"]} - Don Birria Restaurant', 
            recipients=[user_email], 
            html=email_html
        )
        mail.send(msg)
        
        print(f"✅ Email sent successfully to {user_email}")
        return True
        
    except Exception as e:
        print(f"\n{'='*60}")
        print(f"❌ ERROR: Could not send email to {user_email}")
        print(f"❌ Reason: {str(e)}")
        print(f"❌ Order ID: {order['id_orden']}")
        print(f"❌ RECOMMENDED ACTION: Send invoice manually to this email")
        print(f"{'='*60}\n")
        import traceback
        traceback.print_exc()
        return True
#...............................................................

@app.route('/login/google')
def login_google():
    try:
        flow = Flow.from_client_config(
            client_secrets_config,
            scopes=[
                'openid', 
                'https://www.googleapis.com/auth/userinfo.email', 
                'https://www.googleapis.com/auth/userinfo.profile'
            ],
            redirect_uri=url_for('callback', _external=True)
        )
        
        authorization_url, state = flow.authorization_url(
            access_type='offline',
            include_granted_scopes='true'
        )
        
        session['state'] = state
        
        return redirect(authorization_url)
        
    except Exception as e:
        print(f"Error en login_google: {e}")
        flash('Error connecting with Google. Please try again.', 'danger')
        return redirect(url_for('login'))
    
#...............................................................

@app.route('/callback')
def callback():
    try:
        if request.args.get('state') != session.get('state'):
            flash('Invalid state parameter. Please try again.', 'danger')
            return redirect(url_for('login'))
        
        
        flow = Flow.from_client_config(
            client_secrets_config,
            scopes=[
                'openid', 
                'https://www.googleapis.com/auth/userinfo.email', 
                'https://www.googleapis.com/auth/userinfo.profile'
            ],
            redirect_uri=url_for('callback', _external=True),
            state=session['state']
        )
        
        flow.fetch_token(authorization_response=request.url)
        
        credentials = flow.credentials
        
        request_google = google_requests.Request()
        id_info = id_token.verify_oauth2_token(
            credentials.id_token,
            request_google,
            GOOGLE_CLIENT_ID
        )
        
        google_id = id_info.get('sub')
        email = id_info.get('email')
        nombre = id_info.get('given_name', '')
        apellido = id_info.get('family_name', '')
        
        nombre_usuario = email.split('@')[0]
        
        cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
        cursor.execute("SELECT * FROM usuarios WHERE correo = %s", (email,))
        account = cursor.fetchone()
        
        if account:
            session['loggedin'] = True
            session['username'] = account['nombre_usuario']
            session['rol'] = account['rol']
            session['tipo_registro'] = account.get('tipo_registro', 'normal')
            
            cursor.close()
            flash('Welcome back!', 'success')
            
            if account['rol'] == 'admin':
                return redirect(url_for('dashboard'))
            else:
                return redirect(url_for('home'))
        
        else:
            cursor.execute("SELECT * FROM usuarios WHERE nombre_usuario = %s", (nombre_usuario,))
            existing_user = cursor.fetchone()
            
            if existing_user:
                contador = 1
                while existing_user:
                    nuevo_nombre_usuario = f"{nombre_usuario}{contador}"
                    cursor.execute("SELECT * FROM usuarios WHERE nombre_usuario = %s", (nuevo_nombre_usuario,))
                    existing_user = cursor.fetchone()
                    contador += 1
                nombre_usuario = nuevo_nombre_usuario
            
            cursor.execute("""
                INSERT INTO usuarios (nombre, apellido, nombre_usuario, correo, password, rol, tipo_registro) 
                VALUES (%s, %s, %s, %s, %s, %s, %s)
            """, (nombre, apellido, nombre_usuario, email, None, 'usuario', 'google'))
            
            mysql.connection.commit()
            cursor.close()
            
            session['loggedin'] = True
            session['username'] = nombre_usuario
            session['rol'] = 'usuario'
            session['tipo_registro'] = 'google'
            
            flash('Account created successfully! Welcome!', 'success')
            return redirect(url_for('home'))
            
    except Exception as e:
        print(f"Error en callback: {e}")
        import traceback
        traceback.print_exc()
        flash('Error during authentication. Please try again.', 'danger')
        return redirect(url_for('login'))
    
    
#...............................................................
@app.route('/')
def home():
    if session.get('rol') == 'admin':
        return redirect(url_for('dashboard'))
    
    cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    
    cursor.execute("SELECT * FROM platillos ORDER BY RAND() LIMIT 3")
    platillos = cursor.fetchall()
    
    cursor.execute("SELECT * FROM carrusel")
    slides = cursor.fetchall()
    
    cursor.close()
    
    if 'username' not in session:
        return redirect(url_for('login'))
    
    return render_template('index.html', platillos=platillos, slides=slides)


#...............................................................

@app.route('/logout')
def logout():
    session.clear()
    flash('You are logged out.', 'success')
    response = redirect(url_for('login'))
    
    response.headers['Cache-Control'] = 'no-store, no-cache, must-revalidate, post-check=0, pre-check=0, max-age=0'
    response.headers['Pragma'] = 'no-cache'
    response.headers['Expires'] = '0'
    
    return response

#...............................................................

@app.route('/home', methods=['GET', 'POST'])
def index():
    if session.get('rol') == 'admin':
        return redirect(url_for('dashboard'))
    
    cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    
    cursor.execute("SELECT * FROM platillos ORDER BY RAND() LIMIT 3")
    platillos = cursor.fetchall()
    
    cursor.execute("SELECT * FROM carrusel")
    slides = cursor.fetchall()
    
    cursor.close()

    return render_template('index.html', platillos=platillos, slides=slides)


#...............................................................

@app.route('/dashboard')
@admin_required
def dashboard():
    admin_name = session.get('username') 
    return render_template('dashboard.html', username=admin_name)

#...............................................................

@app.route('/api/dashboard-stats')
@admin_required
def get_dashboard_stats():
    try:
        cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
        
        cursor.execute("""
            SELECT COALESCE(SUM(total), 0) as total_sales
            FROM ordenes 
            WHERE estado = 'exitoso'
        """)
        total_sales = cursor.fetchone()['total_sales']
        
        cursor.execute("""
            SELECT COALESCE(SUM(total), 0) as previous_sales
            FROM ordenes 
            WHERE estado = 'exitoso'
            AND fecha_creacion >= DATE_SUB(CURDATE(), INTERVAL 2 MONTH)
            AND fecha_creacion < DATE_SUB(CURDATE(), INTERVAL 1 MONTH)
        """)
        previous_sales = cursor.fetchone()['previous_sales']
        
        if previous_sales > 0:
            sales_change = ((float(total_sales) - float(previous_sales)) / float(previous_sales)) * 100
        else:
            sales_change = 100 if total_sales > 0 else 0
        
        cursor.execute("""
            SELECT COUNT(*) as total_orders
            FROM ordenes 
            WHERE estado = 'exitoso'
        """)
        total_orders = cursor.fetchone()['total_orders']
        
        cursor.execute("""
            SELECT COUNT(*) as previous_orders
            FROM ordenes 
            WHERE estado = 'exitoso'
            AND fecha_creacion >= DATE_SUB(CURDATE(), INTERVAL 2 MONTH)
            AND fecha_creacion < DATE_SUB(CURDATE(), INTERVAL 1 MONTH)
        """)
        previous_orders = cursor.fetchone()['previous_orders']
        
        if previous_orders > 0:
            orders_change = ((total_orders - previous_orders) / previous_orders) * 100
        else:
            orders_change = 100 if total_orders > 0 else 0
        
        cursor.execute("""
            SELECT COUNT(*) as total_customers
            FROM usuarios 
            WHERE rol = 'usuario'
        """)
        total_customers = cursor.fetchone()['total_customers']
        
        cursor.execute("""
            SELECT COUNT(*) as previous_customers
            FROM usuarios 
            WHERE rol = 'usuario'
            AND fecha_registro >= DATE_SUB(CURDATE(), INTERVAL 2 MONTH)
            AND fecha_registro < DATE_SUB(CURDATE(), INTERVAL 1 MONTH)
        """)
        previous_customers = cursor.fetchone()['previous_customers']
        
        if previous_customers > 0:
            customers_change = ((total_customers - previous_customers) / previous_customers) * 100
        else:
            customers_change = 100 if total_customers > 0 else 0
        
        if total_orders > 0:
            avg_income = float(total_sales) / total_orders
        else:
            avg_income = 0
        
        cursor.execute("""
            SELECT 
                DATE_FORMAT(fecha_creacion, '%%Y-%%m') as month,
                COUNT(*) as orders,
                SUM(total) as sales
            FROM ordenes
            WHERE estado = 'exitoso'
            AND fecha_creacion >= DATE_SUB(CURDATE(), INTERVAL 6 MONTH)
            GROUP BY DATE_FORMAT(fecha_creacion, '%%Y-%%m')
            ORDER BY month
        """)
        monthly_sales = cursor.fetchall()
        
        cursor.execute("""
            SELECT 
                d.nombre_platillo,
                SUM(d.cantidad) as total_sold,
                SUM(d.subtotal) as total_revenue
            FROM detalle_orden d
            INNER JOIN ordenes o ON d.id_orden = o.id_orden
            WHERE o.estado = 'exitoso'
            GROUP BY d.nombre_platillo
            ORDER BY total_sold DESC
            LIMIT 5
        """)
        top_dishes = cursor.fetchall()
        
        cursor.close()
        
        return jsonify({
            'success': True,
            'stats': {
                'total_sales': float(total_sales),
                'sales_change': round(sales_change, 1),
                'total_orders': total_orders,
                'orders_change': round(orders_change, 1),
                'total_customers': total_customers,
                'customers_change': round(customers_change, 1),
                'avg_income': round(avg_income, 2),
                'income_change': round(sales_change, 1)
            },
            'monthly_sales': monthly_sales,
            'top_dishes': top_dishes
        })
        
    except Exception as e:
        print(f"Error getting statistics: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({'success': False, 'message': str(e)}), 500

#...............................................................

@app.route('/api/recent-orders')
@admin_required
def get_recent_orders():
    try:
        cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
        cursor.execute("""
            SELECT 
                o.id_orden,
                o.total,
                o.estado,
                o.fecha_creacion,
                u.nombre_usuario,
                u.nombre,
                u.apellido
            FROM ordenes o
            INNER JOIN usuarios u ON o.id_usuario = u.id_usuario
            ORDER BY o.fecha_creacion DESC
            LIMIT 10
        """)
        orders = cursor.fetchall()
        
        for order in orders:
            order['fecha_creacion'] = order['fecha_creacion'].strftime('%m/%d/%Y %H:%M')
            order['total'] = float(order['total'])
        
        cursor.close()
        
        return jsonify({'success': True, 'orders': orders})
        
    except Exception as e:
        print(f"Error getting recent orders: {e}")
        return jsonify({'success': False, 'message': str(e)}), 500

#...............................................................

@app.route('/download-report')
@admin_required
def download_report():
    try:
        buffer = io.BytesIO()
        
        doc = SimpleDocTemplate(buffer, pagesize=letter)
        elements = []
        styles = getSampleStyleSheet()
        
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor('#D43F54'),
            spaceAfter=30,
            alignment=TA_CENTER
        )
        
        elements.append(Paragraph("Don Birria Restaurant", title_style))
        elements.append(Paragraph(f"Sales Report - {datetime.now().strftime('%m/%d/%Y')}", styles['Heading2']))
        elements.append(Spacer(1, 0.3*inch))
        
        cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
        
        cursor.execute("SELECT COALESCE(SUM(total), 0) as total FROM ordenes WHERE estado = 'exitoso'")
        total_sales = float(cursor.fetchone()['total'])
        
        cursor.execute("SELECT COUNT(*) as total FROM ordenes WHERE estado = 'exitoso'")
        total_orders = cursor.fetchone()['total']
        
        cursor.execute("SELECT COUNT(*) as total FROM usuarios WHERE rol = 'usuario'")
        total_customers = cursor.fetchone()['total']
        
        stats_data = [
            ['Metric', 'Value'],
            ['Total Sales', f'${total_sales:,.2f}'],
            ['Total Orders', str(total_orders)],
            ['Total Customers', str(total_customers)],
            ['Average Ticket', f'${(total_sales/total_orders if total_orders > 0 else 0):,.2f}']
        ]
        
        stats_table = Table(stats_data, colWidths=[3*inch, 2*inch])
        stats_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#D43F54')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 14),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        
        elements.append(Paragraph("General Statistics", styles['Heading3']))
        elements.append(Spacer(1, 0.2*inch))
        elements.append(stats_table)
        elements.append(Spacer(1, 0.4*inch))
        
        cursor.execute("""
            SELECT 
                d.nombre_platillo,
                SUM(d.cantidad) as total_sold,
                SUM(d.subtotal) as revenue
            FROM detalle_orden d
            INNER JOIN ordenes o ON d.id_orden = o.id_orden
            WHERE o.estado = 'exitoso'
            GROUP BY d.nombre_platillo
            ORDER BY total_sold DESC
            LIMIT 10
        """)
        top_dishes = cursor.fetchall()
        
        dishes_data = [['Dish', 'Quantity Sold', 'Revenue']]
        for dish in top_dishes:
            dishes_data.append([
                dish['nombre_platillo'][:30],
                str(dish['total_sold']),
                f"${float(dish['revenue']):,.2f}"
            ])
        
        dishes_table = Table(dishes_data, colWidths=[3*inch, 1.5*inch, 1.5*inch])
        dishes_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#D43F54')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        
        elements.append(Paragraph("Top 10 Best-Selling Dishes", styles['Heading3']))
        elements.append(Spacer(1, 0.2*inch))
        elements.append(dishes_table)
        elements.append(Spacer(1, 0.4*inch))
        
        cursor.execute("""
            SELECT 
                o.id_orden,
                o.total,
                o.fecha_creacion,
                u.nombre_usuario
            FROM ordenes o
            INNER JOIN usuarios u ON o.id_usuario = u.id_usuario
            WHERE o.estado = 'exitoso'
            ORDER BY o.fecha_creacion DESC
            LIMIT 15
        """)
        recent_orders = cursor.fetchall()
        
        orders_data = [['Order ID', 'Customer', 'Date', 'Total']]
        for order in recent_orders:
            orders_data.append([
                f"#{order['id_orden']}",
                order['nombre_usuario'][:20],
                order['fecha_creacion'].strftime('%m/%d/%Y'),
                f"${float(order['total']):,.2f}"
            ])
        
        orders_table = Table(orders_data, colWidths=[1*inch, 2*inch, 1.5*inch, 1.5*inch])
        orders_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#D43F54')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        
        elements.append(Paragraph("Recent Orders", styles['Heading3']))
        elements.append(Spacer(1, 0.2*inch))
        elements.append(orders_table)
        
        cursor.close()
        
        doc.build(elements)
        
        buffer.seek(0)
        
        return send_file(
            buffer,
            as_attachment=True,
            download_name=f'donbirria_report_{datetime.now().strftime("%Y%m%d_%H%M%S")}.pdf',
            mimetype='application/pdf'
        )
        
    except Exception as e:
        print(f"Error generating report: {e}")
        import traceback
        traceback.print_exc()
        flash('Error generating PDF report.', 'danger')
        return redirect(url_for('dashboard'))

#...............................................................
@app.route('/register', methods=['GET', 'POST'])
def register():
    if 'username' in session and 'loggedin' in session:
        if session.get('rol') == 'admin':
            return redirect(url_for('dashboard'))
        else:
            return redirect(url_for('index'))
    
    if request.method == 'GET':
        msg = request.args.get('msg', '')
        icon_type = request.args.get('icon', '')
        return render_template('register.html', msg=msg, icon_type=icon_type)

    recaptcha_response = request.form.get('g-recaptcha-response')
    if not recaptcha_response or not verify_recaptcha(recaptcha_response):
        return render_template('register.html', msg='Please complete the CAPTCHA.', icon_type='warning')

    first_name = request.form['name']
    last_name = request.form['lastname']
    username = request.form['username']
    email = request.form['email']
    password = request.form['password']
    confirm_password = request.form['confirm-password']
    fecha_nacimiento = request.form.get('birthdate', '').strip()

    if len(first_name) > 50 or len(last_name) > 50 or len(username) > 25 or len(email) > 100:
        return render_template('register.html', msg='Character limit exceeded.', icon_type='warning')

    if any(c in first_name or c in last_name or c in username or c in email for c in ['<', '>']):
        return render_template('register.html', msg='Invalid characters (like < or >) are not allowed.', icon_type='warning')

    if not fecha_nacimiento:
        return render_template('register.html', msg='Birth date is required.', icon_type='warning')

    try:
        birth_date = datetime.strptime(fecha_nacimiento, '%m/%d/%Y').date()
        fecha_nacimiento_mysql = birth_date.strftime('%Y-%m-%d')
        
        today = datetime.now().date()
        
        age = today.year - birth_date.year - ((today.month, today.day) < (birth_date.month, birth_date.day))
        
        if age < 13:
            return render_template('register.html', msg='You must be at least 13 years old to register.', icon_type='warning')
    
        if age > 120:
            return render_template('register.html', msg='Invalid birth date.', icon_type='warning')

        if birth_date > today:
            return render_template('register.html', msg='Birth date cannot be in the future.', icon_type='warning')
        
    except ValueError:
        return render_template('register.html', msg='Invalid date format. Use MM/DD/YYYY.', icon_type='warning')

    if password != confirm_password:
        return render_template('register.html', msg='Passwords do not match.', icon_type='warning')

    password_regex = r"^(?=.*[a-z])(?=.*[A-Z])(?=.*\d).{8,}$"
    if not re.search(password_regex, password):
        return render_template('register.html', msg='Password must be at least 8 characters and include an uppercase, a lowercase, and a number.', icon_type='warning')

    cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    cursor.execute("SELECT * FROM usuarios WHERE nombre_usuario = %s OR correo = %s", (username, email,))
    account = cursor.fetchone()

    if account:
        cursor.close()
        return render_template('register.html', msg='Account already exists with this username or email.', icon_type='warning')
    
    hash_password = hashlib.sha256(password.encode()).hexdigest()

    try:
        cursor.execute("""
            INSERT INTO usuarios (nombre, apellido, nombre_usuario, correo, fecha_nacimiento, password, rol, tipo_registro) 
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        """, (first_name, last_name, username, email, fecha_nacimiento_mysql, hash_password, 'usuario', 'normal'))
        mysql.connection.commit()
        cursor.close()

        return redirect(url_for('login', msg='Registration successful! Please log in.', icon='success'))
    except Exception as e:
        mysql.connection.rollback()
        cursor.close()
        return render_template('register.html', msg=f'An error occurred: {e}', icon_type='error')

#...............................................................

@app.route('/login', methods=['GET', 'POST'])
def login():
    if 'username' in session and 'loggedin' in session:
        if session.get('rol') == 'admin':
            return redirect(url_for('dashboard'))
        else:
            return redirect(url_for('index'))
    
    if request.method == 'GET':
        msg = request.args.get('msg', '')
        icon_type = request.args.get('icon', '')
        return render_template('login.html', msg=msg, icon_type=icon_type)
    
    msg = ''
    icon_type = 'error'

    username = request.form['username']
    password = request.form['password']
        
    cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    cursor.execute('SELECT * FROM usuarios WHERE nombre_usuario = %s', (username,))
    account = cursor.fetchone()
        
    if account:
        if account.get('tipo_registro') == 'google':
            msg = 'You registered with Google. Please use the "Sign in with Google" button.'
            icon_type = 'warning'
            cursor.close()
            return render_template('login.html', msg=msg, icon_type=icon_type)
        
        if account['password'] == hashlib.sha256(password.encode()).hexdigest():
            
            if account['estado'] == 'active':
                session['loggedin'] = True
                session['username'] = account['nombre_usuario']
                session['rol'] = account['rol']
                session['tipo_registro'] = account.get('tipo_registro', 'normal')

                cursor.close()
                flash('Login successful!', 'success')
                destination = 'dashboard' if account['rol'] == 'admin' else 'index'
                return redirect(url_for(destination))
            
            elif account['estado'] == 'suspended':
                msg = 'Your account has been suspended. Contact the administrator.'
                icon_type = 'warning'


        else:
            msg = 'Incorrect username or password'
            icon_type = 'error'
    else:
        msg = 'Incorrect username or password'
        icon_type = 'error'
            
    cursor.close()
    return render_template('login.html', msg=msg, icon_type=icon_type)

#...............................................................

@app.route('/remove_from_cart', methods=['POST'])
@login_required
def remove_from_cart():
    try:
        data = request.get_json()
        product_id = str(data.get('product_id'))
        
        if not product_id:
            return jsonify({'success': False, 'message': 'Missing product_id'}), 400

        if 'cart' not in session:
            return jsonify({'success': False, 'message': 'Cart is empty'}), 404

        if product_id in session['cart']:
            del session['cart'][product_id]
            session.modified = True
            
            return jsonify({
                'success': True, 
                'message': 'Dish removed from cart.',
                'cart_count': len(session['cart'])
            })
        else:
            return jsonify({'success': False, 'message': 'Item not found in cart.'}), 404

    except Exception as e:
        print(f"[ERROR] Error removing from cart: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({'success': False, 'message': f'An error occurred: {str(e)}'}), 500

#...............................................................
@app.route('/addnewdishes', methods=['GET', 'POST'])
@admin_required
def addnewdishes():
    msg = ''
    icon_type = 'error'
    admin_name = session.get('username')

    if request.method == 'POST':
        try:
            nombre_platillo = request.form.get('dish-name', '').strip()
            descripcion = request.form.get('dish-description', '').strip()
            precio_raw = request.form.get('precio', '').strip()
            categoria = request.form.get('dish-type', '').strip()

            illegal_types = ['date', 'number', 'file']

            if not nombre_platillo or precio_raw == '' or not categoria:
                raise Exception("All fields marked with (*) are required.")

            if len(nombre_platillo) > 100:
                raise Exception("Dish name too long (max 100 characters).")
            if len(descripcion) > 500:
                raise Exception("Description too long (max 500 characters).")

            regex_text = re.compile(r"^[a-zA-Z0-9áéíóúÁÉÍÓÚñÑ\s.,()\'\-!]+$")
            if not regex_text.match(nombre_platillo):
                raise Exception("Dish name contains invalid characters.")
            if descripcion and not regex_text.match(descripcion):
                raise Exception("Description contains invalid characters.")
            
            try:
                precio_valor = float(precio_raw)
            except ValueError:
                raise Exception("Price must be a numeric value.")
            if precio_valor < 0 or precio_valor == float('inf') or precio_valor != precio_valor:
                raise Exception("Invalid price value.")
            if precio_valor > 500:
                raise Exception("Price cannot exceed $500.")

            categorias_validas = ['Tacos', 'Starters', 'Main Courses', 'Specialties', 'Drinks', 'Desserts']
            if categoria not in categorias_validas:
                raise Exception("Invalid category selected.")

            imagen_url_db = None
            if 'dish-image' in request.files:
                file = request.files['dish-image']
                if file and file.filename:
                    imagen_url_db = save_image_secure(file)

            cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
            sql = """INSERT INTO platillos (nombre_platillo, descripcion, precio, categoria, imagen_url, fecha_creacion) VALUES (%s, %s, %s, %s, %s, NOW())"""
            cursor.execute(sql, (nombre_platillo, descripcion, precio_valor, categoria, imagen_url_db))
            mysql.connection.commit()
            cursor.close()

            msg = 'Dish added successfully!'
            icon_type = 'success'

        except Exception as e:
            try:
                mysql.connection.rollback()
            except Exception:
                pass
            msg = str(e)
            icon_type = 'error'

    return render_template('addnewdishes.html', msg=msg, icon_type=icon_type, username=admin_name)

#...............................................................

@app.route('/thebirriamenu', methods=['GET', 'POST'])
@admin_required
def thebirriamenu():
    admin_name = session['username'] 

    cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    cursor.execute ("SELECT * FROM platillos ORDER BY fecha_creacion DESC")
    platillos = cursor.fetchall()
    cursor.close()

    return render_template('thebirriamenu.html', username=admin_name, platillos=platillos)

#...............................................................
@app.route('/edit-dish/<int:id_platillo>', methods=['GET', 'POST'])
@admin_required
def edit_dish(id_platillo):
    admin_name = session.get('username')
    cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    cursor.execute("SELECT * FROM platillos WHERE id_platillo = %s", (id_platillo,))
    platillo = cursor.fetchone()
    cursor.close()

    if not platillo:
        flash('Dish not found.', 'danger')
        return redirect(url_for('thebirriamenu'))

    if request.method == 'POST':
        try:
            nombre = request.form.get('dish-name', '').strip()
            descripcion = request.form.get('dish-description', '').strip()
            precio_raw = request.form.get('precio', '').strip()
            categoria = request.form.get('dish-type', '').strip()

            if not nombre or precio_raw == '' or not categoria:
                raise Exception("All fields marked with (*) are required.")

            if len(nombre) > 100:
                raise Exception("Dish name too long (max 100 characters).")
            if len(descripcion) > 500:
                raise Exception("Description too long (max 500 characters).")

            regex_text = re.compile(r"^[a-zA-Z0-9áéíóúÁÉÍÓÚñÑ\s.,()\'\-!]+$")
            if not regex_text.match(nombre):
                raise Exception("Dish name contains invalid characters.")
            if descripcion and not regex_text.match(descripcion):
                raise Exception("Description contains invalid characters.")

            try:
                precio_valor = float(precio_raw)
            except ValueError:
                raise Exception("Price must be a numeric value.")
            if precio_valor < 0 or precio_valor == float('inf') or precio_valor != precio_valor:
                raise Exception("Invalid price value.")
            if precio_valor > 500:
                raise Exception("Price cannot exceed $500.")

            categorias_validas = ['Tacos', 'Starters', 'Main Courses', 'Specialties', 'Drinks', 'Desserts']
            if categoria not in categorias_validas:
                raise Exception("Invalid category selected.")

            imagen_url_db = platillo.get('imagen_url') 

            if 'dish-image' in request.files:
                file = request.files['dish-image']
                if file and file.filename:
                    new_relative_path = save_image_secure(file)

                    try:
                        if imagen_url_db:
                            old_path = os.path.join(app.root_path, 'static', imagen_url_db)
                            if os.path.exists(old_path):
                                os.remove(old_path)
                    except Exception:
                        pass

                    imagen_url_db = new_relative_path

            cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
            sql = """
                UPDATE platillos SET 
                    nombre_platillo = %s,
                    descripcion = %s,
                    precio = %s,
                    categoria = %s,
                    imagen_url = %s
                WHERE id_platillo = %s
            """
            cursor.execute(sql, (nombre, descripcion, precio_valor, categoria, imagen_url_db, id_platillo))
            mysql.connection.commit()
            cursor.close()

            flash('Dish successfully updated!', 'success')
            return redirect(url_for('thebirriamenu'))

        except Exception as e:
            try:
                mysql.connection.rollback()
            except Exception:
                pass

            msg = f'Error updating the dish: {str(e)}'
            icon_type = 'error'

            cursor_error = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
            cursor_error.execute("SELECT * FROM platillos WHERE id_platillo = %s", (id_platillo,))
            platillo_error = cursor_error.fetchone()
            cursor_error.close()

            return render_template('addnewdishes.html', username=admin_name, platillo=platillo_error, msg=msg, icon_type=icon_type)

    return render_template('addnewdishes.html', username=admin_name, platillo=platillo, msg='', icon_type='')

#...............................................................

@app.route('/delete-dish/<int:id_platillo>')
@admin_required
def delete_dish(id_platillo):
    cursor = mysql.connection.cursor()
    cursor.execute("DELETE FROM platillos WHERE id_platillo = %s", (id_platillo,))
    mysql.connection.commit()
    cursor.close()
    
    flash('Dish successfully eliminated!', 'success')
    return redirect(url_for('thebirriamenu'))

#...............................................................

@app.route('/menu', methods=['GET', 'POST'])
def menu():
    cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    
    cursor.execute("SELECT * FROM platillos ORDER BY fecha_creacion DESC")
    platillos = cursor.fetchall()
    
    cursor.execute("SELECT DISTINCT categoria FROM platillos WHERE categoria IS NOT NULL AND categoria != '' ORDER BY categoria")
    categories = cursor.fetchall()
    
    cursor.execute("SELECT nombre_platillo FROM platillos")
    dish_names = cursor.fetchall()
    
    cursor.close()
    
    return render_template('menu.html', platillos=platillos, categories=categories, dish_names=dish_names)

#...............................................................

@app.route('/add_to_cart', methods=['POST'])
def add_to_cart():
    if 'username' not in session:
        return jsonify({
            'success': False, 
            'message': 'Please log in to add dishes.'
        })

    try:
        data = request.get_json()
        product_id = str(data.get('product_id'))
        quantity = int(data.get('quantity'))
        
        if not product_id or not quantity:
            raise ValueError("Missing data")

        if quantity <= 0 or quantity > 20:
            raise ValueError("Invalid quantity")

    except Exception as e:
        print(f"Error processing JSON: {e}")
        return jsonify({'success': False, 'message': 'Error in the received data.'}), 400

    if 'cart' not in session:
        session['cart'] = {}

    if product_id in session['cart']:
        new_quantity = session['cart'][product_id] + quantity
        
        if new_quantity > 20:
            session['cart'][product_id] = 20
        else:
            session['cart'][product_id] = new_quantity
            
    else:
        session['cart'][product_id] = quantity

    session.modified = True 

    total_items_in_cart = len(session['cart']) 
    
    return jsonify({
        'success': True,
        'message': 'Dish added to cart!',
        'total_items': total_items_in_cart
    })

#...............................................................

@app.route('/discover', methods=['GET', 'POST'])
def discover():
    return render_template('discover.html')

#...............................................................

@app.route('/cart', methods=['GET', 'POST'])
@login_required
def cart():
    totals = {
        'subtotal': 0.0,
        'total': 0.0
    }
    cart_items = []

    if 'cart' in session and session['cart']:
        product_ids = tuple(session['cart'].keys())

        try:
            cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
            sql = "SELECT id_platillo, nombre_platillo, descripcion, precio, imagen_url FROM platillos WHERE id_platillo IN %s"
            cursor.execute(sql, (product_ids,))
            platillos_data = cursor.fetchall()
            cursor.close()
            
            platillos_dict = {str(p['id_platillo']): p for p in platillos_data}
            subtotal = 0.0

            for product_id, quantity in session['cart'].items():
                if product_id in platillos_dict:
                    platillo = platillos_dict[product_id]
                    
                    precio_platillo = float(platillo['precio']) 
                    item_total = precio_platillo * quantity
                    
                    cart_items.append({
                        'id': product_id,
                        'name': platillo['nombre_platillo'],
                        'description': platillo['descripcion'], 
                        'price': precio_platillo,
                        'image': platillo['imagen_url'],
                        'quantity': quantity,
                        'item_total': item_total
                    })
                    subtotal += item_total
            
            totals['subtotal'] = round(subtotal, 2)
            totals['total'] = round(subtotal, 2)

        except Exception as e:
            print(f"Error al construir el carrito: {e}")
            flash('An error occurred while retrieving your cart.', 'danger')
            cart_items = []
            totals = {'subtotal': 0.0, 'total': 0.0}

    return render_template('cart.html', cart_items=cart_items, totals=totals)

#...............................................................

@app.route('/checkout', methods=['GET'])
@login_required
def checkout():
    if 'cart' not in session or not session['cart']:
        flash('Your cart is empty. Add some dishes first!', 'warning')
        return redirect(url_for('menu'))
    
    totals = {
        'subtotal': 0.0,
        'shipping': 0.0,
        'total': 0.0
    }
    cart_items = []

    try:
        product_ids = tuple(session['cart'].keys())
        
        cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
        sql = "SELECT id_platillo, nombre_platillo, descripcion, precio, imagen_url FROM platillos WHERE id_platillo IN %s"
        cursor.execute(sql, (product_ids,))
        platillos_data = cursor.fetchall()
        cursor.close()
        
        platillos_dict = {str(p['id_platillo']): p for p in platillos_data}
        subtotal = 0.0

        for product_id, quantity in session['cart'].items():
            if product_id in platillos_dict:
                platillo = platillos_dict[product_id]
                
                precio_platillo = float(platillo['precio'])
                item_total = precio_platillo * quantity
                
                cart_items.append({
                    'id': product_id,
                    'name': platillo['nombre_platillo'],
                    'description': platillo['descripcion'],
                    'price': precio_platillo,
                    'image': platillo['imagen_url'],
                    'quantity': quantity,
                    'item_total': item_total
                })
                subtotal += item_total
        
        totals['subtotal'] = round(subtotal, 2)
        totals['shipping'] = 0.0  
        totals['total'] = round(subtotal + totals['shipping'], 2)

    except Exception as e:
        print(f"Error al construir el checkout: {e}")
        flash('An error occurred while loading the checkout.', 'danger')
        return redirect(url_for('cart'))

    return render_template('paymentgateway.html',  cart_items=cart_items, totals=totals)


import json

#...............................................................

@app.route('/create-paypal-order', methods=['POST'])
@login_required
def create_paypal_order():
    try:
        if 'cart' not in session or not session['cart']:
            return jsonify({'success': False, 'message': 'Cart is empty'}), 400

        product_ids = tuple(session['cart'].keys())
        cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
        cursor.execute(
            "SELECT id_platillo, nombre_platillo, precio FROM platillos WHERE id_platillo IN %s",
            (product_ids,)
        )
        platillos_data = cursor.fetchall()
        
        platillos_dict = {str(p['id_platillo']): p for p in platillos_data}
        total = 0.0
        items_for_paypal = []

        for product_id, quantity in session['cart'].items():
            if product_id in platillos_dict:
                platillo = platillos_dict[product_id]
                precio = float(platillo['precio'])
                subtotal = precio * quantity
                total += subtotal
                
                
                items_for_paypal.append({
                    "name": platillo['nombre_platillo'][:127],  
                    "unit_amount": {
                        "currency_code": "USD",
                        "value": f"{precio:.2f}"
                    },
                    "quantity": str(quantity)
                })

        token_url = f"{app.config['PAYPAL_API_BASE_URL']}/v1/oauth2/token"
        token_response = requests.post(
            token_url,
            headers={"Accept": "application/json"},
            auth=(app.config['PAYPAL_CLIENT_ID'], app.config['PAYPAL_CLIENT_SECRET']),
            data={"grant_type": "client_credentials"}
        )
        
        if token_response.status_code != 200:
            raise Exception("Error getting PayPal access token")
        
        access_token = token_response.json()['access_token']

        order_url = f"{app.config['PAYPAL_API_BASE_URL']}/v2/checkout/orders"
        order_payload = {
            "intent": "CAPTURE",
            "purchase_units": [{
                "amount": {
                    "currency_code": "USD",
                    "value": f"{total:.2f}",
                    "breakdown": {
                        "item_total": {
                            "currency_code": "USD",
                            "value": f"{total:.2f}"
                        }
                    }
                },
                "items": items_for_paypal
            }],
            "application_context": {
                "return_url": url_for('paypal_success', _external=True),  
                "cancel_url": url_for('paypal_cancel', _external=True),   
                "brand_name": "Don Birria Restaurant",
                "user_action": "PAY_NOW"
            }
        }

        order_response = requests.post(
            order_url,
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {access_token}"
            },
            json=order_payload
        )

        if order_response.status_code != 201:
            raise Exception(f"Error creating PayPal order: {order_response.text}")

        order_data = order_response.json()
        paypal_order_id = order_data['id']

        cursor.execute("SELECT id_usuario FROM usuarios WHERE nombre_usuario = %s", (session['username'],))
        user = cursor.fetchone()
        user_id = user['id_usuario']

        cursor.execute("""
            INSERT INTO ordenes (id_usuario, total, estado, metodo_pago, paypal_order_id)
            VALUES (%s, %s, 'pendiente', 'paypal', %s)
        """, (user_id, total, paypal_order_id))
        mysql.connection.commit()
        
        order_id = cursor.lastrowid

        for product_id, quantity in session['cart'].items():
            if product_id in platillos_dict:
                platillo = platillos_dict[product_id]
                precio = float(platillo['precio'])
                subtotal = precio * quantity
                
                cursor.execute("""
                    INSERT INTO detalle_orden 
                    (id_orden, id_platillo, nombre_platillo, cantidad, precio_unitario, subtotal)
                    VALUES (%s, %s, %s, %s, %s, %s)
                """, (order_id, product_id, platillo['nombre_platillo'], quantity, precio, subtotal))
        
        mysql.connection.commit()
        cursor.close()

        approval_url = None
        for link in order_data.get('links', []):
            if link['rel'] == 'approve':
                approval_url = link['href']
                break

        return jsonify({
            'success': True,
            'order_id': paypal_order_id,
            'approval_url': approval_url
        })

    except Exception as e:
        print(f"Error creating PayPal order: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({'success': False, 'message': str(e)}), 500

#...............................................................
@app.route('/paypal-success')
@login_required
def paypal_success():
    try:
        paypal_order_id = request.args.get('token')
        payer_id = request.args.get('PayerID')

        if not paypal_order_id:
            flash('Invalid PayPal order.', 'danger')
            return redirect(url_for('cart'))

        # Get PayPal access token
        token_url = f"{app.config['PAYPAL_API_BASE_URL']}/v1/oauth2/token"
        token_response = requests.post(
            token_url, 
            headers={"Accept": "application/json"}, 
            auth=(app.config['PAYPAL_CLIENT_ID'], app.config['PAYPAL_CLIENT_SECRET']), 
            data={"grant_type": "client_credentials"}
        )
        access_token = token_response.json()['access_token']

        # Capture the payment
        capture_url = f"{app.config['PAYPAL_API_BASE_URL']}/v2/checkout/orders/{paypal_order_id}/capture"
        capture_response = requests.post(
            capture_url, 
            headers={
                "Content-Type": "application/json", 
                "Authorization": f"Bearer {access_token}"
            }
        )

        if capture_response.status_code != 201:
            raise Exception(f"Error capturing payment: {capture_response.text}")

        capture_data = capture_response.json()

        if capture_data['status'] == 'COMPLETED':
            cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
            cursor.execute(
                "UPDATE ordenes SET estado = 'exitoso', paypal_payer_id = %s WHERE paypal_order_id = %s", 
                (payer_id, paypal_order_id)
            )
            mysql.connection.commit()
            
            cursor.execute(
                "SELECT o.*, u.correo FROM ordenes o JOIN usuarios u ON o.id_usuario = u.id_usuario WHERE o.paypal_order_id = %s", 
                (paypal_order_id,)
            )
            order = cursor.fetchone()
            
            cursor.execute(
                "SELECT * FROM detalle_orden WHERE id_orden = %s", 
                (order['id_orden'],)
            )
            order_items = cursor.fetchall()
            cursor.close()
            
            try:
                email_sent = send_order_confirmation_email(order, order_items, order['correo'])
                if email_sent:
                    print(f"✅ Confirmation email sent to {order['correo']}")
                else:
                    print(f"⚠️ Email failed but order is COMPLETED anyway")
            except Exception as email_error:
                print(f"⚠️ Email error (non-critical): {email_error}")

            session.pop('cart', None)
            session.modified = True

            flash('Payment successful! Your order has been placed.', 'success')
            return redirect(url_for('order_confirmation', order_id=paypal_order_id))
        else:
            raise Exception("Payment not completed")

    except Exception as e:
        print(f"❌ Error processing PayPal success: {e}")
        import traceback
        traceback.print_exc()
        flash('There was an error processing your payment.', 'danger')
        return redirect(url_for('cart'))

#...............................................................

@app.route('/paypal-cancel')
@login_required
def paypal_cancel():
    paypal_order_id = request.args.get('token')
    
    if paypal_order_id:
        cursor = mysql.connection.cursor()
        cursor.execute("""
            UPDATE ordenes 
            SET estado = 'cancelado'
            WHERE paypal_order_id = %s
        """, (paypal_order_id,))
        mysql.connection.commit()
        cursor.close()
    
    flash('You cancelled the payment. Your cart is still saved.', 'warning')
    return redirect(url_for('cart'))

#...............................................................

@app.route('/order-confirmation/<order_id>')
@login_required
def order_confirmation(order_id):
    try:
        cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
        cursor.execute("SELECT o.*, u.nombre_usuario, u.correo FROM ordenes o JOIN usuarios u ON o.id_usuario = u.id_usuario WHERE o.paypal_order_id = %s AND u.nombre_usuario = %s", (order_id, session['username']))
        order = cursor.fetchone()
        
        if not order:
            flash('Order not found.', 'danger')
            return redirect(url_for('home'))
        
        cursor.execute("SELECT d.*, p.imagen_url FROM detalle_orden d LEFT JOIN platillos p ON d.id_platillo = p.id_platillo WHERE d.id_orden = %s", (order['id_orden'],))
        order_items = cursor.fetchall()
        cursor.close()
        
        return render_template('order_confirmation.html', order=order, order_items=order_items)
    except Exception as e:
        print(f"Error loading order confirmation: {e}")
        import traceback
        traceback.print_exc()
        flash('Error loading order details.', 'danger')
        return redirect(url_for('home'))
    
    #...............................................................

@app.route('/get-users')
@admin_required
def get_users():
    try:
        cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
        cursor.execute("""
            SELECT id_usuario, nombre, apellido, nombre_usuario, correo, rol, 
                estado, tipo_registro, fecha_registro 
            FROM usuarios 
            ORDER BY fecha_registro DESC
        """)
        users = cursor.fetchall()
        cursor.close()
        
        for user in users:
            if user['fecha_registro']:
                user['fecha_registro'] = user['fecha_registro'].strftime('%Y-%m-%d %H:%M:%S')
        
        return jsonify({'success': True, 'users': users})
    except Exception as e:
        print(f"Error getting users: {e}")
        return jsonify({'success': False, 'message': 'Error retrieving users'}), 500

#...............................................................

@app.route('/recovery', methods=['GET', 'POST'])
def recovery():
    msg = ''
    icon_type = ''

    if request.method == 'POST':
        username = request.form['username']
        cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
        cursor.execute("SELECT correo FROM usuarios WHERE nombre_usuario = %s", (username,))
        user = cursor.fetchone()
        cursor.close()

        if user:
            user_email = user['correo']
            token = generate_recovery_token(user_email)
            reset_url = url_for('reset_password', token=token, _external=True)

            subject = "Password Recovery Request"
            message_body = f"""
                Hello,<br><br>
                You requested a password reset for your Don Birria account.<br>
                Click the link below to reset your password:<br><br>
                <a href="{reset_url}" target="_blank">{reset_url}</a><br><br>
                If you did not request this, please ignore this message.
            """
            send_account_notification_email(user_email, subject, message_body)

            msg = 'A recovery email has been sent to your inbox.'
            icon_type = 'success'
        else:
            msg = 'User not found.'
            icon_type = 'error'

    return render_template('recovery.html', msg=msg, icon_type=icon_type)

#...............................................................

@app.route('/reset_password/<token>', methods=['GET', 'POST'])
def reset_password(token):
    msg = ''
    icon_type = ''
    email = confirm_recovery_token(token)

    if not email:
        msg = 'Invalid or expired token.'
        icon_type = 'error'
        return render_template('reset_password.html', msg=msg, icon_type=icon_type)

    if request.method == 'POST':
        new_password = request.form['new_password']
        confirm_password = request.form['confirm_password']

        if new_password != confirm_password:
            msg = 'Passwords do not match.'
            icon_type = 'warning'
        elif len(new_password) < 8:
            msg = 'Password must be at least 8 characters.'
            icon_type = 'warning'
        else:
            hashed_password = hashlib.sha256(new_password.encode()).hexdigest()
            cursor = mysql.connection.cursor()
            cursor.execute("UPDATE usuarios SET password = %s WHERE correo = %s", (hashed_password, email))
            mysql.connection.commit()
            cursor.close()

            msg = 'Your password has been updated successfully.'
            icon_type = 'success'
            return redirect(url_for('login', msg=msg, icon=icon_type))

    return render_template('reset_password.html', msg=msg, icon_type=icon_type)

#...............................................................

@app.route('/UserManagement', methods=['GET', 'POST'])
@admin_required
def UserManagement():
    admin_name = session['username'] 
    return render_template('UserManagement.html', username=admin_name)

#...............................................................

def send_account_notification_email(user_email, subject, message_body):


    try:
        email_html = f"""<!DOCTYPE html>
<html><head><meta charset="UTF-8"><style>
body{{font-family:Arial,sans-serif;background:#f4f4f4;margin:0;padding:0}}
.email-container{{max-width:600px;margin:20px auto;background:#fff;border-radius:10px;overflow:hidden;box-shadow:0 4px 6px rgba(0,0,0,.1)}}
.header{{background:linear-gradient(135deg,#D43F54 0%,#b8354a 100%);color:#fff;padding:30px;text-align:center}}
.header h1{{margin:0;font-size:28px}}.header p{{margin:10px 0 0;font-size:16px;opacity:.9}}
.content{{padding:30px;line-height:1.6;color:#333}}
.content h2{{color:#D43F54;margin-top:0}}
.content p{{margin-bottom:20px}}
.content .action-box{{background:#f8f9fa;border-left:4px solid #D43F54;padding:20px;margin:20px 0;border-radius:5px}}
.footer{{background:#2d2d2d;color:#fff;padding:20px;text-align:center;font-size:14px}}.footer p{{margin:5px 0}}
</style></head><body><div class="email-container">
<div class="header"><h1> Don Birria Restaurant</h1><p>Account Notification</p></div>
<div class="content">
<h2>{subject}</h2>
<div class="action-box">
<p>{message_body}</p>
</div>
<p>If you did not expect this change or have any questions, please contact our support team immediately.</p>
<p>Thank you,<br>The Don Birria Restaurant Team</p>
</div>
<div class="footer"><p><strong>Don Birria Mexican Restaurant</strong></p>
<p>123 Main Street, San Salvador, El Salvador</p>
<p style="margin-top:15px;opacity:.8">Â© 2024 Don Birria Restaurant. All rights reserved.</p>
</div></div></body></html>"""
        
        msg = Message(subject=f'{subject} - Don Birria Restaurant', recipients=[user_email], html=email_html)
        mail.send(msg)
        print(f"Notification email sent to {user_email}")
        return True
    except Exception as e:
        print(f"Error sending notification email: {e}")
        import traceback
        traceback.print_exc()
        return False

#...............................................................

@app.route('/update-user-role', methods=['POST'])
@admin_required
def update_user_role():
    try:
        data = request.get_json()
        user_id = data.get('user_id')
        new_role = data.get('new_role')

        if not user_id or new_role not in ['admin', 'normal']:
            return jsonify({'success': False, 'message': 'Invalid data.'}), 400

        cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
        
        cursor.execute("SELECT id_usuario FROM usuarios WHERE nombre_usuario = %s", (session['username'],))
        admin_id = cursor.fetchone()['id_usuario']
        
        if int(user_id) == int(admin_id):
            return jsonify({'success': False, 'message': 'You cannot change your own role.'}), 403

        cursor.execute("SELECT correo FROM usuarios WHERE id_usuario = %s", (user_id,))
        user = cursor.fetchone()
        if not user:
            return jsonify({'success': False, 'message': 'User not found.'}), 404
        user_email = user['correo']

        cursor.execute("UPDATE usuarios SET rol = %s WHERE id_usuario = %s", (new_role, user_id))
        mysql.connection.commit()
        cursor.close()
        
        subject = "Your Account Role Has Been Updated"
        message_body = f"An administrator has updated your role at Don Birria Restaurant. Your new role is: <strong>{new_role.capitalize()}</strong>."
        send_account_notification_email(user_email, subject, message_body)

        return jsonify({'success': True, 'message': 'Role updated successfully.'})
        
    except Exception as e:
        mysql.connection.rollback()
        print(f"Error in /update-user-role: {e}")
        return jsonify({'success': False, 'message': str(e)}), 500

#...............................................................
@app.route('/update-user-status', methods=['POST'])
@admin_required
def update_user_status():
    try:
        data = request.get_json()
        user_id = data.get('user_id')
        new_status = data.get('new_status')

        if not user_id or new_status not in ['active', 'suspended']:
            return jsonify({'success': False, 'message': 'Invalid data.'}), 400

        cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)

        cursor.execute("SELECT id_usuario FROM usuarios WHERE nombre_usuario = %s", (session['username'],))
        admin_id = cursor.fetchone()['id_usuario']
        
        if int(user_id) == int(admin_id):
            return jsonify({'success': False, 'message': 'You cannot change your own status.'}), 403

        cursor.execute("SELECT correo FROM usuarios WHERE id_usuario = %s", (user_id,))
        user = cursor.fetchone()
        if not user:
            return jsonify({'success': False, 'message': 'User not found.'}), 404

        user_email = user['correo']

        cursor.execute("UPDATE usuarios SET estado = %s WHERE id_usuario = %s", (new_status, user_id))
        mysql.connection.commit()
        cursor.close()

        subject = "Your Account Status Has Changed"
        if new_status == 'suspended':
            message_body = (
                "An administrator has <strong>suspended</strong> your account at Don Birria Restaurant. "
                "You will not be able to log in until your account is reactivated."
            )
        else:
            message_body = (
                "An administrator has <strong>reactivated</strong> your account at Don Birria Restaurant. "
                "You can now log in!"
            )
        send_account_notification_email(user_email, subject, message_body)

        return jsonify({'success': True, 'message': 'Status updated successfully.'})
        
    except Exception as e:
        mysql.connection.rollback()
        print(f"Error in /update-user-status: {e}")
        return jsonify({'success': False, 'message': str(e)}), 500

#...............................................................

@app.route('/delete-user', methods=['POST'])
@admin_required
def delete_user():
    try:
        data = request.get_json()
        user_id = data.get('user_id')

        if not user_id:
            return jsonify({'success': False, 'message': 'Missing user ID.'}), 400

        cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)

        cursor.execute("SELECT id_usuario FROM usuarios WHERE nombre_usuario = %s", (session['username'],))
        admin_id = cursor.fetchone()['id_usuario']
        if int(user_id) == int(admin_id):
            return jsonify({'success': False, 'message': 'You cannot delete your own account.'}), 403

        cursor.execute("SELECT correo FROM usuarios WHERE id_usuario = %s", (user_id,))
        user = cursor.fetchone()
        if not user:
            return jsonify({'success': False, 'message': 'User not found.'}), 404
        user_email = user['correo']

        cursor.execute("DELETE FROM usuarios WHERE id_usuario = %s", (user_id,))
        mysql.connection.commit()
        cursor.close()

        subject = "Your Account Has Been Deleted"
        message_body = (
            "An administrator has deleted your account at Don Birria Restaurant. "
            "If you believe this was a mistake, please contact us."
        )
        send_account_notification_email(user_email, subject, message_body)

        return jsonify({'success': True, 'message': 'User successfully deleted.'})

    except Exception as e:
        mysql.connection.rollback()
        print(f"Error en /delete-user: {e}")
        return jsonify({'success': False, 'message': str(e)}), 500
    
    
#...............................................................

@app.route('/contact', methods=['GET', 'POST'])
@login_required  
def contact():
    msg = ''
    icon_type = 'error'

    if request.method == 'POST':
        try:
            name = request.form['name'].strip()
            email = request.form['email'].strip()
            subject = request.form['subject'].strip()
            message = request.form['message'].strip()

            cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
            cursor.execute("SELECT id_usuario FROM usuarios WHERE nombre_usuario = %s", (session['username'],))
            user = cursor.fetchone()
            user_id = user['id_usuario'] if user else None
            cursor.close()

            regex_text = r"^[a-zA-ZáéíóúÁÉÍÓÚñÑ\s.,'!()\-]+$"

            if not name or not email or not subject or not message:
                raise Exception("All fields are required.")

            if len(name) > 60:
                raise Exception("Name is too long (max 60 characters).")
            if len(email) > 100:
                raise Exception("Email is too long (max 100 characters).")
            if len(subject) > 120:
                raise Exception("Subject is too long (max 120 characters).")
            if len(message) > 600:
                raise Exception("Message is too long (max 600 characters).")

            if not re.match(regex_text, name):
                raise Exception("Name contains invalid characters.")
            if not re.match(regex_text, subject):
                raise Exception("Subject contains invalid characters.")

            if "<" in message or ">" in message or "/" in message:
                raise Exception("HTML or script code is not allowed in the message.")

            cursor = mysql.connection.cursor()

            sql = """
                INSERT INTO contact_messages (user_id, name, email, subject, message)
                VALUES (%s, %s, %s, %s, %s)
            """

            cursor.execute(sql, (user_id, name, email, subject, message))
            mysql.connection.commit()
            cursor.close()

            msg = "Your message was sent successfully!"
            icon_type = "success"

        except Exception as e:
            mysql.connection.rollback()
            print("CONTACT ERROR:", e)
            msg = "Error sending your message. Please try again later."
            icon_type = "error"

    return render_template("contact.html", msg=msg, icon_type=icon_type)
#...............................................................

@app.route('/admin/support')
@admin_required
def user_support():
    cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    cursor.execute("SELECT * FROM contact_messages ORDER BY sent_date DESC")
    messages = cursor.fetchall()
    cursor.close()
    
    return render_template('usersupport.html', username=session.get('username'), messages=messages)

#...............................................................
@app.route('/admin/reply_message', methods=['POST'])
@admin_required
def reply_message():
    try:
        data = request.json
        user_email = data.get('email')
        subject = data.get('subject')
        reply_text = data.get('reply_text')
        user_name = data.get('name', 'Customer')
        message_id = data.get('message_id')
        
        if not user_email or not reply_text:
            return jsonify({'success': False, 'message': 'Missing data'}), 400
        
        admin_name = session.get('username', 'Admin')
        reply_text_html = reply_text.replace('\n', '<br>')
        
        email_html = f"""<!DOCTYPE html>
<html><head><meta charset="UTF-8"><style>
body{{font-family:Arial,sans-serif;background:#f4f4f4;margin:0;padding:0}}
.email-container{{max-width:600px;margin:20px auto;background:#fff;border-radius:10px;overflow:hidden;box-shadow:0 4px 6px rgba(0,0,0,.1)}}
.header{{background:linear-gradient(135deg,#D43F54 0%,#b8354a 100%);color:#fff;padding:30px;text-align:center}}
.header h1{{margin:0;font-size:28px}}.header p{{margin:10px 0 0;font-size:16px;opacity:.9}}
.content{{padding:30px;line-height:1.6;color:#333}}
.content h2{{color:#D43F54;margin-top:0}}
.reply-box{{background:#f8f9fa;border-left:4px solid #D43F54;padding:20px;margin:25px 0;border-radius:5px}}
.footer{{background:#2d2d2d;color:#fff;padding:20px;text-align:center;font-size:14px}}.footer p{{margin:5px 0}}
</style></head><body><div class="email-container">
<div class="header"><h1>ðŸŒ® Don Birria Restaurant</h1><p>Support Reply</p></div>
<div class="content">
<h2>Reply to Your Inquiry</h2>
<p>Hello <strong>{user_name}</strong>,</p>
<p>You have received a reply from <strong>{admin_name}</strong> regarding your inquiry: "<em>{subject}</em>"</p>
<div class="reply-box">
{reply_text_html}
</div>
<p style="margin-top:25px">If you have any further questions, feel free to contact us again.</p>
<p>Best regards,<br><strong>The Don Birria Team</strong></p>
</div>
<div class="footer"><p><strong>Don Birria Mexican Restaurant</strong></p>
<p>123 Main Street, San Salvador, El Salvador</p><p>Phone: +503 1234-5678</p>
<p style="margin-top:15px;opacity:.8">Â© 2024 Don Birria Restaurant. All rights reserved.</p>
</div></div></body></html>"""
        
        msg = Message(
            subject=f'Re: {subject} - Don Birria Restaurant',
            recipients=[user_email],
            html=email_html
        )
        mail.send(msg)
        
        if message_id:
            cursor = mysql.connection.cursor()
            cursor.execute("UPDATE contact_messages SET status = 'replied' WHERE id_message = %s", (message_id,))
            mysql.connection.commit()
            cursor.close()
        
        return jsonify({'success': True, 'message': 'Reply sent successfully!'})

    except Exception as e:
        print(f"âŒ ERROR: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({'success': False, 'message': str(e)}), 500


#...............................................................
@app.route('/admin/clear_messages', methods=['POST'])
@admin_required
def clear_messages():
    cursor = mysql.connection.cursor()
    cursor.execute("DELETE FROM contact_messages")
    mysql.connection.commit()
    cursor.close()

    flash("All messages deleted!", "success")
    return redirect(url_for('user_support'))

#...............................................................

@app.route('/carousel', methods=['GET', 'POST'])
@admin_required
def carousel():
    msg = ''
    icon_type = 'error'
    admin_name = session.get('username')

    if request.method == 'POST':
        try:
            titulo = request.form.get('titulo', '').strip()
            subtitulo = request.form.get('subtitulo', '').strip()
            file = request.files.get('slide-image')

            if not titulo or not subtitulo:
                raise Exception("Title and subtitle are required.")
            
            if len(titulo) > 100:
                raise Exception("Title too long (max 100 characters).")
            
            if len(subtitulo) > 200:
                raise Exception("Subtitle too long (max 200 characters).")

            regex_text = re.compile(r"^[a-zA-Z0-9áéíóúÁÉÍÓÚñÑ'\s.,()\-!]+$")
            
            if not regex_text.match(titulo):
                raise Exception("Title contains invalid characters.")
            
            if not regex_text.match(subtitulo):
                raise Exception("Subtitle contains invalid characters.")

            if not file or file.filename == '':
                raise Exception("Please select an image.")

            imagen_url_db = save_image_secure(file, folder='carousel')

            cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
            cursor.execute(
                "INSERT INTO carrusel (titulo, subtitulo, imagen_url) VALUES (%s, %s, %s)", 
                (titulo, subtitulo, imagen_url_db)
            )
            mysql.connection.commit()
            cursor.close()

            msg = 'Slide added successfully!'
            icon_type = 'success'

        except Exception as e:
            try:
                mysql.connection.rollback()
            except Exception:
                pass
            msg = str(e)
            icon_type = 'error'

    cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    cursor.execute("SELECT * FROM carrusel ORDER BY id DESC")
    carrusel = cursor.fetchall()
    cursor.close()

    return render_template('carousel.html', msg=msg, icon_type=icon_type, username=admin_name, carrusel=carrusel)


#...............................................................

@app.route('/edit_slide/<int:id>', methods=['GET', 'POST'])
@admin_required
def edit_slide(id):
    msg = ''
    icon_type = 'error'
    admin_name = session.get('username')

    cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    cursor.execute("SELECT * FROM carrusel WHERE id = %s", (id,))
    slide = cursor.fetchone()
    cursor.close()

    if not slide:
        flash('Slide not found.', 'danger')
        return redirect(url_for('carousel'))

    if request.method == 'POST':
        try:
            titulo = request.form.get('titulo', '').strip()
            subtitulo = request.form.get('subtitulo', '').strip()
            file = request.files.get('slide-image')

            if not titulo or not subtitulo:
                raise Exception("Title and subtitle are required.")
            
            if len(titulo) > 100:
                raise Exception("Title too long (max 100 characters).")
            
            if len(subtitulo) > 200:
                raise Exception("Subtitle too long (max 200 characters).")

            regex_text = re.compile(r"^[a-zA-Z0-9áéíóúÁÉÍÓÚñÑ'\s.,()\-!]+$")
            
            if not regex_text.match(titulo):
                raise Exception("Title contains invalid characters.")
            
            if not regex_text.match(subtitulo):
                raise Exception("Subtitle contains invalid characters.")

            imagen_url_db = slide['imagen_url']  

            if file and file.filename:

                new_relative_path = save_image_secure(file, folder='carousel')

                try:
                    if imagen_url_db:
                        old_path = os.path.join(app.root_path, 'static', imagen_url_db)
                        if os.path.exists(old_path):
                            os.remove(old_path)
                except Exception:
                    pass

                imagen_url_db = new_relative_path

            cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
            cursor.execute("""
                UPDATE carrusel 
                SET titulo = %s, subtitulo = %s, imagen_url = %s 
                WHERE id = %s
            """, (titulo, subtitulo, imagen_url_db, id))
            mysql.connection.commit()
            cursor.close()

            msg = 'Slide updated successfully!'
            icon_type = 'success'

        except Exception as e:
            try:
                mysql.connection.rollback()
            except Exception:
                pass
            msg = str(e)
            icon_type = 'error'

            cursor_error = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
            cursor_error.execute("SELECT * FROM carrusel WHERE id = %s", (id,))
            slide_error = cursor_error.fetchone()
            cursor_error.close()

            cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
            cursor.execute("SELECT * FROM carrusel ORDER BY id DESC")
            carrusel = cursor.fetchall()
            cursor.close()

            return render_template('carousel.html', msg=msg, icon_type=icon_type, username=admin_name, slide=slide_error, carrusel=carrusel)

    cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    cursor.execute("SELECT * FROM carrusel ORDER BY id DESC")
    carrusel = cursor.fetchall()
    cursor.close()

    return render_template('carousel.html', msg=msg, icon_type=icon_type, username=admin_name, slide=slide, carrusel=carrusel)

#...............................................................

@app.route('/carousel/delete/<int:id>', methods=['GET'])
@admin_required
def delete_slide(id):
    msg = ''
    icon_type = 'error'
    admin_name = session.get('username')

    try:
        cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
        cursor.execute("SELECT imagen_url FROM carrusel WHERE id = %s", (id,))
        slide = cursor.fetchone()

        if slide:
            image_path = os.path.join(app.root_path, 'static', slide['imagen_url'])
            if os.path.exists(image_path):
                os.remove(image_path)

            cursor.execute("DELETE FROM carrusel WHERE id = %s", (id,))
            mysql.connection.commit()
            msg = 'Slide deleted successfully.'
            icon_type = 'success'
        else:
            msg = 'Slide not found.'

        cursor.close()

    except Exception as e:
        mysql.connection.rollback()
        msg = str(e)
        icon_type = 'error'

    cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    cursor.execute("SELECT * FROM carrusel ORDER BY id DESC")
    carrusel = cursor.fetchall()
    cursor.close()

    return render_template('carousel.html', msg=msg, icon_type=icon_type, username=admin_name, carrusel=carrusel)


#...............................................................

@app.route('/purchase-history')
@login_required
def purchase_history():
    try:
        cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
        
        cursor.execute("SELECT id_usuario FROM usuarios WHERE nombre_usuario = %s", (session['username'],))
        user = cursor.fetchone()
        user_id = user['id_usuario']
        
        query = """
            SELECT 
                o.id_orden,
                o.total,
                o.estado,
                o.metodo_pago,
                o.fecha_creacion,
                o.paypal_order_id
            FROM ordenes o
            WHERE o.id_usuario = %s
            ORDER BY o.fecha_creacion DESC
        """
        cursor.execute(query, (user_id,))
        ordenes = cursor.fetchall()
        
        for orden in ordenes:
            cursor.execute("""
                SELECT 
                    d.nombre_platillo,
                    d.cantidad,
                    d.precio_unitario,
                    d.subtotal,
                    p.imagen_url
                FROM detalle_orden d
                LEFT JOIN platillos p ON d.id_platillo = p.id_platillo
                WHERE d.id_orden = %s
            """, (orden['id_orden'],))
            orden['detalles'] = cursor.fetchall()
            
            orden['fecha_formateada'] = orden['fecha_creacion'].strftime('%d/%m/%Y %I:%M %p')
        
        cursor.close()
        
        return render_template('purchasehistory.html', ordenes=ordenes)
    
    except Exception as e:
        print(f"Error al cargar el historial: {e}")
        import traceback
        traceback.print_exc()
        flash('Error loading purchase history.', 'danger')
        return redirect(url_for('index'))
    
#...............................................................

@app.route('/admin/sales-history')
@admin_required
def sales_history():
    try:
        cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
        
        cursor.execute("""
            SELECT 
                o.id_orden,
                o.total,
                o.estado,
                o.metodo_pago,
                o.fecha_creacion,
                o.paypal_order_id,
                u.nombre_usuario,
                u.nombre,
                u.apellido,
                u.correo
            FROM ordenes o
            INNER JOIN usuarios u ON o.id_usuario = u.id_usuario
            ORDER BY o.fecha_creacion DESC
        """)
        ordenes = cursor.fetchall()
        
        for orden in ordenes:
            cursor.execute("""
                SELECT 
                    d.*,
                    p.imagen_url
                FROM detalle_orden d
                LEFT JOIN platillos p ON d.id_platillo = p.id_platillo
                WHERE d.id_orden = %s
            """, (orden['id_orden'],))
            orden['detalles'] = cursor.fetchall()
            

            cursor.execute("""
                SELECT SUM(cantidad) as total_items
                FROM detalle_orden
                WHERE id_orden = %s
            """, (orden['id_orden'],))
            result = cursor.fetchone()
            orden['total_items'] = result['total_items'] if result['total_items'] else 0
            
            orden['fecha_formateada'] = orden['fecha_creacion'].strftime('%d/%m/%Y %I:%M %p')
        
        cursor.close()
        
        return render_template('sales_history.html',  username=session.get('username'),  ordenes=ordenes)              
    except Exception as e:
        print(f"Error cargando órdenes: {e}")
        import traceback
        traceback.print_exc()
        flash('Error loading orders.', 'danger')
        return redirect(url_for('dashboard'))


#...............................................................

if __name__ == '__main__': 
    app.run(debug=True)