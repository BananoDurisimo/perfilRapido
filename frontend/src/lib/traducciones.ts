/**
 * Diccionario español → inglés de la interfaz. La clave es la frase en español tal como
 * está en el código o como la envía la API. `traducciones.test.ts` comprueba que no
 * falte ninguna.
 */
export const INGLES: Record<string, string> = {
  // --- Navegación y elementos comunes ---
  "Navegación principal": "Main navigation",
  Acceso: "Access",
  "Iniciar sesión": "Sign in",
  "Crear cuenta": "Create account",
  "Cerrar sesión": "Sign out",
  "Saliendo…": "Signing out…",
  "Cargando…": "Loading…",
  "Error:": "Error:",
  "Listo:": "Done:",
  "Aviso:": "Notice:",
  "Cambiar a tema oscuro": "Switch to dark theme",
  "Cambiar a tema claro": "Switch to light theme",
  "Portal del candidato": "Candidate portal",
  "Panel del reclutador": "Recruiter dashboard",
  "Panel del administrador": "Administrator dashboard",
  "PerfilRápido · El análisis con IA es un apoyo; la decisión siempre es humana.":
    "PerfilRápido · AI analysis is only a support; the decision is always human.",
  "Guardando…": "Saving…",
  "Guardar cambios": "Save changes",
  "Guardamos los cambios.": "Changes saved.",
  "Guardamos sus cambios.": "Your changes were saved.",
  Cancelar: "Cancel",
  Editar: "Edit",
  Eliminar: "Delete",
  "Eliminando…": "Deleting…",
  Quitar: "Remove",
  Todos: "All",
  Todas: "All",
  Estado: "Status",
  Fecha: "Date",
  Acciones: "Actions",

  // --- Página de inicio ---
  Características: "Features",
  "Análisis con IA, decisión humana": "AI analysis, human decision",
  "Selección de personal más rápida, justa y explicada.":
    "Faster, fairer and explained recruitment.",
  "Postúlate a vacantes con tu hoja de vida. El reclutador revisa cada postulación con un análisis anonimizado y explicado; la decisión siempre es humana.":
    "Apply to job openings with your CV. The recruiter reviews each application with an anonymized, explained analysis; the decision is always human.",
  "Crear cuenta de candidato": "Create candidate account",
  "Vacantes recientes": "Recent job openings",
  "Cree su cuenta gratis y postúlese con su hoja de vida.":
    "Create your free account and apply with your CV.",
  "Regístrese para postularse": "Sign up to apply",
  "Vacantes anteriores": "Previous job openings",
  "Vacantes siguientes": "Next job openings",
  "Cargando vacantes": "Loading job openings",
  "Cómo funciona": "How it works",
  "Paso {numero}": "Step {numero}",
  "Cargue su hoja de vida": "Upload your CV",
  "PDF o DOCX. Extraemos su perfil profesional y descartamos los datos sensibles.":
    "PDF or DOCX. We extract your professional profile and discard sensitive data.",
  "Postúlese a vacantes": "Apply to job openings",
  "Busque por cargo o habilidad y postúlese con un clic. Siga el estado en un solo lugar.":
    "Search by position or skill and apply with one click. Track the status in one place.",
  "Revisión explicada": "Explained review",
  "El reclutador ve un análisis con criterios claros y decide. Nunca decide el sistema.":
    "The recruiter sees an analysis with clear criteria and decides. The system never decides.",
  "Para candidatos": "For candidates",
  "Cree su cuenta, cargue su hoja de vida y postúlese a vacantes. Vea el estado de cada postulación en un solo lugar.":
    "Create your account, upload your CV and apply to job openings. See the status of every application in one place.",
  "Para reclutadores": "For recruiters",
  "Publique vacantes y revise cada postulación con un análisis explicado. La decisión siempre es suya.":
    "Publish job openings and review each application with an explained analysis. The decision is always yours.",
  "Privacidad primero": "Privacy first",
  "El análisis usa el perfil anonimizado, sin datos de contacto ni atributos protegidos, conforme a la Ley 1581.":
    "The analysis uses the anonymized profile, without contact details or protected attributes, in compliance with Law 1581.",
  "3 postulaciones · ordenadas por fecha": "3 applications · sorted by date",
  "Explicación:": "Explanation:",
  "cumple SQL y Power BI; tiene 3 años de experiencia frente a 2 requeridos.":
    "meets SQL and Power BI; has 3 years of experience versus 2 required.",
  "Decisión humana": "Human decision",
  "¿Listo para postularte?": "Ready to apply?",
  "Cree su cuenta gratis, cargue su hoja de vida y empiece a postularse hoy.":
    "Create your free account, upload your CV and start applying today.",
  "Crear mi cuenta": "Create my account",
  "© PerfilRápido. Apoyo a la selección con decisión humana.":
    "© PerfilRápido. Recruitment support with human decisions.",
  "Política de tratamiento de datos": "Data processing policy",

  // --- Acceso ---
  "Selección más rápida, justa y explicada.": "Faster, fairer and explained recruitment.",
  "Cargue su hoja de vida una vez y postúlese en segundos.":
    "Upload your CV once and apply in seconds.",
  "Análisis anonimizado: sin datos de contacto ni atributos protegidos.":
    "Anonymized analysis: no contact details or protected attributes.",
  "Cada decisión la toma una persona, nunca el sistema.":
    "Every decision is made by a person, never by the system.",
  "Tratamiento de datos conforme a la Ley 1581 de 2012.":
    "Data processing in compliance with Law 1581 of 2012 (Colombia).",
  "Sus datos se tratan según la Ley 1581 de 2012.":
    "Your data is processed under Law 1581 of 2012 (Colombia).",
  "Política de datos": "Data policy",
  "Volver al inicio": "Back to home",
  "Volver al inicio de sesión": "Back to sign in",
  "Volver al registro": "Back to sign up",
  "Correo electrónico": "Email",
  Contraseña: "Password",
  "Confirmar contraseña": "Confirm password",
  "Mínimo 8 caracteres.": "At least 8 characters.",
  Ingresar: "Sign in",
  "Ingresando…": "Signing in…",
  "¿Olvidó su contraseña?": "Forgot your password?",
  "¿Busca empleo?": "Looking for a job?",
  "Cree su cuenta de candidato": "Create your candidate account",
  "Reenviar el enlace de verificación": "Resend the verification link",
  "Acceso rápido de demostración": "Quick demo access",
  "Cuentas ficticias para recorrer el aplicativo.": "Fictional accounts to explore the app.",
  Reclutadores: "Recruiters",
  Candidatos: "Candidates",
  "Ingresar como {nombre}": "Sign in as {nombre}",
  "Analista de datos": "Data analyst",
  "Backend Python": "Python backend",
  "Diseño UX/UI": "UX/UI design",
  Contabilidad: "Accounting",
  "Frontend React": "React frontend",
  Administrativo: "Administrative",
  "Nombre completo": "Full name",
  "Autorizo el tratamiento de mis datos personales según la":
    "I authorize the processing of my personal data under the",
  "política de tratamiento de datos": "data processing policy",
  "(Ley 1581 de 2012).": "(Law 1581 of 2012, Colombia).",
  "Creando cuenta…": "Creating account…",
  "¿Ya tiene cuenta?": "Already have an account?",
  "Inicie sesión": "Sign in",
  "Revise su correo": "Check your email",
  "Debe verificar su correo antes de ingresar. ¿No le llegó?":
    "You must verify your email before signing in. Didn't get it?",
  "Solicitar un nuevo enlace": "Request a new link",
  "Ir a iniciar sesión": "Go to sign in",
  "Verificando su correo…": "Verifying your email…",
  "Correo verificado": "Email verified",
  "Su cuenta está activa.": "Your account is active.",
  "Verificar correo": "Verify email",
  "Escriba su correo y le enviaremos un nuevo enlace de verificación.":
    "Enter your email and we will send you a new verification link.",
  "Reenviar enlace": "Resend link",
  "Enviar enlace": "Send link",
  "Enviando…": "Sending…",
  "Recuperar contraseña": "Recover password",
  "Escriba el correo de su cuenta. Si está registrado, le enviaremos un enlace para elegir una nueva contraseña. El enlace vence en 1 hora.":
    "Enter your account email. If it is registered, we will send you a link to choose a new password. The link expires in 1 hour.",
  "Restablecer contraseña": "Reset password",
  "El enlace no es válido.": "The link is not valid.",
  "Contraseña actualizada": "Password updated",
  "Ya puede iniciar sesión con su nueva contraseña.": "You can now sign in with your new password.",
  "Nueva contraseña": "New password",
  "Guardar contraseña": "Save password",

  // --- Política de datos ---
  "Política de tratamiento de datos personales": "Personal data processing policy",
  "Versión 1.1 · Ley 1581 de 2012": "Version 1.1 · Law 1581 of 2012 (Colombia)",
  Finalidad: "Purpose",
  "PerfilRápido trata sus datos para gestionar su cuenta, analizar su perfil profesional frente a las vacantes a las que se postula y permitir que el reclutador revise su postulación. El análisis es solo un apoyo: la decisión siempre la toma una persona.":
    "PerfilRápido processes your data to manage your account, analyze your professional profile against the job openings you apply to and let the recruiter review your application. The analysis is only a support: the decision is always made by a person.",
  "Datos que tratamos": "Data we process",
  "Nombre, correo, teléfono, contraseña (solo como hash), formación académica, experiencia laboral, certificaciones y habilidades. No pedimos ni guardamos origen étnico, color de piel, género, identidad u orientación sexual, edad, estado civil, embarazo, religión, opinión política, discapacidad, nacionalidad, fotografía ni dirección de residencia; si aparecen en su hoja de vida, se eliminan antes de guardar su perfil.":
    "Name, email, phone, password (only as a hash), education, work experience, certifications and skills. We do not ask for or store ethnic origin, skin color, gender, sexual identity or orientation, age, marital status, pregnancy, religion, political opinion, disability, nationality, photograph or home address; if they appear in your CV, they are removed before your profile is saved.",
  "Hoja de vida y análisis con IA": "CV and AI analysis",
  "El archivo original de su hoja de vida se elimina apenas se extrae la información. Para el análisis se envía al proveedor de IA (Anthropic) solo su información profesional, sin sus datos de contacto, sin su nombre y sin atributos protegidos. El proveedor no usa esos datos para entrenar modelos.":
    "The original CV file is deleted as soon as its information is extracted. For the analysis, only your professional information is sent to the AI provider (Anthropic), without your contact details, your name or protected attributes. The provider does not use that data to train models.",
  "Sus derechos": "Your rights",
  'Puede consultar, actualizar y rectificar sus datos desde "Mi perfil" y eliminar su cuenta en cualquier momento. Sus datos se eliminan también a los 12 meses de inactividad (sin iniciar sesión, editar su perfil ni postularse). Cada consulta, modificación y eliminación queda registrada en auditoría.':
    'You can view, update and correct your data from "My profile" and delete your account at any time. Your data is also deleted after 12 months of inactivity (without signing in, editing your profile or applying). Every view, change and deletion is recorded in the audit log.',
  Seguridad: "Security",
  "Usamos conexión cifrada (HTTPS), contraseñas con hash, acceso por rol y cifrado de la base de datos. Los correos de verificación, de recuperación y de resultado de sus postulaciones se envían con Brevo, que recibe su nombre, su correo y, en el resultado, el cargo y los datos del encuentro. Nunca recibe su hoja de vida.":
    "We use an encrypted connection (HTTPS), hashed passwords, role-based access and database encryption. Verification, recovery and application result emails are sent with Brevo, which receives your name, your email and, for results, the job title and the meeting details. It never receives your CV.",

  // --- Vacantes (candidato) ---
  Vacantes: "Job openings",
  Vacante: "Job opening",
  "Vacantes publicadas": "Published job openings",
  "Explore las oportunidades disponibles y postúlese con su hoja de vida.":
    "Explore the available opportunities and apply with your CV.",
  "Buscar por palabra clave": "Search by keyword",
  "Cargo, habilidad o palabra clave": "Position, skill or keyword",
  Buscar: "Search",
  "Lista de vacantes": "List of job openings",
  "Información de la vacante": "Job opening details",
  "No hay vacantes publicadas que coincidan con “{busqueda}”.":
    "No published job openings match “{busqueda}”.",
  "Por ahora no hay vacantes publicadas.": "There are no published job openings right now.",
  "Volver a las vacantes": "Back to job openings",
  "La vacante no existe.": "The job opening does not exist.",
  "Publicada el {fecha}": "Published on {fecha}",
  Resumen: "Summary",
  Descripción: "Description",
  "Habilidades necesarias": "Required skills",
  "Formación requerida": "Required education",
  "Experiencia requerida": "Required experience",
  "No especificado": "Not specified",
  "No especificada": "Not specified",
  "No especificadas": "Not specified",
  Salario: "Salary",
  "Tipo de contrato": "Contract type",
  Tiempo: "Schedule",
  Modalidad: "Work mode",
  "Término indefinido": "Permanent",
  "Término fijo": "Fixed term",
  "Obra o labor": "Project-based",
  "Prestación de servicios": "Independent contractor",
  Aprendizaje: "Apprenticeship",
  "Tiempo completo": "Full time",
  "Medio tiempo": "Part time",
  "Por horas": "Hourly",
  Presencial: "On-site",
  Híbrido: "Hybrid",
  Remoto: "Remote",
  Postularme: "Apply",
  "Enviando postulación…": "Sending application…",
  "Te postulaste a esta vacante. Puedes seguir su estado en":
    "You applied to this job opening. You can track its status in",
  "Cargar mi hoja de vida": "Upload my CV",
  "Ver mis postulaciones": "View my applications",
  "Ninguna relevante para esta vacante.": "None relevant to this job opening.",

  // --- Postulaciones y perfil (candidato) ---
  "Mis postulaciones": "My applications",
  "Siga el estado de cada vacante a la que se ha postulado.":
    "Track the status of every job opening you applied to.",
  "Aún no se ha postulado.": "You haven't applied yet.",
  "Ver vacantes publicadas": "View published job openings",
  Recibida: "Received",
  "En revisión": "Under review",
  Seleccionada: "Selected",
  "No seleccionada": "Not selected",
  "Mi perfil": "My profile",
  "Su hoja de vida y los datos profesionales que verá el reclutador.":
    "Your CV and the professional details the recruiter will see.",
  "Cargue su hoja de vida para poder postularse a vacantes.":
    "Upload your CV to apply to job openings.",
  "Hoja de vida": "CV",
  "PDF o DOCX de máximo 5 MB. Extraemos su información profesional y eliminamos el archivo; no guardamos datos como edad, estado civil, religión o dirección.":
    "PDF or DOCX, up to 5 MB. We extract your professional information and delete the file; we do not store data such as age, marital status, religion or address.",
  "Procesamos su hoja de vida. Revise sus datos abajo.":
    "We processed your CV. Check your details below.",
  "Seleccionar archivo": "Choose file",
  "Cargar hoja de vida": "Upload CV",
  "Procesando hoja de vida…": "Processing CV…",
  "Mis datos profesionales": "My professional details",
  "Revise y corrija la información que extrajimos de su hoja de vida.":
    "Check and correct the information we extracted from your CV.",
  "Encontramos texto oculto o instrucciones en su hoja de vida. Lo excluimos del análisis y el reclutador revisará su perfil.":
    "We found hidden text or instructions in your CV. We excluded them from the analysis and the recruiter will review your profile.",
  Teléfono: "Phone",
  Formación: "Education",
  Experiencia: "Experience",
  Certificaciones: "Certifications",
  Habilidades: "Skills",
  "Separadas por comas. Ejemplo: Python, SQL, Excel avanzado.":
    "Separated by commas. Example: Python, SQL, advanced Excel.",
  "Eliminar mi cuenta": "Delete my account",
  "Se borran su perfil, sus postulaciones y sus análisis. Esta acción no se puede deshacer.":
    "Your profile, applications and analyses are deleted. This action cannot be undone.",
  "Contraseña actual": "Current password",
  "Entiendo que se eliminarán todos mis datos.": "I understand that all my data will be deleted.",
  "Marque la casilla para confirmar que desea eliminar su cuenta.":
    "Check the box to confirm that you want to delete your account.",

  // --- Reclutador ---
  "Estado general de sus vacantes, postulaciones y análisis.":
    "Overall status of your job openings, applications and analyses.",
  Publicadas: "Published",
  Borradores: "Drafts",
  Cerradas: "Closed",
  "Gestionar vacantes": "Manage job openings",
  Postulaciones: "Applications",
  Análisis: "Analysis",
  "Coincidencia alta": "High match",
  "Coincidencia media": "Medium match",
  "Coincidencia baja": "Low match",
  Pendientes: "Pending",
  "Con error (reintentables)": "Failed (can be retried)",
  "Perfiles para revisar": "Profiles to review",
  "El análisis es un apoyo: la decisión sobre cada postulación es suya.":
    "The analysis is a support: the decision on each application is yours.",
  "Mis vacantes": "My job openings",
  "Cree, publique y cierre vacantes, y revise sus postulaciones.":
    "Create, publish and close job openings, and review their applications.",
  "Nueva vacante": "New job opening",
  "La vacante se crea como borrador; los candidatos la ven cuando la publique.":
    "The job opening is created as a draft; candidates see it once you publish it.",
  "Volver a mis vacantes": "Back to my job openings",
  "Ver postulaciones": "View applications",
  "Ver postulaciones de esta vacante": "View applications for this job opening",
  "Una vacante cerrada no se modifica; vuelva a publicarla.":
    "A closed job opening cannot be edited; publish it again.",
  "No hay vacantes en este estado.": "There are no job openings with this status.",
  Borrador: "Draft",
  Publicada: "Published",
  Cerrada: "Closed",
  Publicar: "Publish",
  "Volver a publicar": "Publish again",
  "Cerrar vacante": "Close job opening",
  "Eliminar borrador": "Delete draft",
  '¿Eliminar el borrador "{cargo}"?': 'Delete the draft "{cargo}"?',
  Cargo: "Position",
  "Resumen de la oferta": "Offer summary",
  "$3.000.000 mensuales": "$3,000,000 per month",
  "Sin especificar": "Not specified",
  "Habilidades requeridas": "Required skills",
  "Habilidad {numero}": "Skill {numero}",
  "Nivel (opcional)": "Level (optional)",
  "Quitar habilidad {numero}": "Remove skill {numero}",
  "Agregar habilidad": "Add skill",
  "Crear vacante (borrador)": "Create job opening (draft)",
  "Volver a la vacante": "Back to the job opening",
  "Nivel de coincidencia": "Match level",
  Alta: "High",
  Media: "Medium",
  Baja: "Low",
  "No hay postulaciones con estos filtros.": "No applications match these filters.",
  "Postulaciones de la vacante": "Applications for the job opening",
  Candidato: "Candidate",
  Perfil: "Profile",
  "Sin análisis": "No analysis",
  "En proceso": "In progress",
  "Con error": "Failed",
  Completado: "Completed",
  "Revisar perfil": "Review profile",
  "Ver revisión": "View review",
  "Ver revisión de {nombre}": "View review of {nombre}",
  "Revisar postulación": "Review application",
  "Volver a las postulaciones": "Back to applications",
  "Postulación a {cargo}": "Application for {cargo}",
  "La hoja de vida tenía texto oculto o instrucciones para la IA. Se excluyeron del análisis; revise el perfil con atención.":
    "The CV had hidden text or instructions for the AI. They were excluded from the analysis; review the profile carefully.",
  "Estado de la postulación": "Application status",
  "Guardar estado": "Save status",
  "Estado actualizado.": "Status updated.",
  "Perfil del candidato": "Candidate profile",
  Correo: "Email",
  "No registrado": "Not provided",
  "Análisis del perfil": "Profile analysis",
  "Generado con IA sobre el perfil anonimizado. Es un apoyo: la decisión es suya.":
    "Generated with AI from the anonymized profile. It is a support: the decision is yours.",
  "El análisis está en proceso. Esta página se actualiza sola.":
    "The analysis is in progress. This page refreshes by itself.",
  "El análisis no se pudo completar. Puede reintentarlo.":
    "The analysis could not be completed. You can retry it.",
  "Habilidades detectadas": "Detected skills",
  "Explicación de los criterios": "Explanation of the criteria",
  "Reintentar análisis": "Retry analysis",
  "Reintentando…": "Retrying…",

  // --- Administrador ---
  Usuarios: "Users",
  "Cree cuentas para el equipo de selección y administre el acceso.":
    "Create accounts for the recruitment team and manage access.",
  "Nuevo usuario interno": "New internal user",
  Nombre: "Name",
  "Contraseña inicial": "Initial password",
  "Nueva contraseña (opcional)": "New password (optional)",
  Rol: "Role",
  Reclutador: "Recruiter",
  Administrador: "Administrator",
  "Crear usuario": "Create user",
  Cuentas: "Accounts",
  Activo: "Active",
  Inactivo: "Inactive",
  "Pendiente de verificación": "Pending verification",
  "No hay cuentas con estos filtros.": "No accounts match these filters.",
  Reactivar: "Reactivate",
  Desactivar: "Deactivate",
  "Se creó la cuenta de {nombre}.": "The account of {nombre} was created.",
  "Se eliminó la cuenta de {nombre}.": "The account of {nombre} was deleted.",
  "Cuenta de {nombre} desactivada.": "Account of {nombre} deactivated.",
  "Cuenta de {nombre} reactivada.": "Account of {nombre} reactivated.",
  "¿Eliminar la cuenta de {nombre}? Se borrarán sus datos y no se puede deshacer.":
    "Delete the account of {nombre}? Its data will be erased and this cannot be undone.",
  Auditoría: "Audit log",
  "Quién consultó, creó, modificó o eliminó datos de candidatos, y cuándo. Los registros no incluyen datos personales.":
    "Who viewed, created, changed or deleted candidate data, and when. The records do not include personal data.",
  Operación: "Operation",
  Consulta: "View",
  Creación: "Creation",
  Modificación: "Change",
  Eliminación: "Deletion",
  "Eliminación por inactividad": "Deletion due to inactivity",
  Elemento: "Item",
  "candidato:12": "candidato:12",
  Desde: "From",
  Hasta: "To",
  Filtrar: "Filter",
  "No hay registros con estos filtros.": "No records match these filters.",
  "Registros de auditoría": "Audit records",
  Usuario: "User",
  "Sistema o cuenta eliminada": "System or deleted account",
  Paginación: "Pagination",
  Anterior: "Previous",
  Siguiente: "Next",
  "Página {pagina} de {paginas} ({total} registros)":
    "Page {pagina} of {paginas} ({total} records)",

  // --- Validación de formularios ---
  "Escriba su correo.": "Enter your email.",
  "El correo es demasiado largo.": "The email is too long.",
  "Escriba un correo válido.": "Enter a valid email.",
  "La contraseña debe tener al menos 8 caracteres.":
    "The password must be at least 8 characters long.",
  "La contraseña no puede superar 128 caracteres.": "The password cannot exceed 128 characters.",
  "Escriba su contraseña.": "Enter your password.",
  "Escriba su nombre.": "Enter your name.",
  "El nombre es demasiado largo.": "The name is too long.",
  "Debe aceptar la política de tratamiento de datos para crear la cuenta.":
    "You must accept the data processing policy to create the account.",
  "Las contraseñas no coinciden.": "The passwords do not match.",
  "Escriba el cargo.": "Enter the position.",
  "La descripción debe tener al menos 10 caracteres.":
    "The description must be at least 10 characters long.",
  "Máximo 50 requisitos.": "Maximum 50 requirements.",
  "Máximo 100 caracteres.": "Maximum 100 characters.",
  "Escriba el nombre.": "Enter the name.",
  "Seleccione un rol.": "Select a role.",
  "Solo se admiten hojas de vida en PDF o DOCX.": "Only PDF or DOCX CVs are accepted.",
  "La hoja de vida no puede superar 5 MB.": "The CV cannot exceed 5 MB.",
  "El archivo está vacío.": "The file is empty.",

  // --- Mensajes de la API y de conexión ---
  "No se pudo completar la operación. Intente de nuevo.":
    "The operation could not be completed. Try again.",
  "No hay conexión con el servidor.": "There is no connection to the server.",
  "No se pudo conectar con el servidor. Intente de nuevo en unos minutos.":
    "Could not connect to the server. Try again in a few minutes.",
  "El recurso solicitado no existe.": "The requested resource does not exist.",
  "La solicitud no se originó en este sitio.": "The request did not come from this site.",
  "La solicitud no es válida.": "The request is not valid.",
  "El método no está permitido para este recurso.": "The method is not allowed for this resource.",
  "El contenido enviado es demasiado grande.": "The submitted content is too large.",
  "Los datos enviados no son válidos.": "The submitted data is not valid.",
  "Ocurrió un error inesperado. Intente de nuevo más tarde.":
    "An unexpected error occurred. Try again later.",
  "Demasiados intentos. Intente de nuevo más tarde.": "Too many attempts. Try again later.",
  "Debe iniciar sesión.": "You must sign in.",
  "No tiene permiso para realizar esta acción.": "You do not have permission for this action.",
  "La sesión venció. Inicie sesión de nuevo.": "Your session expired. Sign in again.",
  "El correo o la contraseña no son válidos.": "The email or password is not valid.",
  "La cuenta está desactivada.": "The account is deactivated.",
  "Debe verificar su correo antes de ingresar. Puede solicitar un nuevo enlace.":
    "You must verify your email before signing in. You can request a new link.",
  "Ya existe una cuenta con ese correo.": "An account with that email already exists.",
  "Para crear la cuenta debe aceptar la política de tratamiento de datos.":
    "To create the account you must accept the data processing policy.",
  "El enlace no es válido, ya se usó o venció. Puede solicitar uno nuevo.":
    "The link is not valid, was already used or expired. You can request a new one.",
  "No se pudo enviar el correo. Intente de nuevo en unos minutos.":
    "The email could not be sent. Try again in a few minutes.",
  "El usuario no existe.": "The user does not exist.",
  "Cuenta creada. Revisa tu correo para verificarla.":
    "Account created. Check your email to verify it.",
  "Cuenta creada, pero no se pudo enviar el correo. Solicita el reenvío.":
    "Account created, but the email could not be sent. Request it again.",
  "Correo verificado. Ya puedes iniciar sesión.": "Email verified. You can now sign in.",
  "Si la cuenta existe y está pendiente, enviamos un nuevo enlace.":
    "If the account exists and is pending, we sent a new link.",
  "Si el correo está registrado, enviamos un enlace para restablecer la contraseña.":
    "If the email is registered, we sent a link to reset the password.",
  "Contraseña actualizada. Ya puedes iniciar sesión.": "Password updated. You can now sign in.",
  "Los datos de un candidato los gestiona el propio candidato; el administrador solo puede desactivar o reactivar la cuenta.":
    "Candidates manage their own data; the administrator can only deactivate or reactivate the account.",
  "No puede quitarse el rol de administrador.": "You cannot remove your own administrator role.",
  "No puede desactivar su propia cuenta.": "You cannot deactivate your own account.",
  "No puede eliminar su propia cuenta.": "You cannot delete your own account.",
  "Este reclutador tiene vacantes; desactive la cuenta en lugar de eliminarla.":
    "This recruiter has job openings; deactivate the account instead of deleting it.",
  "Solo se crean cuentas de administrador o reclutador; los candidatos se registran por su cuenta.":
    "Only administrator or recruiter accounts can be created; candidates sign up by themselves.",
  "No se pudo completar el análisis. Puede reintentarlo.":
    "The analysis could not be completed. You can retry it.",
  "El análisis devolvió un resultado inválido. Puede reintentarlo.":
    "The analysis returned an invalid result. You can retry it.",
  "La postulación no tiene análisis.": "The application has no analysis.",
  "Solo se reintenta un análisis pendiente o con error.":
    "Only a pending or failed analysis can be retried.",
  "No se pudo leer la hoja de vida. Verifique que el archivo no esté dañado ni protegido con contraseña.":
    "The CV could not be read. Check that the file is not damaged or password protected.",
  "La extensión del archivo no coincide con su contenido. Cargue el PDF o DOCX original.":
    "The file extension does not match its content. Upload the original PDF or DOCX.",
  "No se encontró el perfil del candidato.": "The candidate profile was not found.",
  "Ya te postulaste a esta vacante.": "You already applied to this job opening.",
  "Carga tu hoja de vida antes de postularte a una vacante.":
    "Upload your CV before applying to a job opening.",
  "La vacante no está publicada o ya se cerró.":
    "The job opening is not published or is already closed.",
  "La postulación no existe.": "The application does not exist.",
  "La vacante no existe o no está disponible.":
    "The job opening does not exist or is not available.",
  "Una vacante cerrada no se modifica; publíquela de nuevo.":
    "A closed job opening cannot be edited; publish it again.",
  "La vacante ya está publicada.": "The job opening is already published.",
  "Solo se cierra una vacante publicada.": "Only a published job opening can be closed.",
  "Solo se eliminan borradores. Una vacante publicada se cierra para conservar sus postulaciones.":
    "Only drafts can be deleted. A published job opening is closed to keep its applications.",
  "Ir a mi panel": "My dashboard",
  "Buscar vacantes": "Find jobs",
  "Continúe donde lo dejó": "Pick up where you left off",
  "Su sesión está abierta. Vuelva a su panel cuando quiera.":
    "You are signed in. Go back to your dashboard whenever you like.",
  "Cerrando sesión…": "Signing out…",
  "Traduciendo el análisis…": "Translating the analysis…",
  "No se pudo traducir el análisis. Se muestra en español.":
    "The analysis could not be translated. It is shown in Spanish.",
  "Resumen de hoja de vida": "CV Summary",
  "Empecemos por su hoja de vida": "Let's start with your CV",
  "Cargue su hoja de vida en PDF o DOCX.": "Upload your CV as a PDF or DOCX file.",
  "Revise los datos que extraemos.": "Check the details we extract.",
  "Vea primero las vacantes que más encajan con usted.":
    "See the job openings that fit you best first.",
  "Ordenamos las vacantes según su perfil: las que más encajan van primero.":
    "We sorted the job openings by your profile: the best matches come first.",
  "Ver vacantes para mi perfil": "See jobs for my profile",
  "Candidato, vacante o habilidad": "Candidate, job opening or skill",
  "Ordenar por": "Sort by",
  "Más recientes": "Most recent",
  "Más antiguas": "Oldest",
  "Nombre del candidato": "Candidate name",
  "1 postulación": "1 application",
  "{cantidad} postulaciones": "{cantidad} applications",
  "Cambio reciente": "Recently updated",
  "Todas las postulaciones a sus vacantes. Cambie el estado desde la lista.":
    "Every application to your job openings. Change the status right from the list.",
  "Todavía no hay postulaciones a sus vacantes.":
    "There are no applications to your job openings yet.",
  "1 postulación cambió de estado": "1 application changed status",
  "{cantidad} postulaciones cambiaron de estado": "{cantidad} applications changed status",
  "Cambiar el estado de {nombre}": "Change the status of {nombre}",
  "Postulaciones de todas sus vacantes": "Applications to all your job openings",
  "Grupos de análisis": "Analysis groups",
  "Ver todas ({cantidad})": "View all ({cantidad})",
  "No hay postulaciones en este grupo.": "There are no applications in this group.",
  "Por vacante": "By job opening",
  "Alta: {alta} · Media: {media} · Baja: {baja} · Sin nivel: {sin}":
    "High: {alta} · Medium: {media} · Low: {baja} · No level: {sin}",
  "Habilidades más frecuentes": "Most common skills",
  "{completados} de {total} análisis completados ({porcentaje} %)":
    "{completados} of {total} analyses completed ({porcentaje}%)",
  "1 vacante": "1 job opening",
  "{cantidad} vacantes": "{cantidad} job openings",
  "Primero, las que más encajan con su perfil": "Best matches for your profile first",
  "Ver vacante": "View job opening",
  "Las últimas ofertas publicadas.": "The latest published openings.",
  "1 nueva esta semana": "1 new this week",
  "{cantidad} nuevas esta semana": "{cantidad} new this week",
  "Ver todas las postulaciones": "View all applications",
  "Recomendada para su perfil": "Recommended for your profile",
  "Relacionadas con su hoja de vida": "Related to your résumé",
  "Qué vacantes mostrar": "Which job openings to show",
  "Relacionadas con mi hoja de vida ({cantidad})": "Related to my résumé ({cantidad})",
  "Todas ({cantidad})": "All ({cantidad})",
  "Buscar en todas las vacantes": "Search all job openings",
  "Detalle o citación": "Details or appointment",
  "Detalle o citación de {cargo}": "Details or appointment for {cargo}",
  "¡Felicitaciones! Tu postulación fue seleccionada":
    "Congratulations! Your application was selected",
  "El equipo de selección revisó tu postulación a {cargo} y decidió seleccionarte. Te esperamos en este encuentro:":
    "The recruitment team reviewed your application for {cargo} and decided to select you. We look forward to seeing you at this meeting:",
  "{hora} (hora de Colombia)": "{hora} (Colombia time)",
  "Si no puedes asistir o tienes preguntas, comunícate al teléfono indicado.":
    "If you cannot attend or have questions, call the phone number above.",
  "Los datos de la citación se enviaron a su correo. Esta selección es anterior a que se guardaran también aquí.":
    "The appointment details were sent to your email. This selection was made before they were also saved here.",
  Cerrar: "Close",
  Dirección: "Address",
  "Estado actualizado. Enviamos el correo al candidato.":
    "Status updated. We sent the email to the candidate.",
  "Seleccionar a {nombre}": "Select {nombre}",
  "No seleccionar a {nombre}": "Do not select {nombre}",
  "Le enviaremos un correo con estos datos para el encuentro.":
    "We will send them an email with these meeting details.",
  "Le enviaremos un correo para informarle que no continúa en el proceso.":
    "We will send them an email to say they are not moving forward in the process.",
  "Dirección del encuentro": "Meeting address",
  Hora: "Time",
  "Teléfono de contacto": "Contact phone",
  "Guardar y enviar correo": "Save and send email",
  "Escriba la dirección del encuentro.": "Enter the meeting address.",
  "La dirección no puede contener los signos < o >.":
    "The address cannot contain the < or > signs.",
  "Máximo 200 caracteres.": "Maximum 200 characters.",
  "Elija la fecha.": "Choose the date.",
  "Elija la hora.": "Choose the time.",
  "Escriba un teléfono válido.": "Enter a valid phone number.",
  "La fecha y la hora del encuentro deben ser futuras.":
    "The meeting date and time must be in the future.",
  "Para seleccionar al candidato, indique la dirección, la fecha, la hora y un teléfono.":
    "To select the candidate, enter the address, date, time and a phone number.",
  "No se pudo enviar el correo al candidato, así que el estado no cambió. Intente de nuevo en unos minutos.":
    "The email to the candidate could not be sent, so the status did not change. Try again in a few minutes.",
  "Escuchar toda la vacante": "Listen to the full job opening",
  "Pausar lectura": "Pause reading",
  "Continuar lectura": "Resume reading",
  "Volver a escuchar": "Listen again",
  "Desde el inicio": "From the start",
  "Detener lectura": "Stop reading",
  "Lectura en voz alta": "Read aloud",
  "Lectura en pausa.": "Reading paused.",
  "Terminó la lectura. Puede postularse con el botón «Postularme».":
    "Reading finished. You can apply with the “Apply” button.",
  "Su navegador no admite la lectura en voz alta.": "Your browser does not support reading aloud.",
  "Su dispositivo no tiene una voz en español instalada. Agréguela en la configuración o pruebe con otro navegador.":
    "Your device does not have a Spanish voice installed. Add one in settings or try another browser.",
  "Su dispositivo no tiene una voz en inglés instalada. Agréguela en la configuración o pruebe con otro navegador.":
    "Your device does not have an English voice installed. Add one in settings or try another browser.",
  "No se pudo reproducir la lectura. Intente de nuevo.":
    "The reading could not be played. Try again.",
  "Cómo postularse": "How to apply",
  "Debe tener su hoja de vida cargada en su perfil, en PDF o DOCX de máximo 5 MB.":
    "You must have your CV uploaded to your profile, as a PDF or DOCX of up to 5 MB.",
  "Para postularse, use el botón «Postularme» de esta vacante.":
    "To apply, use this job opening's “Apply” button.",
  "Solo puede postularse una vez a cada vacante.": "You can only apply once to each job opening.",
};

/** Frases con una parte variable. */
export const PATRONES_INGLES: [RegExp, string][] = [
  [
    /^Demasiados intentos\. Intente de nuevo en (\d+) minuto\(s\)\.$/,
    "Too many attempts. Try again in $1 minute(s).",
  ],
  [/^(\d+) vacantes$/, "$1 job openings"],
];
