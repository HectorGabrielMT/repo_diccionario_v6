# Modulo de control de diccionarios

from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from tasks.models import Diccionario, Documento
from django.shortcuts import get_object_or_404
from django.contrib import messages
from django.core.exceptions import ValidationError
from django.core.files.storage import default_storage
import mimetypes
import os
from django.utils.dateparse import parse_datetime


#vistas del diccionario
@login_required
def vista_panel_diccionario(request):
    diccionarios = Diccionario.objects.all()
    return render(request, 'diccionario/panel.html',{
        'diccionarios': diccionarios
    })

@login_required
def vista_crear_diccionario(request):
    return render(request, 'diccionario/crear.html')

@login_required
def vista_editar_diccionario (request, diccionario_id):    
    diccionario = get_object_or_404(Diccionario, id=diccionario_id)
    id = diccionario.id
    nombre = diccionario.nombre
    descripcion = diccionario.descripcion
    autor = diccionario.autor
    fecha_creacion = diccionario.fecha_creacion.strftime('%Y-%m-%d') if diccionario.fecha_creacion else ''
    return render(request, 'diccionario/editar.html',{
        'id_diccionario': id,
        'nombre_diccionario': nombre,
        'descripcion_diccionario': descripcion,
        'autor_diccionario': autor,
        'fecha_creacion_diccionario': fecha_creacion
    })

@login_required
def vista_coleccion_diccionario(request, diccionario_id):
    diccionario = get_object_or_404(Diccionario, id=diccionario_id)
    documentos = Documento.objects.filter(diccionario_id=diccionario_id)
    return render(request, 'diccionario/coleccion.html', {
        'diccionario': diccionario,
        'documentos': documentos,
    })

@login_required
def vista_termino_documento(request):
    documentos = Documento.objects.all()
    return render(request, 'diccionario/termino.html', {
        'documentos': documentos,
    })

@login_required
def vista_termino_editar(request, documento_id):
    documento = get_object_or_404(Documento, id=documento_id)
    return render(request, 'diccionario/editar_termino.html', {
        'documento': documento
    })




# procedimientos de diccionario

@login_required
def crear_diccionario(request):
    if request.method == "POST":
        nombre = request.POST.get('nombre_diccionario', '').strip()
        autor = request.POST.get('autor_diccionario', '').strip()
        fecha_creacion_str = request.POST.get('fecha_creacion_diccionario', '').strip()
        fecha_creacion = parse_datetime(fecha_creacion_str)
        fecha_creacion = request.POST.get('fecha_creacion_diccionario', '').strip()
        descripcion = request.POST.get('descripcion_diccionario', '').strip()

        
        # Validaciones
        errores = []

        if not nombre:
            errores.append("El nombre del diccionario no puede estar vacío.")
        if len(nombre) > 100:
            errores.append("El nombre del diccionario no debe superar los 100 caracteres.")

        if not autor:
            errores.append("El autor del diccionario no puede estar vacío.")
        if len(autor) > 100:
            errores.append("El autor del diccionario no debe superar los 100 caracteres.")

        if not fecha_creacion:
            errores.append("La fecha de creación no tiene un formato válido.")

        if not descripcion:
            errores.append("La descripción del diccionario no puede estar vacía.")

        if Diccionario.objects.filter(nombre=nombre).exists():
            errores.append("Ya existe un diccionario con ese nombre.")

        contexto = {
            "nombre_diccionario": nombre,
            "descripcion_diccionario": descripcion,
            "autor_diccionario": autor,
            "fecha_creacion_diccionario": fecha_creacion_str
        }

        if errores:

            for error in errores:
                if error == "Ya existe un diccionario con ese nombre.":
                    messages.error(request, error)
                else:
                    messages.warning(request, error)

            return render(request, "diccionario/crear.html", contexto)
        
        try:
            diccionario = Diccionario(nombre=nombre, descripcion=descripcion, autor=autor, fecha_creacion=fecha_creacion)
            diccionario.full_clean()
            diccionario.save()
            messages.success(request, "Diccionario guardado exitosamente.")
            return redirect('vista_coleccion_diccionario', diccionario_id=diccionario.id)
        except ValidationError as ve:
            messages.error(request, f"Error de validación: {ve}")
        except Exception as error:
            messages.error(request, f"Error inesperado: {error}")

        return render(request, "diccionario/crear.html", contexto)

    return render(request, "diccionario/crear.html")

