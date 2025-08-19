from flask import Flask, render_template, request, redirect, session, jsonify
import pyodbc
from datetime import datetime

app = Flask(__name__)
app.secret_key = "pyme2024"


SERVER = "YORDIBELLO" 
DATABASE = "InventarioPYME"

def conectar_bd():
    """Conexión optimizada con ODBC Driver 17 - YordyBR"""
    try:
        conexion = pyodbc.connect(
            f'DRIVER={{ODBC Driver 17 for SQL Server}};'
            f'SERVER={SERVER};'
            f'DATABASE={DATABASE};'
            f'Trusted_Connection=yes;',
            timeout=10
        )
        return conexion
    except Exception as e:
        print(f" Error de conexión: {e}")
        raise

@app.route('/')
def login():
    return render_template('login_pyme.html')

@app.route('/verificar', methods=['POST'])
def verificar():
    usuario = request.form['usuario']
    password = request.form['password']
    
    if (usuario == 'admin' and password == 'pyme2024') or (usuario == 'itla' and password == '2024'):
        session['usuario'] = usuario
        return redirect('/dashboard')
    else:
        return render_template('login_pyme.html', mensaje='Credenciales incorrectas')

@app.route('/dashboard')
def dashboard():
    if 'usuario' not in session:
        return redirect('/')
    
    try:
        conn = conectar_bd()
        cursor = conn.cursor()
        
       
        cursor.execute("SELECT COUNT(*) FROM productos WHERE activo = 1")
        total_productos = cursor.fetchone()[0]
        
        cursor.execute("SELECT ISNULL(SUM(stock_actual * precio_venta), 0) FROM productos WHERE activo = 1")
        valor_inventario = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM productos WHERE stock_actual <= stock_minimo AND activo = 1")
        productos_bajo_stock = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM proveedores WHERE activo = 1")
        total_proveedores = cursor.fetchone()[0]
        
        cursor.execute("""
            SELECT codigo, nombre, stock_actual, stock_minimo 
            FROM productos 
            WHERE stock_actual <= stock_minimo AND activo = 1
            ORDER BY stock_actual ASC
        """)
        bajo_stock = cursor.fetchall()
        
        cursor.execute("""
            SELECT TOP 10 m.fecha, p.codigo, p.nombre, m.tipo, m.cantidad, m.motivo
            FROM movimientos m
            INNER JOIN productos p ON m.producto_id = p.id
            ORDER BY m.fecha DESC
        """)
        ultimos_movimientos = cursor.fetchall()
        
        cursor.close()
        conn.close()
        
        return render_template('dashboard_pyme.html', 
                             total_productos=total_productos,
                             valor_inventario=valor_inventario,
                             productos_bajo_stock=productos_bajo_stock,
                             total_proveedores=total_proveedores,
                             bajo_stock=bajo_stock,
                             ultimos_movimientos=ultimos_movimientos)
        
    except Exception as e:
        return f"Error: {e}"

