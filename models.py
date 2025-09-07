from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

class Vendedor(db.Model):
    __tablename__ = 'vendedores'
    
    id_vendedor = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100), nullable=False)
    correo = db.Column(db.String(100), unique=True, nullable=False)
    contraseña = db.Column(db.String(100), nullable=False)
    rol = db.Column(db.String(20), nullable=False, default='vendedor')  # <-- NUEVO CAMPO

    def __repr__(self):
        return f'<Vendedor {self.nombre}>'

class Producto(db.Model):
    __tablename__ = 'productoss'  # Corrige el nombre de la tabla a 'productos'

    id_producto = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100), nullable=False)
    precio = db.Column(db.Numeric(10, 2), nullable=False)
    caducidad = db.Column(db.Date, nullable=False)
    stock = db.Column(db.Integer, nullable=False)
    ubicacion = db.Column(db.String(100), nullable=False)

    def __repr__(self):
        return f'<Producto {self.nombre}>'

class Venta(db.Model):
    __tablename__ = 'ventas'

    id_venta = db.Column(db.Integer, primary_key=True)
    vendedor = db.Column(db.String(100), nullable=False)
    fechayhora = db.Column(db.DateTime, default=datetime.now)
    productos = db.Column(db.Text, nullable=False)
    total = db.Column(db.Numeric(10, 2), nullable=False, default=0)
    estado = db.Column(db.String(20), default='completada')

    __table_args__ = (
        db.CheckConstraint('total >= 0', name='check_total_positive'),
        db.CheckConstraint("estado IN ('completada', 'cancelada', 'pendiente')", name='check_estado_valid'),
    )

    def __repr__(self):
        return f'<Venta {self.id_venta}>'

class Devolucion(db.Model):
    __tablename__ = 'devoluciones'

    id_devolucion = db.Column(db.Integer, primary_key=True)
    id_venta = db.Column(db.String(50), nullable=False)
    nombre_cliente = db.Column(db.String(100), nullable=False)
    producto_devuelto = db.Column(db.String(50), nullable=False)
    cantidad_devuelta = db.Column(db.Integer, nullable=False)
    razon_devolucion = db.Column(db.String(50), nullable=False)
    detalles_adicionales = db.Column(db.Text, nullable=True)
    fecha_devolucion = db.Column(db.Date, nullable=False)
    fecha_registro = db.Column(db.DateTime, default=db.func.current_timestamp())

    def __repr__(self):
        return f'<Devolucion {self.id_devolucion}>'

class SoporteTecnico(db.Model):
    __tablename__ = 'soporte_tecnico'

    id_soporte = db.Column(db.Integer, primary_key=True)
    nombre_cliente = db.Column(db.String(100), nullable=False)
    correo_electronico = db.Column(db.String(100), nullable=False)
    numero_telefono = db.Column(db.String(20), nullable=True)
    descripcion_problema = db.Column(db.Text, nullable=False)
    categoria_problema = db.Column(db.String(50), nullable=False)
    urgencia = db.Column(db.String(10), nullable=False)
    archivo_adjunto = db.Column(db.LargeBinary, nullable=True)
    nombre_archivo = db.Column(db.String(255), nullable=True)
    fecha_registro = db.Column(db.DateTime, default=db.func.current_timestamp())
    estado = db.Column(db.String(20), default='Pendiente')

    def __repr__(self):
        return f'<SoporteTecnico {self.id_soporte}>'

class Compra(db.Model):
    __tablename__ = 'compras'

    id = db.Column(db.Integer, primary_key=True)
    producto = db.Column(db.String(255), nullable=False)
    proveedor = db.Column(db.String(250), nullable=False)
    cantidad = db.Column(db.Integer, nullable=False)
    precio = db.Column(db.Numeric(10, 2), nullable=False)
    total = db.Column(db.Numeric(10, 2), db.Computed('cantidad * precio', persisted=True))
    fecha_compra = db.Column(db.DateTime, default=db.func.current_timestamp())

    def __repr__(self):
        return f'<Compra {self.id}>'

class Proveedor(db.Model):
    __tablename__ = 'proveedores'

    id_proveedor = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(255), nullable=False)
    telefono = db.Column(db.String(20), nullable=False)
    empresa = db.Column(db.String(255), nullable=False)

    def __repr__(self):
        return f'<Proveedor {self.nombre}>'