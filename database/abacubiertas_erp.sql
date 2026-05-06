-- ============================================================
-- Sistema ERP Web - Abacubiertas S.A.
-- Base de datos: MySQL
-- Universidad El Bosque | Ingeniería de Sistemas
-- Autores: Sain Herrera, Juan Camilo Laiton, Fernando Ramírez
-- ============================================================

CREATE DATABASE IF NOT EXISTS abacubiertas_erp
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE abacubiertas_erp;

-- ============================================================
-- MÓDULO: GESTIÓN ADMINISTRATIVA (usuarios del sistema)
-- ============================================================

CREATE TABLE usuario (
  id_usuario     INT           NOT NULL AUTO_INCREMENT,
  nombre         VARCHAR(150)  NOT NULL,
  email          VARCHAR(150)  NOT NULL UNIQUE,
  password_hash  VARCHAR(255)  NOT NULL,
  rol            ENUM(
                   'gerencia',
                   'ventas',
                   'compras',
                   'bodega',
                   'admin'
                 )             NOT NULL DEFAULT 'ventas',
  activo         TINYINT(1)    NOT NULL DEFAULT 1,
  created_at     DATETIME      NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at     DATETIME      NOT NULL DEFAULT CURRENT_TIMESTAMP
                               ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (id_usuario)
) ENGINE=InnoDB;

-- ============================================================
-- MÓDULO: CLIENTES
-- ============================================================

CREATE TABLE cliente (
  id_cliente   INT           NOT NULL AUTO_INCREMENT,
  nombre       VARCHAR(200)  NOT NULL,
  nit_cc       VARCHAR(30)   NOT NULL UNIQUE,
  telefono     VARCHAR(20)            DEFAULT NULL,
  email        VARCHAR(150)           DEFAULT NULL,
  direccion    VARCHAR(300)           DEFAULT NULL,
  activo       TINYINT(1)    NOT NULL DEFAULT 1,
  created_at   DATETIME      NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at   DATETIME      NOT NULL DEFAULT CURRENT_TIMESTAMP
                             ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (id_cliente)
) ENGINE=InnoDB;

-- ============================================================
-- MÓDULO: COMPRAS Y PROVEEDORES
-- ============================================================

CREATE TABLE proveedor (
  id_proveedor      INT           NOT NULL AUTO_INCREMENT,
  nombre            VARCHAR(200)  NOT NULL,
  nit               VARCHAR(30)   NOT NULL UNIQUE,
  contacto          VARCHAR(150)           DEFAULT NULL,
  telefono          VARCHAR(20)            DEFAULT NULL,
  email             VARCHAR(150)           DEFAULT NULL,
  condiciones_pago  VARCHAR(200)           DEFAULT NULL,
  activo            TINYINT(1)    NOT NULL DEFAULT 1,
  created_at        DATETIME      NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at        DATETIME      NOT NULL DEFAULT CURRENT_TIMESTAMP
                                  ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (id_proveedor)
) ENGINE=InnoDB;

-- ============================================================
-- MÓDULO: GESTIÓN DE INVENTARIOS (productos)
-- ============================================================

CREATE TABLE producto (
  id_producto     INT             NOT NULL AUTO_INCREMENT,
  nombre          VARCHAR(200)    NOT NULL,
  descripcion     TEXT                     DEFAULT NULL,
  unidad_medida   VARCHAR(50)     NOT NULL DEFAULT 'unidad',
  precio_unitario DECIMAL(12, 2)  NOT NULL DEFAULT 0.00,
  stock_actual    INT             NOT NULL DEFAULT 0,
  stock_minimo    INT             NOT NULL DEFAULT 0,
  id_proveedor    INT                      DEFAULT NULL,
  activo          TINYINT(1)      NOT NULL DEFAULT 1,
  created_at      DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at      DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP
                                  ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (id_producto),
  CONSTRAINT fk_producto_proveedor
    FOREIGN KEY (id_proveedor)
    REFERENCES proveedor (id_proveedor)
    ON UPDATE CASCADE
    ON DELETE SET NULL
) ENGINE=InnoDB;

-- ============================================================
-- MÓDULO: VENTAS Y COTIZACIONES
-- ============================================================

