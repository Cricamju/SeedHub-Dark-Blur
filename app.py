from flask import Flask, request, render_template, redirect, url_for, flash, session, abort, make_response, jsonify
from flask_sqlalchemy import SQLAlchemy
from config import Config
from models import db, Vendedor, Producto, Venta, Devolucion, SoporteTecnico, Compra, Proveedor
from datetime import datetime, timedelta
from functools import wraps
from sqlalchemy import func
from flask_mail import Mail, Message

app = Flask(__name__)
app.config.from_object(Config)
db.init_app(app)

# Configuración de Flask-Mail
app.config['MAIL_SERVER'] = 'smtp.gmail.com'  # O tu servidor SMTP
app.config['MAIL_PORT'] = 587
app.config['MAIL_USE_TLS'] = True
app.config['MAIL_USERNAME'] = 'cricamju@gmail.com'
app.config['MAIL_PASSWORD'] = 'pbba vdpb frgu tpyz'
mail = Mail(app)

def requiere_autenticacion(f):
    @wraps(f)
    def decorador(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('inicio'))
        return f(*args, **kwargs)
    return decorador

# Añade este after_request para evitar caché en rutas protegidas
@app.after_request
def add_no_cache_headers(response):
    # Solo para usuarios autenticados (páginas protegidas)
    if 'user_id' in session:
        response.headers['Cache-Control'] = 'no-store, no-cache, must-revalidate, post-check=0, pre-check=0'
        response.headers['Pragma'] = 'no-cache'
        response.headers['Expires'] = '0'
    return response

@app.route('/logout', methods=['POST'])
def logout():
    session.clear()
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return jsonify({'success': True})
    resp = make_response(redirect(url_for('inicio')))
    resp.headers['Cache-Control'] = 'no-store, no-cache, must-revalidate, post-check=0, pre-check=0'
    resp.headers['Pragma'] = 'no-cache'
    resp.headers['Expires'] = '0'
    return resp    

@app.route('/inicio', methods=['GET', 'POST'])
def inicio():
    mensaje_error = None

    if request.method == 'POST':
        correo = request.form.get('correo')
        contraseña = request.form.get('contraseña')

        # Consultar usuario en la base de datos
        usuario = Vendedor.query.filter_by(correo=correo).first()
        if usuario:
            if usuario.contraseña == contraseña:
                session['logged_in'] = True
                session['user_id'] = usuario.id_vendedor
                # Redirigir según el rol
                if usuario.rol == 'admin':
                    session['user_type'] = 'admin'
                    return redirect(url_for('administrador'))
                else:
                    session['user_type'] = 'vendedor'
                    return redirect(url_for('vendedorv'))
            else:
                mensaje_error = 'Contraseña incorrecta. Intenta de nuevo.'
        else:
            mensaje_error = 'Usuario no registrado. Intenta otra vez o regístrate.'

    return render_template('inicio.html', mensaje_error=mensaje_error)

def consultar_dueño():
    # Lógica para consultar el dueño en la base de datos
    return db.session.query(Vendedor).filter_by(correo='dueno@example.com').first()  # Cambia a la tabla correcta
    
