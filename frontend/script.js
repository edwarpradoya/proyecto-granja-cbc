const API_BASE = 'http://localhost:5000/api';
let carrito = [];

const apiFetch = (url, options = {}) => {
  return fetch(url, { ...options, credentials: 'include' });
};

const actualizarCarritoUI = () => {
  const carritoDiv = document.getElementById('carrito');
  if (carrito.length === 0) {
    carritoDiv.innerHTML = '<p id="carrito-vacio">Aún no has agregado productos.</p>';
    return;
  }
  const itemsHtml = carrito.map(item => `
    <div class="carrito-item">
      <span>${item.name} × ${item.quantity}</span>
      <span>$${(item.price * item.quantity).toFixed(2)}</span>
    </div>
  `).join('');
  carritoDiv.innerHTML = itemsHtml;
};

const mostrarPanelAdmin = (esAdmin) => {
  document.getElementById('adminPanel').style.display = esAdmin ? 'block' : 'none';
};

const verificarSesionYRol = async () => {
  try {
    const testRes = await apiFetch(`${API_BASE}/products`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ name: 'test', description: 'test', price: 1, stock: 1 })
    });

    if (testRes.status === 403) {
      mostrarPanelAdmin(false);
      return 'user';
    } else if (testRes.ok) {
      const data = await testRes.json();
      await apiFetch(`${API_BASE}/products/${data.id}`, { method: 'DELETE' });
      mostrarPanelAdmin(true);
      return 'admin';
    } else {
      window.location.href = 'login.html';
      return null;
    }
  } catch (e) {
    window.location.href = 'login.html';
    return null;
  }
};

const cargarProductos = async () => {
  try {
    const res = await apiFetch(`${API_BASE}/products`);
    const productos = await res.json();
    const catalogoDiv = document.getElementById('catalogo');
    
    if (!Array.isArray(productos) || productos.length === 0) {
      catalogoDiv.innerHTML = '<p>No hay productos disponibles.</p>';
      return;
    }

    const productosHtml = productos.map(p => `
      <div class="producto-card">
        <h3>${p.name}</h3>
        <p>${p.description || ''}</p>
        <p><strong>$${p.price.toFixed(2)}</strong> (Stock: ${p.stock})</p>
        <button onclick="agregarAlCarrito(${p.id}, '${p.name.replace(/'/g, "\\'")}', ${p.price})">
          Agregar a solicitud
        </button>
      </div>
    `).join('');
    catalogoDiv.innerHTML = productosHtml;
  } catch (err) {
    document.getElementById('catalogo').innerHTML = '<p class="error">Error al cargar productos.</p>';
  }
};

window.agregarAlCarrito = (id, name, price) => {
  const existente = carrito.find(item => item.id === id);
  if (existente) {
    existente.quantity += 1;
  } else {
    carrito.push({ id, name, price, quantity: 1 });
  }
  actualizarCarritoUI();
};

document.getElementById('logoutLink').addEventListener('click', async (e) => {
  e.preventDefault();
  await apiFetch(`${API_BASE}/logout`, { method: 'POST' });
  localStorage.removeItem('role');
  localStorage.removeItem('email');
  window.location.href = 'login.html';
});

document.getElementById('formSolicitud').addEventListener('submit', async (e) => {
  e.preventDefault();
  if (carrito.length === 0) {
    alert('Debes agregar al menos un producto.');
    return;
  }
  const items = carrito.map(item => ({ product_id: item.id, quantity: item.quantity }));
  try {
    const res = await apiFetch(`${API_BASE}/requests`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ items })
    });
    if (res.ok) {
      alert('¡Solicitud enviada con éxito!');
      carrito = [];
      actualizarCarritoUI();
      document.getElementById('formSolicitud').reset();
    } else {
      const result = await res.json();
      alert(result.error || 'Error al enviar.');
    }
  } catch (err) {
    alert('Error de conexión.');
  }
});

document.getElementById('formProducto').addEventListener('submit', async (e) => {
  e.preventDefault();
  const producto = {
    name: document.getElementById('nombre').value.trim(),
    description: document.getElementById('descripcion').value.trim() || null,
    price: parseFloat(document.getElementById('precio').value),
    stock: parseInt(document.getElementById('stock').value)
  };
  if (!producto.name || isNaN(producto.price) || isNaN(producto.stock)) {
    alert('Completa todos los campos.');
    return;
  }
  try {
    const res = await apiFetch(`${API_BASE}/products`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(producto)
    });
    if (res.ok) {
      alert('Producto agregado.');
      document.getElementById('formProducto').reset();
      cargarProductos();
    } else {
      const result = await res.json();
      alert(result.error || 'Error al crear.');
    }
  } catch (err) {
    alert('Error de conexión.');
  }
});

// Iniciar app
(async () => {
  const rol = await verificarSesionYRol();
  if (rol) {
    await cargarProductos();
    actualizarCarritoUI();
  }
})();