CREATE TABLE cotizacion (
  id_cotizacion  INT             NOT NULL AUTO_INCREMENT,
  id_cliente     INT             NOT NULL,
  id_usuario     INT             NOT NULL,
  fecha          DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP,
  estado         ENUM(
                   'borrador',
                   'enviada',
                   'aprobada',
                   'rechazada',
                   'vencida'
                 )               NOT NULL DEFAULT 'borrador',
  subtotal       DECIMAL(14, 2)  NOT NULL DEFAULT 0.00,
  impuestos      DECIMAL(14, 2)  NOT NULL DEFAULT 0.00,
  total          DECIMAL(14, 2)  NOT NULL DEFAULT 0.00,
  observaciones  TEXT                     DEFAULT NULL,
  created_at     DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at     DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP
                                 ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (id_cotizacion),
  CONSTRAINT fk_cotizacion_cliente
    FOREIGN KEY (id_cliente)
    REFERENCES cliente (id_cliente)
    ON UPDATE CASCADE
    ON DELETE RESTRICT,
  CONSTRAINT fk_cotizacion_usuario
    FOREIGN KEY (id_usuario)
    REFERENCES usuario (id_usuario)
    ON UPDATE CASCADE
    ON DELETE RESTRICT
) ENGINE=InnoDB;

CREATE TABLE detalle_cotizacion (
  id_detalle      INT             NOT NULL AUTO_INCREMENT,
  id_cotizacion   INT             NOT NULL,
  id_producto     INT             NOT NULL,
  cantidad        INT             NOT NULL DEFAULT 1,
  precio_unitario DECIMAL(12, 2)  NOT NULL,
  subtotal        DECIMAL(14, 2)  NOT NULL,
  PRIMARY KEY (id_detalle),
  CONSTRAINT fk_detcot_cotizacion
    FOREIGN KEY (id_cotizacion)
    REFERENCES cotizacion (id_cotizacion)
    ON UPDATE CASCADE
    ON DELETE CASCADE,
  CONSTRAINT fk_detcot_producto
    FOREIGN KEY (id_producto)
    REFERENCES producto (id_producto)
    ON UPDATE CASCADE
    ON DELETE RESTRICT
) ENGINE=InnoDB;

CREATE TABLE orden_venta (
  id_orden_venta  INT             NOT NULL AUTO_INCREMENT,
  id_cotizacion   INT                      DEFAULT NULL,
  id_cliente      INT             NOT NULL,
  id_usuario      INT             NOT NULL,
  fecha           DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP,
  estado          ENUM(
                    'pendiente',
                    'en_proceso',
                    'entregada',
                    'cancelada'
                  )               NOT NULL DEFAULT 'pendiente',
  total           DECIMAL(14, 2)  NOT NULL DEFAULT 0.00,
  observaciones   TEXT                     DEFAULT NULL,
  created_at      DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at      DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP
                                  ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (id_orden_venta),
  CONSTRAINT fk_ov_cotizacion
    FOREIGN KEY (id_cotizacion)
    REFERENCES cotizacion (id_cotizacion)
    ON UPDATE CASCADE
    ON DELETE SET NULL,
  CONSTRAINT fk_ov_cliente
    FOREIGN KEY (id_cliente)
    REFERENCES cliente (id_cliente)
    ON UPDATE CASCADE
    ON DELETE RESTRICT,
  CONSTRAINT fk_ov_usuario
    FOREIGN KEY (id_usuario)
    REFERENCES usuario (id_usuario)
    ON UPDATE CASCADE
    ON DELETE RESTRICT
) ENGINE=InnoDB;

-- ============================================================
-- MÓDULO: COMPRAS Y PROVEEDORES (órdenes)
-- ============================================================

CREATE TABLE orden_compra (
  id_orden_compra  INT             NOT NULL AUTO_INCREMENT,
  id_proveedor     INT             NOT NULL,
  id_usuario       INT             NOT NULL,
  fecha            DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP,
  estado           ENUM(
                     'borrador',
                     'enviada',
                     'recibida_parcial',
                     'recibida',
                     'cancelada'
                   )               NOT NULL DEFAULT 'borrador',
  total            DECIMAL(14, 2)  NOT NULL DEFAULT 0.00,
  observaciones    TEXT                     DEFAULT NULL,
  created_at       DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at       DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP
                                   ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (id_orden_compra),
  CONSTRAINT fk_oc_proveedor
    FOREIGN KEY (id_proveedor)
    REFERENCES proveedor (id_proveedor)
    ON UPDATE CASCADE
    ON DELETE RESTRICT,
  CONSTRAINT fk_oc_usuario
    FOREIGN KEY (id_usuario)
    REFERENCES usuario (id_usuario)
    ON UPDATE CASCADE
    ON DELETE RESTRICT
) ENGINE=InnoDB;

CREATE TABLE detalle_orden_compra (
  id_detalle_compra  INT             NOT NULL AUTO_INCREMENT,
  id_orden_compra    INT             NOT NULL,
  id_producto        INT             NOT NULL,
  cantidad           INT             NOT NULL DEFAULT 1,
  precio_unitario    DECIMAL(12, 2)  NOT NULL,
  subtotal           DECIMAL(14, 2)  NOT NULL,
  PRIMARY KEY (id_detalle_compra),
  CONSTRAINT fk_detoc_orden
    FOREIGN KEY (id_orden_compra)
    REFERENCES orden_compra (id_orden_compra)
    ON UPDATE CASCADE
    ON DELETE CASCADE,
  CONSTRAINT fk_detoc_producto
    FOREIGN KEY (id_producto)
    REFERENCES producto (id_producto)
    ON UPDATE CASCADE
    ON DELETE RESTRICT
) ENGINE=InnoDB;