@app.route('/registrar_devolucion', methods=['POST'])
@requiere_autenticacion
def registrar_devolucion():
    id_venta = request.form.get('id_venta')
    nombre_cliente = request.form.get('nombre_cliente')
    razon_devolucion = request.form.get('razon_devolucion')
    detalles_adicionales = request.form.get('detalles_adicionales')
    fecha_devolucion = request.form.get('fecha_devolucion')
    if not fecha_devolucion:
        fecha_devolucion = datetime.now().strftime('%Y-%m-%d')
    productos_devolver = request.form.get('productos_devolver')  # Ejemplo: "Sandía (2), Melón (1)"

    if not productos_devolver:
        flash('Debes seleccionar al menos un producto para devolver.', 'error')
        return redirect(url_for('vendedorv'))

    for prod_str in productos_devolver.split(','):
        prod_str = prod_str.strip()
        if not prod_str:
            continue
        if '(' in prod_str and ')' in prod_str:
            nombre = prod_str.split('(')[0].strip()
            try:
                cantidad = int(prod_str.split('(')[1].replace(')', '').strip())
            except Exception:
                cantidad = 1
        else:
            nombre = prod_str
            cantidad = 1

        # Registrar la devolución
        nueva_devolucion = Devolucion(
            id_venta=id_venta,
            nombre_cliente=nombre_cliente,
            producto_devuelto=nombre,
            cantidad_devuelta=cantidad,
            razon_devolucion=razon_devolucion,
            detalles_adicionales=detalles_adicionales,
            fecha_devolucion=fecha_devolucion
        )
        db.session.add(nueva_devolucion)

        # --- ACTUALIZAR STOCK ---
        producto = Producto.query.filter_by(nombre=nombre).first()
        if producto:
            producto.stock += cantidad

        # --- ACTUALIZAR VENTA ---
        venta = Venta.query.get(id_venta)
        if venta:
            # Actualizar productos en la venta
            productos_actualizados = []
            total_actualizado = 0
            for prod in venta.productos.split(','):
                prod = prod.strip()
                if not prod:
                    continue
                if '(' in prod and ')' in prod:
                    nombre_prod = prod.split('(')[0].strip()
                    try:
                        cantidad_prod = int(prod.split('(')[1].replace(')', '').strip())
                    except Exception:
                        cantidad_prod = 1
                else:
                    nombre_prod = prod
                    cantidad_prod = 1

                if nombre_prod == nombre:
                    nueva_cantidad = cantidad_prod - cantidad
                    if nueva_cantidad > 0:
                        productos_actualizados.append(f"{nombre_prod} ({nueva_cantidad})")
                        # Sumar al total solo los productos restantes
                        if producto:
                            total_actualizado += float(producto.precio) * nueva_cantidad
                    # Si la cantidad es 0 o menos, no se agrega
                else:
                    productos_actualizados.append(f"{nombre_prod} ({cantidad_prod})")
                    # Sumar al total
                    prod_obj = Producto.query.filter_by(nombre=nombre_prod).first()
                    if prod_obj:
                        total_actualizado += float(prod_obj.precio) * cantidad_prod

            venta.productos = ', '.join(productos_actualizados)
            venta.total = total_actualizado

    db.session.commit()
    flash('Devolución registrada con éxito', 'success')
    return redirect(url_for('vendedorv'))

@app.route('/registrar_soporte', methods=['POST'])
@requiere_autenticacion
def registrar_soporte():
    archivo_adjunto = request.files.get('archivo_adjunto')
    nuevo_soporte = SoporteTecnico(
        nombre_cliente=request.form.get('nombre_cliente'),
        correo_electronico=request.form.get('correo_electronico'),
        numero_telefono=request.form.get('numero_telefono'),
        descripcion_problema=request.form.get('descripcion_problema'),
        categoria_problema=request.form.get('categoria_problema'),
        urgencia=request.form.get('urgencia'),
        archivo_adjunto=archivo_adjunto.read() if archivo_adjunto else None,
        nombre_archivo=archivo_adjunto.filename if archivo_adjunto else None
    )
    db.session.add(nuevo_soporte)
    db.session.commit()
    flash('Solicitud de soporte registrada con éxito', 'success')
    return redirect(url_for('vendedorv'))

@app.route('/vendedorv')
@requiere_autenticacion
def vendedorv():
    productos = Producto.query.all()
    vendedor = None
    correo = None
    if 'user_id' in session:
        vendedor_obj = Vendedor.query.get(session['user_id'])
        if vendedor_obj:
            vendedor = vendedor_obj.nombre
            correo = vendedor_obj.correo
    return render_template('vendedorv.html', productos=productos, vendedor_nombre=vendedor, vendedor_correo=correo)

