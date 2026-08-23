"""
Seed data para Abacubiertas ERP.

Puebla la base de datos con usuarios de prueba, clientes, proveedores,
productos, cotizaciones, ordenes de venta/compra y movimientos de inventario.

Ejecutar dentro del contenedor del backend:
    docker compose exec api python seed_data.py
"""

import asyncio
from datetime import datetime, timezone, timedelta
from decimal import Decimal

from sqlalchemy import text
from app.infrastructure.database.session import async_session_factory
from app.core.security import hash_password


TEST_PASSWORD = "Test123!"


async def insert_one(session, sql, params=None):
    """Ejecuta un INSERT y retorna el ID generado."""
    await session.execute(text(sql), params)
    result = await session.execute(text("SELECT LAST_INSERT_ID()"))
    return result.scalar()


async def seed_users(session):
    users_data = [
        ("admin@test.com", "Admin Principal", "admin"),
        ("ventas@test.com", "Vendedor Demo", "ventas"),
        ("compras@test.com", "Comprador Demo", "compras"),
        ("bodega@test.com", "Bodeguero Demo", "bodega"),
        ("gerencia@test.com", "Gerente Demo", "gerencia"),
    ]

    users = {}
    for email, nombre, rol in users_data:
        user_id = await insert_one(
            session,
            """
            INSERT INTO usuario (nombre, email, password_hash, rol, activo)
            VALUES (:nombre, :email, :password_hash, :rol, 1)
            """,
            {
                "nombre": nombre,
                "email": email,
                "password_hash": hash_password(TEST_PASSWORD),
                "rol": rol,
            },
        )
        users[rol] = user_id
        print(f"  Usuario creado: {email} (ID: {user_id})")

    return users


async def seed_clientes(session):
    clientes_data = [
        {
            "nombre": "Constructora ABC S.A.S.",
            "tipo_cliente": "empresa",
            "nombre_razon_social": "Constructora ABC S.A.S.",
            "nit_cc": "900123456",
            "nombre_contacto": "Carlos Ruiz",
            "telefono": "3001234567",
            "email": "carlos.ruiz@constructoraabc.com",
            "direccion": "Calle 123 # 45-67",
            "ciudad": "Bogota",
            "observaciones": "Cliente frecuente de cubiertas metalicas",
            "estado": "activo",
        },
        {
            "nombre": "Juan Perez",
            "tipo_cliente": "persona_natural",
            "nombre_razon_social": "Juan Perez",
            "nit_cc": "123456789",
            "nombre_contacto": None,
            "telefono": "3109876543",
            "email": "juan.perez@email.com",
            "direccion": "Carrera 45 # 12-34",
            "ciudad": "Medellin",
            "observaciones": None,
            "estado": "activo",
        },
        {
            "nombre": "Distribuidora XYZ Ltda.",
            "tipo_cliente": "empresa",
            "nombre_razon_social": "Distribuidora XYZ Ltda.",
            "nit_cc": "800987654",
            "nombre_contacto": "Ana Maria Lopez",
            "telefono": "3155558888",
            "email": "ana.lopez@distribuidoraxyz.com",
            "direccion": "Avenida El Dorado # 68-90",
            "ciudad": "Cali",
            "observaciones": "Cliente corporativo",
            "estado": "frecuente",
        },
    ]

    clientes = {}
    for c in clientes_data:
        cliente_id = await insert_one(
            session,
            """
            INSERT INTO cliente (
                nombre, tipo_cliente, nombre_razon_social, nit_cc,
                nombre_contacto, telefono, email, direccion, ciudad,
                observaciones, estado, activo
            ) VALUES (
                :nombre, :tipo_cliente, :nombre_razon_social, :nit_cc,
                :nombre_contacto, :telefono, :email, :direccion, :ciudad,
                :observaciones, :estado, 1
            )
            """,
            c,
        )
        clientes[c["nit_cc"]] = cliente_id
        print(f"  Cliente creado: {c['nombre_razon_social']} (ID: {cliente_id})")

    return clientes