@app.route('/productos')
def productos():
    if 'usuario' not in session:
        return redirect('/')
    
    try:
        conn = conectar_bd()
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT p.id, p.codigo, p.nombre, 
                   ISNULL(c.nombre, 'Sin categoría') as categoria, 
                   ISNULL(pr.nombre, 'Sin proveedor') as proveedor, 
                   p.precio_compra, p.precio_venta, 
                   p.stock_actual, p.stock_minimo,
                   CASE WHEN p.stock_actual <= p.stock_minimo THEN 'CRÍTICO' 
                        WHEN p.stock_actual <= (p.stock_minimo * 2) THEN 'BAJO' 
                        ELSE 'NORMAL' END as estado_stock
            FROM productos p
            LEFT JOIN categorias c ON p.categoria_id = c.id
            LEFT JOIN proveedores pr ON p.proveedor_id = pr.id
            WHERE p.activo = 1
            ORDER BY p.codigo
        """)
        lista_productos = cursor.fetchall()
        
        cursor.execute("SELECT id, nombre FROM categorias ORDER BY nombre")
        categorias = cursor.fetchall()
        
        cursor.execute("SELECT id, nombre FROM proveedores WHERE activo = 1 ORDER BY nombre")
        proveedores = cursor.fetchall()
        
        cursor.close()
        conn.close()
        
        return render_template('productos_pyme.html', 
                             productos=lista_productos,
                             categorias=categorias,
                             proveedores=proveedores)
        
    except Exception as e:
        return f"Error: {e}"

@app.route('/guardar_producto', methods=['POST'])
def guardar_producto():
    if 'usuario' not in session:
        return redirect('/')
    
    try:
        codigo = request.form.get('codigo', '').strip().upper()
        nombre = request.form.get('nombre', '').strip()
        descripcion = request.form.get('descripcion', '').strip()
        categoria_id = request.form.get('categoria_id') or None
        proveedor_id = request.form.get('proveedor_id') or None
        precio_compra = float(request.form.get('precio_compra', '0'))
        precio_venta = float(request.form.get('precio_venta', '0'))
        stock_inicial = int(request.form.get('stock_inicial', '0'))
        stock_minimo = int(request.form.get('stock_minimo', '5'))
        
        if not codigo or not nombre:
            return redirect('/productos')
        
        conn = conectar_bd()
        cursor = conn.cursor()
        
        cursor.execute("SELECT COUNT(*) FROM productos WHERE codigo = ? AND activo = 1", (codigo,))
        if cursor.fetchone()[0] > 0:
            cursor.close()
            conn.close()
            return f"Error: El código {codigo} ya existe"
        
        cursor.execute("""
            INSERT INTO productos (codigo, nombre, descripcion, categoria_id, proveedor_id, 
                                 precio_compra, precio_venta, stock_actual, stock_minimo)
            OUTPUT INSERTED.id
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (codigo, nombre, descripcion, categoria_id, proveedor_id, 
              precio_compra, precio_venta, stock_inicial, stock_minimo))
        
        producto_id = cursor.fetchone()[0]
        
        if stock_inicial > 0:
            cursor.execute("""
                INSERT INTO movimientos (producto_id, tipo, cantidad, precio, motivo, usuario)
                VALUES (?, 'ENTRADA', ?, ?, 'Stock inicial', ?)
            """, (producto_id, stock_inicial, precio_compra, session['usuario']))
        
        conn.commit()
        cursor.close()
        conn.close()
        
        print(f" Producto {codigo} guardado por {session['usuario']}")
        return redirect('/productos')
        
    except Exception as e:
        print(f" Error: {e}")
        return f"Error guardando producto: {e}"

@app.route('/movimiento/<int:producto_id>')
def movimiento(producto_id):
    if 'usuario' not in session:
        return redirect('/')
    
    try:
        conn = conectar_bd()
        cursor = conn.cursor()
        
        cursor.execute("SELECT codigo, nombre, stock_actual FROM productos WHERE id = ? AND activo = 1", (producto_id,))
        producto = cursor.fetchone()
        
        cursor.close()
        conn.close()
        
        if not producto:
            return "Producto no encontrado"
        
        return render_template('movimiento_pyme.html', producto=producto, producto_id=producto_id)
        
    except Exception as e:
        return f"Error: {e}"