@app.route('/registrar_venta', methods=['POST'])
@requiere_autenticacion
def registrar_venta():
    vendedor = request.form.get('vendedor')
    productos_str = request.form.get('productos')
    total = request.form.get('total')
    estado = request.form.get('estado')
    precios_productos_str = request.form.get('precios_productos')
    cantidades_productos_str = request.form.get('cantidades_productos')

    nueva_venta = Venta(
        vendedor=vendedor,
        productos=productos_str,
        total=total,
        estado=estado
    )
    db.session.add(nueva_venta)
    db.session.commit()
    venta_id = nueva_venta.id_venta

    productos_nombres = productos_str.split(', ')
    precios_productos = [float(precio) for precio in precios_productos_str.split(',')]
    cantidades_productos = [int(cantidad) for cantidad in cantidades_productos_str.split(',')]

    if len(productos_nombres) != len(cantidades_productos):
        flash('Error: La cantidad de productos y cantidades no coinciden.', 'error')
        return redirect(url_for('vendedorv'))

    for i, producto_nombre in enumerate(productos_nombres):
        producto = Producto.query.filter_by(nombre=producto_nombre.split(' (')[0]).first()
        if producto:
            cantidad_vendida = cantidades_productos[i]
            producto.stock -= cantidad_vendida
            db.session.commit()
        else:
            flash(f'Producto {producto_nombre} no encontrado', 'error')

    correo_cliente = request.form.get('correo_cliente')
    if correo_cliente:
        productos_vendidos = []
        for i, producto_nombre in enumerate(productos_nombres):
            nombre = producto_nombre.split(' (')[0]
            cantidad = cantidades_productos[i]
            producto = Producto.query.filter_by(nombre=nombre).first()
            if producto:
                productos_vendidos.append({
                    'nombre': producto.nombre,
                    'precio': producto.precio,
                    'cantidad': cantidad
                })
        html_ticket = render_template(
            'ticket_email.html',  # Cambia aquí
            venta_id=nueva_venta.id_venta,
            vendedor=nueva_venta.vendedor,
            total=nueva_venta.total,
            productos=productos_vendidos,
            fecha_actual=nueva_venta.fechayhora.strftime('%d/%m/%Y %H:%M')
        )
        msg = Message(
            subject="Tu ticket de compra SeedHub 🌱",
            sender=app.config['MAIL_USERNAME'],
            recipients=[correo_cliente],
            html=html_ticket
        )
        mail.send(msg)

    return redirect(url_for('simulacion_ticket', venta_id=venta_id))

@app.route('/administrador')
@requiere_autenticacion
def administrador():
    tab = request.args.get('tab', 'productos')
    producto_editar = None
    vendedor_editar = None
    compra_editar = None
    proveedor_editar = None

    if 'editar_producto' in request.args:
        producto_editar = Producto.query.get(request.args['editar_producto'])
    elif 'editar_vendedor' in request.args:
        vendedor_editar = Vendedor.query.get(request.args['editar_vendedor'])
    elif 'editar_compra' in request.args:
        compra_editar = Compra.query.get(request.args['editar_compra'])
    elif 'editar_proveedor' in request.args:
        proveedor_editar = Proveedor.query.get(request.args['editar_proveedor'])

    productos = Producto.query.all()
    vendedores = Vendedor.query.all()
    compras = Compra.query.all()
    soporte_tecnico = SoporteTecnico.query.all()
    proveedores = Proveedor.query.all()
    devoluciones = Devolucion.query.all()

    ventas_totales = 0
    variacion_ventas = 0
    ultimas_ventas = Venta.query.order_by(Venta.fechayhora.desc()).limit(10).all()

    if tab == 'ventas':
        ventas_completadas = Venta.query.filter(Venta.estado.in_(['completada', 'comptable'])).all()
        ventas_totales = sum(float(v.total) for v in ventas_completadas if v.total is not None)

        fecha_fin = datetime.now()
        fecha_inicio = fecha_fin - timedelta(days=7)
        fecha_inicio_anterior = fecha_inicio - timedelta(days=7)

        ventas_periodo_actual = Venta.query.filter(
            Venta.fechayhora >= fecha_inicio,
            Venta.fechayhora <= fecha_fin,
            Venta.estado.in_(['completada', 'comptable'])
        ).all()

        ventas_periodo_anterior = Venta.query.filter(
            Venta.fechayhora >= fecha_inicio_anterior,
            Venta.fechayhora <= fecha_inicio,
            Venta.estado.in_(['completada', 'comptable'])
        ).all()

        total_actual = sum(float(v.total) for v in ventas_periodo_actual) if ventas_periodo_actual else 0
        total_anterior = sum(float(v.total) for v in ventas_periodo_anterior) if ventas_periodo_anterior else 0
        variacion_ventas = round(((total_actual - total_anterior) / total_anterior * 100), 2) if total_anterior else 0

    return render_template('administrador.html',
                           tab=tab,
                           productos=productos,
                           vendedores=vendedores,
                           compras=compras,
                           producto_editar=producto_editar,
                           vendedor_editar=vendedor_editar,
                           compra_editar=compra_editar,
                           ventas_totales=ventas_totales,
                           variacion_ventas=variacion_ventas,
                           ultimas_ventas=ultimas_ventas,
                           soporte_tecnico=soporte_tecnico,
                           devoluciones=devoluciones,
                           proveedores=proveedores,
                           proveedor_editar=proveedor_editar)