async def seed_proveedores(session):
    proveedores_data = [
        {
            "nombre": "Aceros del Norte S.A.",
            "nombre_empresa": "Aceros del Norte S.A.",
            "nit": "700111222",
            "contacto": "Pedro Gomez",
            "telefono": "3201112233",
            "email": "pedro.gomez@acerosdelnorte.com",
            "direccion": "Zona Industrial Calle 80",
            "ciudad": "Bogota",
            "categoria_material": "materia_prima",
            "condiciones_pago": "Pago a 30 dias",
            "observaciones": "Proveedor principal de acero",
            "estado": "activo",
        },
        {
            "nombre": "Empaques SA",
            "nombre_empresa": "Empaques SA",
            "nit": "700333444",
            "contacto": "Laura Torres",
            "telefono": "3204445566",
            "email": "laura.torres@empaques.com",
            "direccion": "Carrera 15 # 88-20",
            "ciudad": "Medellin",
            "categoria_material": "empaques",
            "condiciones_pago": "Contado",
            "observaciones": None,
            "estado": "activo",
        },
        {
            "nombre": "Herramientas Industriales Ltda.",
            "nombre_empresa": "Herramientas Industriales Ltda.",
            "nit": "700555666",
            "contacto": "Miguel Angel Diaz",
            "telefono": "3207778899",
            "email": "miguel.diaz@herramientasind.com",
            "direccion": "Avenida Boyaca # 24-50",
            "ciudad": "Cali",
            "categoria_material": "herramientas",
            "condiciones_pago": "Pago a 15 dias",
            "observaciones": "Proveedor preferente",
            "estado": "preferente",
        },
    ]

    proveedores = {}
    for p in proveedores_data:
        proveedor_id = await insert_one(
            session,
            """
            INSERT INTO proveedor (
                nombre, nombre_empresa, nit, contacto, telefono, email,
                direccion, ciudad, categoria_material, condiciones_pago,
                observaciones, estado, activo
            ) VALUES (
                :nombre, :nombre_empresa, :nit, :contacto, :telefono, :email,
                :direccion, :ciudad, :categoria_material, :condiciones_pago,
                :observaciones, :estado, 1
            )
            """,
            p,
        )
        proveedores[p["nit"]] = proveedor_id
        print(f"  Proveedor creado: {p['nombre_empresa']} (ID: {proveedor_id})")

    return proveedores


async def seed_productos(session, proveedores):
    productos_data = [
        {
            "nombre": "Lamina de acero galvanizado",
            "descripcion": "Lamina calibre 26, acero galvanizado para cubiertas",
            "unidad_medida": "metro_lineal",
            "precio_unitario": Decimal("45000.00"),
            "stock_actual": 100,
            "stock_minimo": 20,
            "id_proveedor": proveedores["700111222"],
        },
        {
            "nombre": "Tornillo hexagonal 1/4",
            "descripcion": "Tornillo hexagonal autorroscante 1/4 x 2 pulgadas",
            "unidad_medida": "unidad",
            "precio_unitario": Decimal("850.00"),
            "stock_actual": 500,
            "stock_minimo": 100,
            "id_proveedor": proveedores["700555666"],
        },
        {
            "nombre": "Pintura anticorrosiva 1L",
            "descripcion": "Pintura anticorrosiva base solvente, presentacion 1 litro",
            "unidad_medida": "unidad",
            "precio_unitario": Decimal("32000.00"),
            "stock_actual": 80,
            "stock_minimo": 15,
            "id_proveedor": proveedores["700333444"],
        },
        {
            "nombre": "Empaque plastico protector",
            "descripcion": "Rollo de empaque plastico para proteccion de laminas",
            "unidad_medida": "rollo",
            "precio_unitario": Decimal("12000.00"),
            "stock_actual": 300,
            "stock_minimo": 50,
            "id_proveedor": proveedores["700333444"],
        },
        {
            "nombre": "Sierra caladora industrial",
            "descripcion": "Sierra caladora para corte de laminas metalicas",
            "unidad_medida": "unidad",
            "precio_unitario": Decimal("180000.00"),
            "stock_actual": 10,
            "stock_minimo": 3,
            "id_proveedor": proveedores["700555666"],
        },
    ]

    productos = {}
    for p in productos_data:
        producto_id = await insert_one(
            session,
            """
            INSERT INTO producto (
                nombre, descripcion, unidad_medida, precio_unitario,
                stock_actual, stock_minimo, id_proveedor, activo
            ) VALUES (
                :nombre, :descripcion, :unidad_medida, :precio_unitario,
                :stock_actual, :stock_minimo, :id_proveedor, 1
            )
            """,
            p,
        )
        productos[p["nombre"]] = producto_id
        print(f"  Producto creado: {p['nombre']} (ID: {producto_id})")

    return productos


