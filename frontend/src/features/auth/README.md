# auth

Pantallas de acceso (T20): inicio de sesión, registro con aceptación de la política de datos, verificación de correo, recuperación y restablecimiento de contraseña. Los formularios validan con los esquemas Zod de `src/lib/esquemas.ts`. El inicio de sesión pasa por `/api/auth/login`, que guarda los tokens en cookies `httpOnly`.