@app.route('/guardar_proveedor', methods=['POST'])
@requiere_autenticacion
def guardar_proveedor():
    if 'id_proveedor_editar' in request.form:
        proveedor = Proveedor.query.get(request.form['id_proveedor_editar'])
        if proveedor:
            proveedor.nombre = request.form['nombre']
            proveedor.telefono = request.form['telefono']
            proveedor.empresa = request.form['empresa']
            db.session.commit()
            flash('Proveedor actualizado exitosamente', 'success')
    else:
        nuevo_proveedor = Proveedor(
            nombre=request.form['nombre'],
            telefono=request.form['telefono'],
            empresa=request.form['empresa']
        )
        db.session.add(nuevo_proveedor)
        db.session.commit()
        flash('Proveedor agregado exitosamente', 'success')

    return redirect(url_for('administrador', tab='proveedores'))

@app.route('/eliminar_proveedor/<int:id_proveedor>', methods=['POST'])
@requiere_autenticacion
def eliminar_proveedor(id_proveedor):
    proveedor = Proveedor.query.get(id_proveedor)
    if proveedor:
        db.session.delete(proveedor)
        db.session.commit()
        flash('Proveedor eliminado exitosamente', 'success')
    return redirect(url_for('administrador', tab='proveedores'))

@app.route('/simulacion_ticket/<int:venta_id>')
@requiere_autenticacion
def simulacion_ticket(venta_id):
    venta = Venta.query.get(venta_id)
    if venta is None:
        abort(404, description="Venta no encontrada")

    productos_str = venta.productos
    total = venta.total
    vendedor = venta.vendedor

    productos_nombres = productos_str.split(', ')
    productos_vendidos = []

    for producto_nombre in productos_nombres:
        try:
            nombre = producto_nombre.split(' (')[0]
            cantidad = int(producto_nombre.split('(')[1].replace(')', ''))
        except (IndexError, ValueError):
            print(f"Error: Formato de nombre de producto incorrecto: {producto_nombre}")
            continue

        producto = Producto.query.filter_by(nombre=nombre).first()
        if producto:
            productos_vendidos.append({
                'nombre': producto.nombre,
                'precio': producto.precio,
                'cantidad': cantidad
            })
        else:
            print(f"Error: Producto no encontrado en la base de datos: {nombre}")

    # Agrega esta línea para obtener la fecha de la venta
    fecha_actual = venta.fechayhora.strftime('%d/%m/%Y %H:%M') if venta.fechayhora else ""

    return render_template(
        'simulacion_ticket.html',
        venta_id=venta_id,
        vendedor=vendedor,
        total=total,
        productos=productos_vendidos,
        fecha_actual=fecha_actual,  # <-- pásala al template
        correo_cliente=venta.correo_cliente if hasattr(venta, 'correo_cliente') else ""  # <-- agrega esto
    )

@app.route('/cancelar_venta/<int:id_venta>', methods=['POST'])
@requiere_autenticacion
def cancelar_venta(id_venta):
    venta = Venta.query.get(id_venta)
    if venta:
        venta.estado = 'cancelada'
        db.session.commit()
        flash('Venta cancelada exitosamente', 'success')
    else:
        flash('Venta no encontrada', 'danger')
    return redirect(url_for('administrador', tab='ventas'))