@app.route('/procesar_movimiento', methods=['POST'])
def procesar_movimiento():
    if 'usuario' not in session:
        return redirect('/')
    
    try:
        producto_id = int(request.form.get('producto_id'))
        tipo = request.form.get('tipo')
        cantidad = int(request.form.get('cantidad'))
        precio = float(request.form.get('precio', '0'))
        motivo = request.form.get('motivo', '').strip()
        
        if not motivo:
            return "Error: El motivo es obligatorio"
        
        conn = conectar_bd()
        cursor = conn.cursor()
        
        cursor.execute("SELECT stock_actual, codigo FROM productos WHERE id = ?", (producto_id,))
        result = cursor.fetchone()
        stock_actual = result[0]
        codigo = result[1]
        
        if tipo == 'ENTRADA':
            nuevo_stock = stock_actual + cantidad
        elif tipo == 'SALIDA':
            nuevo_stock = stock_actual - cantidad
            if nuevo_stock < 0:
                cursor.close()
                conn.close()
                return "Error: Stock insuficiente. Stock actual: " + str(stock_actual)
        else:  
            nuevo_stock = cantidad
        
        cursor.execute("""
            UPDATE productos 
            SET stock_actual = ?, fecha_actualizado = GETDATE() 
            WHERE id = ?
        """, (nuevo_stock, producto_id))
        
        cursor.execute("""
            INSERT INTO movimientos (producto_id, tipo, cantidad, precio, motivo, usuario)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (producto_id, tipo, cantidad, precio, motivo, session['usuario']))
        
        conn.commit()
        cursor.close()
        conn.close()
        
        print(f" Movimiento: {tipo} {cantidad} unidades - {codigo} - {session['usuario']}")
        return redirect('/productos')
        
    except Exception as e:
        print(f" Error: {e}")
        return f"Error procesando movimiento: {e}"

@app.route('/reportes')
def reportes():
    if 'usuario' not in session:
        return redirect('/')
    
    try:
        conn = conectar_bd()
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT TOP 10 p.codigo, p.nombre, ISNULL(SUM(m.cantidad), 0) as total_vendido
            FROM productos p
            LEFT JOIN movimientos m ON p.id = m.producto_id AND m.tipo = 'SALIDA'
            WHERE p.activo = 1
            GROUP BY p.codigo, p.nombre
            HAVING ISNULL(SUM(m.cantidad), 0) > 0
            ORDER BY total_vendido DESC
        """)
        mas_vendidos = cursor.fetchall()
        
        cursor.execute("""
            SELECT TOP 50 m.fecha, p.codigo, p.nombre, m.tipo, m.cantidad, m.motivo, m.usuario
            FROM movimientos m
            INNER JOIN productos p ON m.producto_id = p.id
            ORDER BY m.fecha DESC
        """)
        movimientos_recientes = cursor.fetchall()
        
        cursor.close()
        conn.close()
        
        return render_template('reportes_pyme.html', 
                             mas_vendidos=mas_vendidos,
                             movimientos_recientes=movimientos_recientes)
        
    except Exception as e:
        return f"Error cargando reportes: {e}"

@app.route('/salir')
def salir():
    session.clear()
    return redirect('/')

@app.route('/test')
def test():
    try:
        conn = conectar_bd()
        cursor = conn.cursor()
        
        cursor.execute("SELECT COUNT(*) FROM productos WHERE activo = 1")
        total_productos = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM movimientos")
        total_movimientos = cursor.fetchone()[0]
        
        cursor.execute("SELECT TOP 3 codigo, nombre, stock_actual FROM productos WHERE activo = 1")
        productos = cursor.fetchall()
        
        cursor.close()
        conn.close()
        
        html = f"""
        <h2> Sistema PYME - Test Exitoso</h2>
        <p><strong>Driver:</strong> ODBC Driver 17 for SQL Server</p>
        <p><strong>Usuario:</strong> YordyBR</p>
        <p><strong>Fecha:</strong> 2025-08-19 00:48:03 UTC</p>
        <p><strong>Productos:</strong> {total_productos}</p>
        <p><strong>Movimientos:</strong> {total_movimientos}</p>
        <h3>Productos ejemplo:</h3>
        <ul>
        """
        
        for p in productos:
            html += f"<li>{p[0]} - {p[1]} (Stock: {p[2]})</li>"
        
        html += """
        </ul>
        <p><a href="/">🏠 Ir al sistema</a></p>
        """
        
        return html
        
    except Exception as e:
        return f" Error: {e}"

if __name__ == '__main__':
    print(" Sistema de Inventario PYME - ITLA")
    print(" Usuario: YordyBR")
    print(" 2025-08-19 00:48:03 UTC")
    print(" Servidor: YORDIBELLO")
    print(" Base: InventarioPYME")
    print(" Driver: ODBC Driver 17 for SQL Server ✅")
    print(" Sistema: http://127.0.0.1:5000")
    print(" Test: http://127.0.0.1:5000/test")
    app.run(debug=True, host="127.0.0.1", port=5000)