@login_required
def editar_diccionario(request, diccionario_id):
    diccionario = get_object_or_404(Diccionario, id=diccionario_id)

    contexto = {
        "id_diccionario": diccionario.id,
        "nombre_diccionario": diccionario.nombre,
        "autor_diccionario": diccionario.autor,
        "descripcion_diccionario": diccionario.descripcion,
        "fecha_creacion_diccionario": diccionario.fecha_creacion.strftime("%Y-%m-%d %H:%M:%S") if diccionario.fecha_creacion else ""
    }

    if request.method == "POST":
        nombre = request.POST.get("nombre_diccionario", "").strip()
        autor = request.POST.get("autor_diccionario", "").strip()
        fecha_str = request.POST.get("fecha_creacion_diccionario", "").strip()
        descripcion = request.POST.get("descripcion_diccionario", "").strip()

        contexto.update({
            "nombre_diccionario": nombre,
            "autor_diccionario": autor,
            "descripcion_diccionario": descripcion,
            "fecha_creacion_diccionario": fecha_str
        })

        errores = []

        if not nombre:
            errores.append("El nombre del diccionario no puede estar vacío.")
        elif len(nombre) > 100:
            errores.append("El nombre del diccionario no debe superar los 100 caracteres.")

        if not autor:
            errores.append("El autor del diccionario no puede estar vacío.")
        elif len(autor) > 100:
            errores.append("El autor del diccionario no debe superar los 100 caracteres.")

        if not fecha_str:
            errores.append("La fecha de creación no puede estar vacía.")
        else:
            fecha_creacion = parse_datetime(fecha_str)
            if not fecha_creacion:
                errores.append("La fecha de creación debe tener formato YYYY-MM-DD HH:MM:SS.")

        if not descripcion:
            errores.append("La descripción del diccionario no puede estar vacía.")

        # Validación de unicidad del nombre (excluyendo el actual)
        if Diccionario.objects.filter(nombre__iexact=nombre).exclude(id=diccionario.id).exists():
            errores.append("Ya existe un diccionario con ese nombre.")

        if errores:
            for error in errores:
                nivel = messages.error if "Ya existe" in error else messages.warning
                nivel(request, error)
            return render(request, "diccionario/editar.html", contexto)

        try:
            diccionario.nombre = nombre
            diccionario.autor = autor
            diccionario.fecha_creacion = fecha_creacion
            diccionario.descripcion = descripcion
            diccionario.full_clean()
            diccionario.save()
            messages.success(request, "Diccionario actualizado exitosamente.")
            return redirect("vista_panel_diccionario")

        except ValidationError as ve:
            messages.error(request, f"Error de validación: {'; '.join(ve.messages)}")
        except Exception as error:
            messages.error(request, f"Error inesperado: {error}")

    return render(request, "diccionario/editar.html", contexto)

@login_required
def eliminar_diccionario(request, diccionario_id):
    diccionario = get_object_or_404(Diccionario, id=diccionario_id)

    nombre_diccionario = diccionario.nombre  

    try:
        # Eliminar archivos físicos relacionados a los documentos del diccionario
        documentos = diccionario.documentos.all()
        for documento in documentos:
            archivo = documento.archivo
            if archivo and default_storage.exists(archivo.name):
                default_storage.delete(archivo.name)

        # Eliminar el diccionario (Documentos se eliminan por CASCADE)
        diccionario.delete()

        messages.success(
            request, 
            f'El diccionario "{nombre_diccionario}" y todos sus archivos fueron eliminados correctamente.'
        )
    except Exception as error:
        messages.error(
            request, 
            f'Ocurrió un error al eliminar el diccionario "{nombre_diccionario}": {str(error)}'
        )

    return redirect('vista_panel_diccionario')



# procedimientos de documentos


def es_archivo_valido(archivo):
    tipo, _ = mimetypes.guess_type(archivo.name)
    return tipo in ['application/pdf', 'image/jpeg', 'image/png', 'image/gif', 'image/webp']