@app.route('/guardar_producto', methods=['POST'])
@requiere_autenticacion
def guardar_producto():
    id_producto = request.form.get('id_producto')
    id_producto_editar = request.form.get('id_producto_editar')
    ubicacion = request.form['ubicacion']
    if not ubicacion.lower().startswith('estante'):
        ubicacion = 'Estante ' + ubicacion.strip()
    # Si se está editando desde el formulario (botón editar)
    if id_producto_editar:
        producto = Producto.query.get(id_producto_editar)
        if producto:
            producto.nombre = request.form['nombre']
            producto.precio = float(request.form['precio'])
            producto.stock = int(request.form['stock'])  # <-- REEMPLAZA el stock
            # Solo actualiza la fecha si se envió
            caducidad_str = request.form.get('caducidad')
            if caducidad_str:
                producto.caducidad = datetime.strptime(caducidad_str, '%Y-%m-%d').date()
            # Si no, conserva la anterior
            producto.ubicacion = ubicacion
            db.session.commit()
            flash('Producto actualizado exitosamente', 'success')
    # Si NO se está editando, pero el ID ya existe, actualiza ese producto
    elif id_producto:
        producto = Producto.query.get(int(id_producto))
        if producto:
            producto.nombre = request.form['nombre']
            producto.precio = float(request.form['precio'])
            producto.stock += int(request.form['stock'])  # <-- SUMA el stock
            producto.caducidad = datetime.strptime(request.form['caducidad'], '%Y-%m-%d').date()
            producto.ubicacion = ubicacion
            db.session.commit()
            flash('Producto actualizado exitosamente', 'success')
        else:
            nuevo_producto = Producto(
                id_producto=int(id_producto),
                nombre=request.form['nombre'],
                precio=float(request.form['precio']),
                stock=int(request.form['stock']),
                caducidad=datetime.strptime(request.form['caducidad'], '%Y-%m-%d').date(),
                ubicacion=ubicacion
            )
            db.session.add(nuevo_producto)
            db.session.commit()
            flash('Producto agregado exitosamente', 'success')
    # Si no hay ID (autoincremental)
    else:
        nuevo_producto = Producto(
            nombre=request.form['nombre'],
            precio=float(request.form['precio']),
            stock=int(request.form['stock']),
            caducidad=datetime.strptime(request.form['caducidad'], '%Y-%m-%d').date(),
            ubicacion=ubicacion
        )
        db.session.add(nuevo_producto)
        db.session.commit()
        flash('Producto agregado exitosamente', 'success')

    return redirect(url_for('administrador', tab='productos'))

@app.route('/guardar_vendedor', methods=['POST'])
@requiere_autenticacion
def guardar_vendedor():
    id_vendedor_editar = request.form.get('id_vendedor_editar')
    nombre = request.form.get('nombre')
    correo = request.form.get('correo')
    contraseña = request.form.get('contraseña')
    rol = request.form.get('rol')  # <-- Nuevo: obtener el rol del formulario

    vendedor_existente = Vendedor.query.filter_by(correo=correo).first()
    if (not id_vendedor_editar and vendedor_existente) or (id_vendedor_editar and vendedor_existente and str(vendedor_existente.id_vendedor) != str(id_vendedor_editar)):
        flash('El correo ya está registrado. No se puede crear otro usuario con el mismo correo.', 'danger')
        # Mantener modo edición si aplica
        if id_vendedor_editar:
            return redirect(url_for('administrador', tab='usuarios', editar_vendedor=id_vendedor_editar))
        else:
            return redirect(url_for('administrador', tab='usuarios'))

    if id_vendedor_editar:
        vendedor = Vendedor.query.get(id_vendedor_editar)
        if vendedor:
            vendedor.nombre = nombre
            vendedor.correo = correo
            vendedor.rol = rol  # <-- Actualiza el rol
            if contraseña:
                vendedor.contraseña = contraseña
            db.session.commit()
            flash('Usuario actualizado exitosamente', 'success')
    else:
        nuevo_vendedor = Vendedor(nombre=nombre, correo=correo, contraseña=contraseña, rol=rol)  # <-- Guarda el rol
        db.session.add(nuevo_vendedor)
        db.session.commit()
        flash('Usuario agregado exitosamente', 'success')

    return redirect(url_for('administrador', tab='usuarios'))

@app.route('/eliminar_producto/<id_producto>', methods=['POST'])
@requiere_autenticacion
def eliminar_producto(id_producto):
    producto = Producto.query.get(id_producto)
    if producto:
        db.session.delete(producto)
        db.session.commit()
        flash('Producto eliminado exitosamente', 'success')
    return redirect(url_for('administrador', tab='productos'))

@app.route('/eliminar_vendedor/<id_vendedor>', methods=['POST'])
@requiere_autenticacion
def eliminar_vendedor(id_vendedor):
    vendedor = Vendedor.query.get(id_vendedor)
    if vendedor:
        db.session.delete(vendedor)
        db.session.commit()
        flash('Vendedor eliminado exitosamente', 'success')
    return redirect(url_for('administrador', tab='usuarios'))