async def seed_cotizacion(session, cliente_id, usuario_id, productos):
    now = datetime.now(timezone.utc)
    vencimiento = now + timedelta(days=15)

    cotizacion_id = await insert_one(
        session,
        """
        INSERT INTO cotizacion (
            numero_consecutivo, id_cliente, id_usuario, fecha_emision,
            fecha_vencimiento, estado, subtotal, impuestos, descuento,
            total, observaciones
        ) VALUES (
            :numero, :id_cliente, :id_usuario, :fecha_emision,
            :fecha_vencimiento, :estado, :subtotal, :impuestos, :descuento,
            :total, :observaciones
        )
        """,
        {
            "numero": "COT-0001",
            "id_cliente": cliente_id,
            "id_usuario": usuario_id,
            "fecha_emision": now,
            "fecha_vencimiento": vencimiento,
            "estado": "aprobada",
            "subtotal": Decimal("458500.00"),
            "impuestos": Decimal("87115.00"),
            "descuento": Decimal("0.00"),
            "total": Decimal("545615.00"),
            "observaciones": "Cotizacion inicial para proyecto de bodega",
        },
    )
    print(f"  Cotizacion creada: COT-0001 (ID: {cotizacion_id})")

    detalles = [
        {
            "id_cotizacion": cotizacion_id,
            "id_producto": productos["Lamina de acero galvanizado"],
            "descripcion": "Lamina de acero galvanizado",
            "cantidad": 10,
            "precio_unitario": Decimal("45000.00"),
            "descuento": Decimal("0.00"),
            "subtotal": Decimal("450000.00"),
        },
        {
            "id_cotizacion": cotizacion_id,
            "id_producto": productos["Tornillo hexagonal 1/4"],
            "descripcion": "Tornillo hexagonal 1/4",
            "cantidad": 10,
            "precio_unitario": Decimal("850.00"),
            "descuento": Decimal("0.00"),
            "subtotal": Decimal("8500.00"),
        },
    ]

    for d in detalles:
        await session.execute(
            text("""
                INSERT INTO detalle_cotizacion (
                    id_cotizacion, id_producto, descripcion, cantidad,
                    precio_unitario, descuento, subtotal
                ) VALUES (
                    :id_cotizacion, :id_producto, :descripcion, :cantidad,
                    :precio_unitario, :descuento, :subtotal
                )
            """),
            d,
        )

    return cotizacion_id


async def seed_venta(session, cliente_id, usuario_id, cotizacion_id, productos):
    venta_id = await insert_one(
        session,
        """
        INSERT INTO orden_venta (
            numero_orden, id_cliente, id_cotizacion, id_usuario,
            fecha_venta, estado, total, observaciones
        ) VALUES (
            :numero, :id_cliente, :id_cotizacion, :id_usuario,
            :fecha_venta, :estado, :total, :observaciones
        )
        """,
        {
            "numero": "OV-0001",
            "id_cliente": cliente_id,
            "id_cotizacion": cotizacion_id,
            "id_usuario": usuario_id,
            "fecha_venta": datetime.now(timezone.utc),
            "estado": "en_proceso",
            "total": Decimal("545615.00"),
            "observaciones": "Orden generada desde cotizacion COT-0001",
        },
    )
    print(f"  Orden de venta creada: OV-0001 (ID: {venta_id})")

    detalles = [
        {
            "id_orden_venta": venta_id,
            "id_producto": productos["Lamina de acero galvanizado"],
            "descripcion": "Lamina de acero galvanizado",
            "cantidad": 10,
            "precio_unitario": Decimal("45000.00"),
            "descuento": Decimal("0.00"),
            "subtotal": Decimal("450000.00"),
        },
        {
            "id_orden_venta": venta_id,
            "id_producto": productos["Tornillo hexagonal 1/4"],
            "descripcion": "Tornillo hexagonal 1/4",
            "cantidad": 10,
            "precio_unitario": Decimal("850.00"),
            "descuento": Decimal("0.00"),
            "subtotal": Decimal("8500.00"),
        },
    ]

    for d in detalles:
        await session.execute(
            text("""
                INSERT INTO detalle_orden_venta (
                    id_orden_venta, id_producto, descripcion, cantidad,
                    precio_unitario, descuento, subtotal
                ) VALUES (
                    :id_orden_venta, :id_producto, :descripcion, :cantidad,
                    :precio_unitario, :descuento, :subtotal
                )
            """),
            d,
        )

    return venta_id