@login_required
def subir_documentos(request, diccionario_id):
    diccionario = get_object_or_404(Diccionario, id=diccionario_id)
    
    if request.method == 'POST':
        archivos = request.FILES.getlist('archivos')
        if not archivos:
            messages.warning(request, "No se seleccionaron archivos.")
            return redirect('vista_coleccion_diccionario', diccionario_id=diccionario.id)
        if len(archivos) > 200:
            messages.error(request, f"Has seleccionado {len(archivos)} archivos. El límite máximo permitido es de 200.")
            return redirect('vista_coleccion_diccionario', diccionario_id=diccionario.id)

        errores = []
        documentos_creados = 0
        try:
            for archivo in archivos:
                if not es_archivo_valido(archivo):
                    errores.append(f"'{archivo.name}' no es un PDF ni una imagen válida.")
                    continue

                if Documento.objects.filter(diccionario=diccionario, nombre=archivo.name).exists():
                    errores.append(f"El archivo '{archivo.name}' ya existe.")
                    continue

                if archivo.size > 10 * 1024 * 1024:
                    errores.append(f"'{archivo.name}' excede el tamaño máximo de 10MB.")
                    continue
                termino, _ = os.path.splitext(archivo.name)
                try:
                    Documento.objects.create(
                        diccionario=diccionario,
                        archivo=archivo,
                        nombre=archivo.name,
                        termino = termino
                    )
                    documentos_creados += 1
                except Exception as e:
                    errores.append(f"Error al guardar '{archivo.name}': {str(e)}")
        except Exception as e:
            errores.append(f"ERRORRRR'{archivo.name}': {str(e)}")

        if documentos_creados:
            messages.success(request, f"{documentos_creados} archivo(s) subido(s) correctamente.")
        if errores:
            for error in errores:
                messages.error(request, error)

        return redirect('vista_coleccion_diccionario', diccionario_id=diccionario.id)

    return render(request, 'diccionario/coleccion.html', {'diccionario': diccionario})

@login_required
def editar_termino(request, documento_id):
    documento = get_object_or_404(Documento, id=documento_id)
    DELIMITADOR_VARIANTE = ':' # Asumiendo que esta constante está definida

    def normalizar_variantes(termino_raw):
        """
        Limpia, normaliza y deduplica las variantes de un término.
        
        Reglas de Deduplicación:
        1. Términos NORMALES: Deduplicación insensible a mayúsculas (ej: 'casa' y 'CASA' -> una sola entrada).
        2. Términos TEMA: Deduplicación sensible a mayúsculas (ej: 'TEMAcasa' y 'temacasa' -> dos entradas, ya que son distintos).
        """
        
        # 1. Separar y limpiar
        variantes_raw = [v.strip() for v in termino_raw.split(DELIMITADOR_VARIANTE) if v.strip()]
        
        variantes_limpias = {} # Usamos un diccionario para deduplicar: {clave_unica: variante_original}
        
        for variante in variantes_raw:
            
            # --- Lógica para generar la clave de deduplicación ---
            if variante.upper().startswith('TEMA'):
                # Caso TEMA: Usamos la variante TAL CUAL como clave (sensible a mayúsculas).
                # Esto mantiene 'TEMAcasa' y 'temacasa' como claves diferentes.
                clave = variante 
            else:
                # Caso NORMAL: Usamos la variante en minúsculas (insensible a mayúsculas).
                # Esto elimina 'casa' y 'CASA' duplicados.
                clave = variante.lower()
            # -----------------------------------------------------
            
            # Si la clave no existe, la añadimos.
            if clave not in variantes_limpias:
                variantes_limpias[clave] = variante
        
        # 2. Reconstruir la cadena con las variantes únicas
        return DELIMITADOR_VARIANTE.join(variantes_limpias.values())

    if request.method == 'POST':
        nuevo_termino_raw = request.POST.get('termino', '').strip()

        if not nuevo_termino_raw:
            messages.warning(request, "El término no puede estar vacío.")
            return render(request, 'diccionario/editar_termino.html', {'documento': documento})

        # 🚨 Aplicar la normalización y deduplicación aquí
        nuevo_termino_limpio = normalizar_variantes(nuevo_termino_raw)
        
        if not nuevo_termino_limpio:
            messages.warning(request, "El término resultante de la limpieza está vacío.")
            return render(request, 'diccionario/editar_termino.html', {'documento': documento})


        try:
            documento.termino = nuevo_termino_limpio
            documento.full_clean()
            documento.save()
            messages.success(request, f"Término actualizado a '{nuevo_termino_limpio}' correctamente.")
            return redirect('vista_termino_documento')
        except ValidationError as ve:
            messages.error(request, f"Error de validación: {ve}")
        except Exception as e:
            messages.error(request, f"Error inesperado al guardar: {e}")

    return render(request, 'diccionario/editar_termino.html', {'documento': documento})

@login_required
def eliminar_documento(request, documento_id):
    documento = get_object_or_404(Documento, id=documento_id)
    diccionario = documento.diccionario
    diccionario_id = diccionario.id

    try:
        nombre_archivo = documento.archivo.name if documento.archivo else None

        # Eliminar el archivo físico si existe
        if nombre_archivo and default_storage.exists(nombre_archivo):
            default_storage.delete(nombre_archivo)

        documento.delete()
        messages.success(request, f"El documento '{documento.nombre}' fue eliminado correctamente.")
    
    except Exception as e:
        messages.error(request, f"Ocurrió un error al eliminar el documento: {str(e)}")
    
    return redirect('vista_coleccion_diccionario', diccionario_id=diccionario_id)

