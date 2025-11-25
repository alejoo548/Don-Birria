-- Don Birria Restaurant - Database Schema
-- Ejecuta este script para crear las tablas necesarias

CREATE DATABASE IF NOT EXISTS donbirriadb CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE donbirriadb;

-- Tabla de usuarios
CREATE TABLE IF NOT EXISTS usuarios (
    id_usuario INT AUTO_INCREMENT PRIMARY KEY,
    nombre VARCHAR(50) NOT NULL,
    apellido VARCHAR(50) NOT NULL,
    nombre_usuario VARCHAR(25) UNIQUE NOT NULL,
    correo VARCHAR(100) UNIQUE NOT NULL,
    fecha_nacimiento DATE,
    password VARCHAR(255),
    rol ENUM('admin', 'usuario') DEFAULT 'usuario',
    estado ENUM('active', 'suspended') DEFAULT 'active',
    tipo_registro ENUM('normal', 'google') DEFAULT 'normal',
    fecha_registro TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_nombre_usuario (nombre_usuario),
    INDEX idx_correo (correo)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Tabla de platillos
CREATE TABLE IF NOT EXISTS platillos (
    id_platillo INT AUTO_INCREMENT PRIMARY KEY,
    nombre_platillo VARCHAR(100) NOT NULL,
    descripcion TEXT,
    precio DECIMAL(10, 2) NOT NULL,
    categoria VARCHAR(50),
    imagen_url VARCHAR(255),
    fecha_creacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_categoria (categoria)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Tabla de órdenes
CREATE TABLE IF NOT EXISTS ordenes (
    id_orden INT AUTO_INCREMENT PRIMARY KEY,
    id_usuario INT NOT NULL,
    total DECIMAL(10, 2) NOT NULL,
    estado ENUM('pendiente', 'exitoso', 'cancelado') DEFAULT 'pendiente',
    metodo_pago VARCHAR(50),
    paypal_order_id VARCHAR(100),
    paypal_payer_id VARCHAR(100),
    fecha_creacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (id_usuario) REFERENCES usuarios(id_usuario) ON DELETE CASCADE,
    INDEX idx_usuario (id_usuario),
    INDEX idx_estado (estado),
    INDEX idx_paypal_order (paypal_order_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Tabla de detalle de órdenes
CREATE TABLE IF NOT EXISTS detalle_orden (
    id_detalle INT AUTO_INCREMENT PRIMARY KEY,
    id_orden INT NOT NULL,
    id_platillo INT,
    nombre_platillo VARCHAR(100) NOT NULL,
    cantidad INT NOT NULL,
    precio_unitario DECIMAL(10, 2) NOT NULL,
    subtotal DECIMAL(10, 2) NOT NULL,
    FOREIGN KEY (id_orden) REFERENCES ordenes(id_orden) ON DELETE CASCADE,
    FOREIGN KEY (id_platillo) REFERENCES platillos(id_platillo) ON DELETE SET NULL,
    INDEX idx_orden (id_orden)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Tabla de carrusel
CREATE TABLE IF NOT EXISTS carrusel (
    id INT AUTO_INCREMENT PRIMARY KEY,
    titulo VARCHAR(100) NOT NULL,
    subtitulo VARCHAR(200),
    imagen_url VARCHAR(255) NOT NULL,
    fecha_creacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Tabla de mensajes de contacto
CREATE TABLE IF NOT EXISTS contact_messages (
    id_message INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT,
    name VARCHAR(60) NOT NULL,
    email VARCHAR(100) NOT NULL,
    subject VARCHAR(120) NOT NULL,
    message TEXT NOT NULL,
    status ENUM('pending', 'replied') DEFAULT 'pending',
    sent_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES usuarios(id_usuario) ON DELETE SET NULL,
    INDEX idx_status (status),
    INDEX idx_user (user_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Insertar usuario administrador por defecto
-- Usuario: admin, Contraseña: Admin123
INSERT INTO usuarios (nombre, apellido, nombre_usuario, correo, password, rol, tipo_registro)
VALUES ('Admin', 'User', 'admin', 'admin@donbirria.com', 
'6ca13d52ca70c883e0f0bb101e425a89e8624de51db2d2392593af6a84118090', 'admin', 'normal')
ON DUPLICATE KEY UPDATE nombre=nombre;

-- Insertar algunos platillos de ejemplo
INSERT INTO platillos (nombre_platillo, descripcion, precio, categoria) VALUES
('Birria Tacos', 'Deliciosos tacos de birria con consomé', 12.99, 'Tacos'),
('Quesabirria', 'Quesadilla rellena de birria con queso fundido', 14.99, 'Specialties'),
('Consomé de Birria', 'Caldo tradicional de birria', 8.99, 'Main Courses'),
('Torta de Birria', 'Torta mexicana con birria y frijoles', 11.99, 'Main Courses'),
('Horchata', 'Bebida tradicional de arroz', 3.99, 'Drinks'),
('Flan Napolitano', 'Postre tradicional mexicano', 5.99, 'Desserts')
ON DUPLICATE KEY UPDATE nombre_platillo=nombre_platillo;

-- Crear carpetas necesarias (esto debe hacerse manualmente en el sistema de archivos)
-- static/uploads/platillos/
-- static/uploads/carousel/

SELECT 'Base de datos creada exitosamente!' as mensaje;