-- ============================================================
-- MÓDULO: GESTIÓN DE INVENTARIOS (movimientos)
-- ============================================================

CREATE TABLE movimiento_inventario (
  id_movimiento  INT          NOT NULL AUTO_INCREMENT,
  id_producto    INT          NOT NULL,
  tipo           ENUM(
                   'entrada',
                   'salida',
                   'ajuste'
                 )            NOT NULL,
  cantidad       INT          NOT NULL,
  referencia     VARCHAR(100)          DEFAULT NULL,
  id_usuario     INT          NOT NULL,
  fecha          DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
  nota           TEXT                  DEFAULT NULL,
  PRIMARY KEY (id_movimiento),
  CONSTRAINT fk_mov_producto
    FOREIGN KEY (id_producto)
    REFERENCES producto (id_producto)
    ON UPDATE CASCADE
    ON DELETE RESTRICT,
  CONSTRAINT fk_mov_usuario
    FOREIGN KEY (id_usuario)
    REFERENCES usuario (id_usuario)
    ON UPDATE CASCADE
    ON DELETE RESTRICT
) ENGINE=InnoDB;

-- ============================================================
-- MÓDULO: GESTIÓN ADMINISTRATIVA (reportes)
-- ============================================================

CREATE TABLE reporte (
  id_reporte        INT          NOT NULL AUTO_INCREMENT,
  id_usuario        INT          NOT NULL,
  tipo              ENUM(
                      'ventas',
                      'inventario',
                      'compras',
                      'financiero',
                      'clientes'
                    )            NOT NULL,
  fecha_generacion  DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
  parametros        JSON                  DEFAULT NULL,
  PRIMARY KEY (id_reporte),
  CONSTRAINT fk_reporte_usuario
    FOREIGN KEY (id_usuario)
    REFERENCES usuario (id_usuario)
    ON UPDATE CASCADE
    ON DELETE RESTRICT
) ENGINE=InnoDB;

-- ============================================================
-- ÍNDICES para rendimiento en consultas frecuentes
-- ============================================================

-- Cotizaciones por cliente y estado
CREATE INDEX idx_cotizacion_cliente  ON cotizacion (id_cliente);
CREATE INDEX idx_cotizacion_estado   ON cotizacion (estado);
CREATE INDEX idx_cotizacion_fecha    ON cotizacion (fecha);

-- Órdenes de venta
CREATE INDEX idx_ov_cliente          ON orden_venta (id_cliente);
CREATE INDEX idx_ov_estado           ON orden_venta (estado);

-- Órdenes de compra
CREATE INDEX idx_oc_proveedor        ON orden_compra (id_proveedor);
CREATE INDEX idx_oc_estado           ON orden_compra (estado);

-- Inventario: productos con bajo stock
CREATE INDEX idx_producto_stock      ON producto (stock_actual, stock_minimo);

-- Movimientos por producto y fecha
CREATE INDEX idx_mov_producto_fecha  ON movimiento_inventario (id_producto, fecha);

-- Reportes por usuario y tipo
CREATE INDEX idx_reporte_usuario     ON reporte (id_usuario, tipo);

-- ============================================================
-- TRIGGER: actualizar stock al registrar un movimiento
-- ============================================================

DELIMITER $$

CREATE TRIGGER trg_actualizar_stock
AFTER INSERT ON movimiento_inventario
FOR EACH ROW
BEGIN
  IF NEW.tipo = 'entrada' THEN
    UPDATE producto
    SET stock_actual = stock_actual + NEW.cantidad
    WHERE id_producto = NEW.id_producto;

  ELSEIF NEW.tipo = 'salida' THEN
    UPDATE producto
    SET stock_actual = stock_actual - NEW.cantidad
    WHERE id_producto = NEW.id_producto;

  ELSEIF NEW.tipo = 'ajuste' THEN
    UPDATE producto
    SET stock_actual = NEW.cantidad
    WHERE id_producto = NEW.id_producto;
  END IF;
END$$

DELIMITER ;

-- ============================================================
-- DATOS INICIALES: usuario administrador
-- ============================================================

INSERT INTO usuario (nombre, email, password_hash, rol)
VALUES (
  'Administrador',
  'admin@abacubiertas.com',
  -- Reemplazar con hash bcrypt real antes de producción
  '$2b$12$placeholder_hash_cambiar_antes_de_produccion',
  'admin'
);
