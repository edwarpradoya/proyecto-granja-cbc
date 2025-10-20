from flask import Flask, jsonify, request, session
from flask_cors import CORS
from werkzeug.security import check_password_hash, generate_password_hash
import pymysql


app = Flask(__name__)
app.secret_key = "tu_clave_secreta_muy_segura_2025!"  # ⚠️ Cámbiala en producción
CORS(app, supports_credentials=True)


def conectar():
    """Conexión reutilizable a la base de datos"""
    return pymysql.connect(
        host='localhost',
        user='root',
        password='',
        db='granja_db1',
        charset='utf8mb4'
    )


def require_admin():
    """Verifica si el usuario en sesión es admin"""
    return "role" in session and session["role"] == "admin"


# ======================
# RUTAS PÚBLICAS
# ======================

@app.route("/api/health")
def health():
    """Verifica que la API esté activa"""
    return jsonify({"status": "ok"})


# ======================
# AUTENTICACIÓN
# ======================

@app.route("/api/login", methods=["POST"])
def login():
    """Iniciar sesión"""
    data = request.get_json()
    if not data:
        return jsonify({"error": "Cuerpo JSON requerido"}), 400

    email = data.get("email", "").strip()
    password = data.get("password", "")

    if not email or not password:
        return jsonify({"error": "Email y contraseña son requeridos"}), 400

    conn = conectar()
    cur = conn.cursor()
    cur.execute("SELECT id, full_name, password_hash, role FROM users WHERE email = %s", (email,))
    user = cur.fetchone()
    cur.close()
    conn.close()

    if user and check_password_hash(user[2], password):
        session["user_id"] = user[0]
        session["role"] = user[3]
        return jsonify({
            "message": "Login exitoso",
            "role": user[3],
            "user_id": user[0]
        })
    else:
        return jsonify({"error": "Credenciales inválidas"}), 401


@app.route("/api/logout", methods=["POST"])
def logout():
    """Cerrar sesión"""
    session.clear()
    return jsonify({"message": "Sesión cerrada"})


@app.route("/api/register", methods=["POST"])
def register():
    """
    Registrar un nuevo usuario (solo con rol 'user').
    Espera: { "full_name": "...", "email": "...", "password": "..." }
    """
    try:
        data = request.get_json()
        if not data:
            return jsonify({"error": "Cuerpo JSON requerido"}), 400

        full_name = data.get("full_name", "").strip()
        email = data.get("email", "").strip()
        password = data.get("password", "")

        if not full_name:
            return jsonify({"error": "El nombre completo es obligatorio"}), 400
        if not email:
            return jsonify({"error": "El correo es obligatorio"}), 400
        if not password:
            return jsonify({"error": "La contraseña es obligatoria"}), 400
        if len(password) < 6:
            return jsonify({"error": "La contraseña debe tener al menos 6 caracteres"}), 400

        conn = conectar()
        cur = conn.cursor()

        # Verificar si el correo ya existe
        cur.execute("SELECT id FROM users WHERE email = %s", (email,))
        if cur.fetchone():
            cur.close()
            conn.close()
            return jsonify({"error": "Este correo ya está registrado"}), 409

        # Hashear y guardar
        password_hash = generate_password_hash(password)
        cur.execute(
            "INSERT INTO users (full_name, email, password_hash, role) VALUES (%s, %s, %s, %s)",
            (full_name, email, password_hash, "user")  # Solo "user"
        )
        conn.commit()
        cur.close()
        conn.close()

        return jsonify({
            "message": "Usuario registrado con éxito",
            "user": {
                "email": email,
                "full_name": full_name,
                "role": "user"
            }
        }), 201

    except Exception as e:
        print("Error en registro:", str(e))
        return jsonify({"error": "Error interno del servidor"}), 500


# ======================
# PRODUCTOS
# ======================

@app.route("/api/products", methods=["GET"])
def get_products():
    """Obtener todos los productos (público)"""
    try:
        conn = conectar()
        cur = conn.cursor()
        cur.execute("SELECT id, name, description, price, stock, category_id, main_image_url FROM products")
        rows = cur.fetchall()
        cur.close()
        conn.close()

        products = [{
            "id": r[0],
            "name": r[1],
            "description": r[2],
            "price": float(r[3]),
            "stock": r[4],
            "category_id": r[5],
            "main_image_url": r[6]
        } for r in rows]
        return jsonify(products)
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/products", methods=["POST"])
def add_product():
    """Agregar producto (solo admin)"""
    if not require_admin():
        return jsonify({"error": "No autorizado"}), 403

    data = request.get_json()
    if not data:
        return jsonify({"error": "Cuerpo JSON requerido"}), 400

    name = data.get("name", "").strip()
    description = data.get("description", "").strip() or None
    price = data.get("price")
    stock = data.get("stock")

    if not name:
        return jsonify({"error": "El nombre es obligatorio"}), 400
    if price is None or price <= 0:
        return jsonify({"error": "Precio válido requerido"}), 400
    if stock is None or stock < 0:
        return jsonify({"error": "Stock válido requerido"}), 400

    conn = conectar()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO products (name, description, price, stock, category_id, main_image_url) VALUES (%s, %s, %s, %s, %s, %s)",
        (
            name,
            description,
            price,
            stock,
            data.get("category_id"),
            data.get("main_image_url")
        )
    )
    new_id = cur.lastrowid
    conn.commit()
    cur.close()
    conn.close()
    return jsonify({"message": "Producto agregado", "id": new_id}), 201


# ======================
# SOLICITUDES (PEDIDOS)
# ======================

@app.route("/api/requests", methods=["POST"])
def create_request():
    """Crear una nueva solicitud de productos"""
    data = request.get_json()
    if not data or "items" not in data or not isinstance(data["items"], list) or len(data["items"]) == 0:
        return jsonify({"error": "Se requiere una lista no vacía de 'items'"}), 400

    conn = conectar()
    cur = conn.cursor()
    try:
        cur.execute("INSERT INTO requests (user_id, status) VALUES (NULL, 'pending')")
        request_id = cur.lastrowid

        for item in data["items"]:
            product_id = item.get("product_id")
            quantity = item.get("quantity")

            if not isinstance(product_id, int) or not isinstance(quantity, int) or quantity <= 0:
                raise ValueError("Cada item debe tener 'product_id' y 'quantity' enteros positivos")

            cur.execute("SELECT price FROM products WHERE id = %s", (product_id,))
            price_row = cur.fetchone()
            if not price_row:
                raise ValueError(f"Producto con ID {product_id} no encontrado")
            unit_price = price_row[0]

            cur.execute(
                "INSERT INTO request_items (request_id, product_id, quantity, unit_price) VALUES (%s, %s, %s, %s)",
                (request_id, product_id, quantity, unit_price)
            )

        conn.commit()
        return jsonify({"message": "Solicitud creada con éxito", "request_id": request_id}), 201

    except Exception as e:
        conn.rollback()
        return jsonify({"error": str(e)}), 400
    finally:
        cur.close()
        conn.close()


# ======================
# EJECUCIÓN
# ======================

if __name__ == "__main__":
    app.run(port=5000, debug=True)