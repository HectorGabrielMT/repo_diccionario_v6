from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.contrib.auth import update_session_auth_hash

# Vistas

def vista_autenticacion(request):
    return render(request, 'autenticacion/autenticacion.html')

@login_required
def vista_usuario(request):
    return render(request, 'autenticacion/usuario.html')



# Procedimiento para autenticar al usuario

def autenticar_usuario(request):
    if request.method != 'POST':
        return render(request, 'autenticacion/autenticacion.html')

    username = request.POST.get('usuario', '').strip()
    password = request.POST.get('clave', '').strip()

    # Validaciones básicas
    if not username or not password:
        messages.warning(request, 'Usuario y contraseña son obligatorios.')
        return render(request, 'autenticacion/autenticacion.html', {
            'usuario': username
        })

    user = authenticate(request, username=username, password=password)

    if user:
        login(request, user)
        messages.success(request, f'¡Bienvenido!')
        return redirect('vista_principal')

    messages.warning(request, 'Credenciales inválidas.')
    return render(request, 'autenticacion/autenticacion.html', {
        'usuario': username
    })

@login_required
def cerrar_sesion(request):
    if request.user.is_authenticated:
        logout(request)
        messages.success(request, 'Sesión cerrada exitosamente.')
    else:
        messages.warning(request, 'No hay sesión activa que cerrar.')

    return redirect('vista_principal')

@login_required
def editar_usuario(request):
    if request.method != 'POST':
        return redirect('vista_usuario')

    nuevo_username = request.POST.get('usuario', '').strip()
    clave_actual = request.POST.get('clave_actual', '').strip()

    # Validación de campos obligatorios
    if not nuevo_username or not clave_actual:
        messages.warning(request, "Todos los campos son obligatorios.")
        return redirect('vista_usuario')

    # Verifica contraseña actual
    user = authenticate(request, username=request.user.username, password=clave_actual)
    if not user:
        messages.warning(request, "Contraseña incorrecta. No se cambió el usuario.")
        return redirect('vista_usuario')

    # Verifica si el nuevo nombre es reservado
    if nuevo_username.lower() == 'administrador':
        messages.warning(request, "‘administrador’ es un nombre reservado. Elige otro.")
        return redirect('vista_usuario')

    user.username = nuevo_username

    try:
        user.full_clean()
        user.save()
        update_session_auth_hash(request, user)
        messages.success(request, "Nombre de usuario actualizado correctamente.")
    except Exception as error:
        messages.error(request, f"No se pudo actualizar: {error}")

    return redirect('vista_usuario')

@login_required
def editar_clave(request):
    if request.method != 'POST':
        return redirect('vista_usuario')

    clave_actual = request.POST.get('clave_actual', '').strip()
    nueva_clave = request.POST.get('nueva_clave', '').strip()
    confirmacion_clave = request.POST.get('confirmacion_clave', '').strip()

    if not clave_actual or not nueva_clave or not confirmacion_clave:
        messages.warning(request, "Todos los campos son obligatorios.")
        return redirect('vista_usuario')

    if nueva_clave != confirmacion_clave:
        messages.warning(request, "Las nuevas contraseñas no coinciden.")
        return redirect('vista_usuario')

    if len(nueva_clave) < 5:
        messages.warning(request, "La nueva contraseña debe tener al menos 5 caracteres.")
        return redirect('vista_usuario')

    user = authenticate(request, username=request.user.username, password=clave_actual)

    if not user:
        messages.error(request, "Contraseña actual incorrecta. No se cambió la contraseña.")
        return redirect('vista_usuario')

    try:
        user.set_password(nueva_clave)
        user.full_clean()
        user.save()
        update_session_auth_hash(request, user)
        messages.success(request, "Contraseña actualizada correctamente.")
    except Exception as error:
        messages.error(request, f"No se pudo actualizar: {error}")

    return redirect('vista_usuario')