@app.route('/guardar_compra', methods=['POST'])
@requiere_autenticacion
def guardar_compra():
    id_compra_editar = request.form.get('id_compra_editar')
    producto_nombre = request.form.get('producto')
    proveedor = request.form.get('proveedor')
    cantidad = int(request.form.get('cantidad'))
    precio = float(request.form.get('precio'))

    if id_compra_editar:
        # Editar compra existente
        compra = Compra.query.get(id_compra_editar)
        if compra:
            # Si quieres ajustar el stock según la diferencia, hazlo así:
            producto = Producto.query.filter_by(nombre=compra.producto).first()
            if producto:
                producto.stock -= compra.cantidad  # Quita la cantidad anterior
            compra.producto = producto_nombre
            compra.proveedor = proveedor
            compra.cantidad = cantidad
            compra.precio = precio
            db.session.commit()
            # Suma la nueva cantidad al producto actualizado
            producto_nuevo = Producto.query.filter_by(nombre=producto_nombre).first()
            if producto_nuevo:
                producto_nuevo.stock += cantidad
            db.session.commit()
            flash('Compra actualizada exitosamente', 'success')
    else:
        # Agregar nueva compra (NO asignes id)
        nueva_compra = Compra(
            producto=producto_nombre,
            proveedor=proveedor,
            cantidad=cantidad,
            precio=precio
        )
        db.session.add(nueva_compra)
        # Sumar al stock del producto
        producto = Producto.query.filter_by(nombre=producto_nombre).first()
        if producto:
            producto.stock += cantidad
        db.session.commit()
        flash('Compra guardada exitosamente', 'success')

    return redirect(url_for('administrador', tab='compras'))

@app.route('/eliminar_compra/<int:id_compra>', methods=['POST'])
@requiere_autenticacion
def eliminar_compra(id_compra):
    compra = Compra.query.get(id_compra)
    if compra:
        db.session.delete(compra)
        db.session.commit()
        flash('Compra eliminada exitosamente', 'success')
    return redirect(url_for('administrador', tab='compras'))

@app.route('/')
def home():
    return redirect(url_for('inicio'))

@app.route('/api/venta/<id_venta>')
@requiere_autenticacion
def api_venta(id_venta):
    venta = Venta.query.get(id_venta)
    if not venta:
        return jsonify({'error': 'Venta no encontrada'}), 404

    productos = []
    productos_str = venta.productos or ""
    for prod in productos_str.split(','):
        prod = prod.strip()
        if not prod:
            continue
        if '(' in prod and ')' in prod:
            nombre = prod.split('(')[0].strip()
            try:
                cantidad = int(prod.split('(')[1].replace(')', '').strip())
            except Exception:
                cantidad = 1
            # Búsqueda tolerante a mayúsculas/minúsculas y espacios
            producto_obj = Producto.query.filter(func.lower(func.trim(Producto.nombre)) == nombre.lower().strip()).first()
            precio = float(producto_obj.precio) if producto_obj else 0
            productos.append({'nombre': nombre, 'cantidad': cantidad, 'precio': precio})
        else:
            productos.append({'nombre': prod, 'cantidad': 1, 'precio': 0})

    fecha = venta.fechayhora.strftime('%Y-%m-%d') if venta.fechayhora else datetime.now().strftime('%Y-%m-%d')

    return jsonify({
        'usuario': venta.vendedor,
        'fecha': fecha,
        'productos': productos
    })

@app.route('/completar_venta/<int:id_venta>', methods=['POST'])
@requiere_autenticacion
def completar_venta(id_venta):
    venta = Venta.query.get(id_venta)
    if venta and venta.estado == 'pendiente':  # <-- aquí el cambio
        venta.estado = 'completada'
        db.session.commit()
        flash('Venta completada exitosamente', 'success')
    else:
        flash('Venta no encontrada o ya completada', 'danger')
    return redirect(url_for('administrador', tab='ventas'))

@app.route('/cambiar_estado_soporte/<int:id_soporte>', methods=['POST'])
@requiere_autenticacion
def cambiar_estado_soporte(id_soporte):
    soporte = SoporteTecnico.query.get(id_soporte)
    nuevo_estado = request.form.get('nuevo_estado')
    # Solo permite los valores válidos
    opciones_validas = ['Pendiente', 'En Proceso', 'Resuelto', 'Cerrado']
    if soporte and nuevo_estado in opciones_validas:
        soporte.estado = nuevo_estado
        db.session.commit()
        flash(f'Estado cambiado a "{nuevo_estado}"', 'success')
    return redirect(url_for('administrador', tab='soporte'))

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True, host='0.0.0.0')