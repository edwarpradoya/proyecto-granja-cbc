-- Base de datos de la granja

CREATE TABLE users (
  id SERIAL PRIMARY KEY,
  full_name VARCHAR(150) NOT NULL,
  email VARCHAR(255) UNIQUE NOT NULL,
  phone VARCHAR(30),
  password_hash VARCHAR(255) NOT NULL,
  role VARCHAR(20) DEFAULT 'user',
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE categories (
  id SERIAL PRIMARY KEY,
  name VARCHAR(100) UNIQUE NOT NULL,
  description TEXT
);

CREATE TABLE products (
  id SERIAL PRIMARY KEY,
  name VARCHAR(200) NOT NULL,
  description TEXT,
  price NUMERIC(12,2) NOT NULL,
  stock INTEGER DEFAULT 0,
  category_id INTEGER REFERENCES categories(id) ON DELETE SET NULL,
  main_image_url TEXT
);

CREATE TABLE requests (
  id SERIAL PRIMARY KEY,
  user_id INTEGER REFERENCES users(id) ON DELETE SET NULL,
  status VARCHAR(30) DEFAULT 'pending',
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE request_items (
  id SERIAL PRIMARY KEY,
  request_id INTEGER REFERENCES requests(id) ON DELETE CASCADE,
  product_id INTEGER REFERENCES products(id) ON DELETE SET NULL,
  quantity INTEGER NOT NULL,
  unit_price NUMERIC(12,2) NOT NULL
);

INSERT INTO categories (name, description) VALUES
('Frutas', 'Frutas frescas y orgánicas'),
('Lácteos', 'Productos derivados de la leche'),
('Verduras', 'Verduras frescas de la huerta');

INSERT INTO products (name, description, price, stock, category_id, main_image_url) VALUES
('Manzana Roja', 'Fresca y orgánica', 2000, 100, 1, 'https://via.placeholder.com/150'),
('Leche Entera 1L', 'Leche pasteurizada', 4500, 50, 2, 'https://via.placeholder.com/150'),
('Zanahoria', 'Verdura fresca de la huerta', 1200, 200, 3, 'https://via.placeholder.com/150');