async def seed_compra(session, proveedor_id, usuario_id, productos):
    compra_id = await insert_one(
        session,
        """
        INSERT INTO orden_compra (
            numero_orden, id_proveedor, id_usuario, fecha,
            estado, total, observaciones
        ) VALUES (
            :numero, :id_proveedor, :id_usuario, :fecha,
            :estado, :total, :observaciones
        )
        """,
        {
            "numero": "OC-0001",
            "id_proveedor": proveedor_id,
            "id_usuario": usuario_id,
            "fecha": datetime.now(timezone.utc),
            "estado": "recibida",
            "total": Decimal("450000.00"),
            "observaciones": "Compra de materia prima para stock",
        },
    )
    print(f"  Orden de compra creada: OC-0001 (ID: {compra_id})")

    detalle = {
        "id_orden_compra": compra_id,
        "id_producto": productos["Lamina de acero galvanizado"],
        "descripcion": "Lamina de acero galvanizado",
        "cantidad": 10,
        "costo_unitario": Decimal("45000.00"),
        "descuento": Decimal("0.00"),
        "subtotal": Decimal("450000.00"),
    }

    await session.execute(
        text("""
            INSERT INTO detalle_orden_compra (
                id_orden_compra, id_producto, descripcion, cantidad,
                costo_unitario, descuento, subtotal
            ) VALUES (
                :id_orden_compra, :id_producto, :descripcion, :cantidad,
                :costo_unitario, :descuento, :subtotal
            )
        """),
        detalle,
    )

    return compra_id


async def seed_movimientos(session, usuario_id, productos):
    movimientos = [
        {
            "id_producto": productos["Lamina de acero galvanizado"],
            "tipo": "entrada",
            "cantidad": 50,
            "referencia": "INICIAL-001",
            "nota": "Entrada inicial de laminas al inventario",
        },
        {
            "id_producto": productos["Tornillo hexagonal 1/4"],
            "tipo": "entrada",
            "cantidad": 200,
            "referencia": "INICIAL-002",
            "nota": "Entrada inicial de tornillos",
        },
        {
            "id_producto": productos["Pintura anticorrosiva 1L"],
            "tipo": "entrada",
            "cantidad": 30,
            "referencia": "INICIAL-003",
            "nota": "Entrada inicial de pintura",
        },
        {
            "id_producto": productos["Lamina de acero galvanizado"],
            "tipo": "salida",
            "cantidad": 10,
            "referencia": "OV-0001",
            "nota": "Salida por orden de venta OV-0001",
        },
        {
            "id_producto": productos["Tornillo hexagonal 1/4"],
            "tipo": "salida",
            "cantidad": 10,
            "referencia": "OV-0001",
            "nota": "Salida por orden de venta OV-0001",
        },
        {
            "id_producto": productos["Pintura anticorrosiva 1L"],
            "tipo": "ajuste",
            "cantidad": 2,
            "referencia": "AJUSTE-001",
            "nota": "Ajuste por inventario fisico",
        },
    ]

    for m in movimientos:
        await session.execute(
            text("""
                INSERT INTO movimiento_inventario (
                    id_producto, tipo, cantidad, referencia, id_usuario, nota
                ) VALUES (
                    :id_producto, :tipo, :cantidad, :referencia, :id_usuario, :nota
                )
            """),
            {
                "id_producto": m["id_producto"],
                "tipo": m["tipo"],
                "cantidad": m["cantidad"],
                "referencia": m["referencia"],
                "id_usuario": usuario_id,
                "nota": m["nota"],
            },
        )

    print(f"  {len(movimientos)} movimientos de inventario creados")


async def main():
    async with async_session_factory() as session:
        print("Creando usuarios de prueba...")
        users = await seed_users(session)

        print("Creando clientes...")
        clientes = await seed_clientes(session)

        print("Creando proveedores...")
        proveedores = await seed_proveedores(session)

        print("Creando productos...")
        productos = await seed_productos(session, proveedores)

        print("Creando cotizacion...")
        cotizacion_id = await seed_cotizacion(
            session,
            clientes["900123456"],
            users["ventas"],
            productos,
        )

        print("Creando orden de venta...")
        await seed_venta(
            session,
            clientes["900123456"],
            users["ventas"],
            cotizacion_id,
            productos,
        )

        print("Creando orden de compra...")
        await seed_compra(
            session,
            proveedores["700111222"],
            users["compras"],
            productos,
        )

        print("Creando movimientos de inventario...")
        await seed_movimientos(session, users["bodega"], productos)

        await session.commit()
        print("\nSeed completado exitosamente.")


if __name__ == "__main__":
    asyncio.run(main())
