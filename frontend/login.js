document.getElementById("loginForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  const data = {
    email: document.getElementById("email").value,
    password: document.getElementById("password").value
  };

  try {
    const res = await fetch("http://localhost:5000/api/login", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(data),
      credentials: "include"
    });

    const result = await res.json();
    if (res.ok) {
      alert("Bienvenido, rol: " + result.role);
      localStorage.setItem("role", result.role);
      window.location.href = "index.html";
    } else {
      alert(result.error || "Credenciales inválidas");
    }
  } catch (err) {
    alert("No se pudo conectar al servidor. ¿Está corriendo la API?");
  }
});