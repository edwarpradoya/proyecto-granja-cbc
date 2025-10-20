document.getElementById("creacionForm").addEventListener("submit", async (e) => {
  e.preventDefault();

  const fullName = document.getElementById("fullName").value.trim();
  const email = document.getElementById("email").value.trim();
  const password = document.getElementById("password").value;

  if (!fullName || !email || !password) {
    alert("Por favor, completa todos los campos.");
    return;
  }

  const data = {
    full_name: fullName,
    email: email,
    password: password,
    role: "user"
  };

  try {
    const res = await fetch("http://localhost:5000/api/register", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(data),
      credentials: "include"
    });

    const result = await res.json();
    if (res.ok) {
      alert("¡Cuenta creada con éxito! Ahora puedes iniciar sesión.");
      window.location.href = "login.html";
    } else {
      if (res.status === 409) {
        alert("Este correo ya está registrado.");
      } else {
        alert(result.error || "Error al registrar.");
      }
    }
  } catch (error) {
    alert("No se pudo conectar con el servidor.");
  }
});