from django.shortcuts import render, HttpResponse, get_object_or_404
from tasks.models import Diccionario, Documento
from django_ratelimit.decorators import ratelimit
import re
from django.contrib import messages

from functools import reduce
from django.db.models import Q
import operator


# PROCEDIMIENTO DE VISTA DE LA PAGINA PRINCIPAL

def vista_principal(request):
    diccionarios = Diccionario.objects.all()
    return render(request, 'principal/index.html', {
        'diccionarios': diccionarios
    })



# PROCEDIMIENTO DE BUSQUEDA

DELIMITADOR_VARIANTE = ':'
patron_numero_final = re.compile(r'(\d+)$')

def limpiar_termino_tema(variante_termino):
    """
    Suprime la palabra 'TEMA' de una cadena si se cumplen las condiciones.
    """
    if variante_termino.startswith('TEMA') and not variante_termino == 'TEMA' and not variante_termino[4:].isdigit():
        return variante_termino[4:].lstrip(' -').strip()
    return variante_termino

def clave_ordenamiento(texto):
    coincidencia = patron_numero_final.search(texto)
    if coincidencia and coincidencia.group(1).isdigit():
        texto_base = texto[:coincidencia.start()].strip().lower()
        numero_final = int(coincidencia.group(1))
    else:
        texto_base = texto.strip().lower()
        numero_final = float('inf')
    return (texto_base, numero_final)

@ratelimit(key='ip', rate='50/m', block=True)
def busqueda(request):
    if getattr(request, 'limited', False):
        return HttpResponse('Demasiadas solicitudes. Por favor, intenta de nuevo más tarde.')

    # Parámetros de búsqueda
    texto_buscado = request.GET.get('termino', '').strip()
    tipo_coincidencia = request.GET.get('tipo', 'contiene')
    diccionario_id_raw = request.GET.get('diccionario_id')
    tema_filtro = request.GET.get('temaOP')

    # Validar tipo de coincidencia
    tipos_validos = {'contiene', 'exacto', 'empieza', 'termina'}
    if tipo_coincidencia not in tipos_validos:
        tipo_coincidencia = 'contiene'

    # 📚 Obtener diccionarios (SOLUCIÓN: Se mueve la carga aquí, al principio)
    lista_diccionarios = Diccionario.objects.all().order_by('nombre')
    
    # Si no hay texto y el tema es 'normal', mostrar vista vacía
    if not texto_buscado and tema_filtro == 'normal':
        if 'busqueda_resultados' in request.session:
             del request.session['busqueda_resultados']
        return render(request, 'principal/index.html', {
            'diccionarios': lista_diccionarios, 
            'termino': texto_buscado,
            'tema_busqueda': tema_filtro,
        })

    # Convertir ID de diccionario
    try:
        diccionario_id = int(diccionario_id_raw)
    except (ValueError, TypeError):
        diccionario_id = None

    # 📚 Obtener documentos
    documentos_base = Documento.objects.select_related('diccionario')

    # 🗂️ Aplicar filtros iniciales (Solo Diccionario)
    if diccionario_id:
        documentos_base = documentos_base.filter(diccionario_id=diccionario_id)

    # 🚨 NOTA: NO FILTRAMOS POR TEMA/NORMAL AQUÍ. Se hace en el bucle variante a variante.
    lista_documentos = list(documentos_base)

    # 📦 Lista final de resultados
    documentos_para_mostrar = []
    texto_buscado_lower = texto_buscado.lower()

    # 🔄 Lógica de Coincidencia (Ajustada para manejar el filtro por variante)
    for documento in lista_documentos:
        variantes_termino = [v.strip() for v in documento.termino.split(DELIMITADOR_VARIANTE) if v.strip()]
        
        for variante in variantes_termino:
            variante_lower = variante.lower()
            coincide = False
            
            # --- LÓGICA DE FILTRADO POR TEMA APLICADA A LA VARIANTE ---
            # La verificación es sensible a mayúsculas para la palabra 'TEMA'
            es_tema = variante.startswith('TEMA')
            
            if tema_filtro == 'tema' and not es_tema:
                continue # Saltar si solo queremos TEMAS y esta variante no lo es
            
            if tema_filtro == 'normal' and es_tema:
                continue # Saltar si solo queremos NORMALES y esta variante es un TEMA
            # ----------------------------------------------------------
            
            # Determinar si la variante coincide con el texto buscado
            if texto_buscado:
                if (tipo_coincidencia == 'contiene' and texto_buscado_lower in variante_lower) or \
                   (tipo_coincidencia == 'exacto' and texto_buscado_lower == variante_lower) or \
                   (tipo_coincidencia == 'empieza' and variante_lower.startswith(texto_buscado_lower)) or \
                   (tipo_coincidencia == 'termina' and variante_lower.endswith(texto_buscado_lower)):
                    coincide = True
            elif tema_filtro in ('tema', 'normal'): 
                # Si no hay texto buscado, pero hay filtro de tema, mostrar todo lo que cumpla el filtro de tema (que ya se comprobó arriba).
                coincide = True 
            
            if coincide:
                nombre_a_mostrar = limpiar_termino_tema(variante)
                
                coincidencia_numero = patron_numero_final.search(nombre_a_mostrar)
                if coincidencia_numero and coincidencia_numero.group(1).isdigit():
                    nombre_base = nombre_a_mostrar[:coincidencia_numero.start()]
                    numero_extraido = int(coincidencia_numero.group(1))
                else:
                    nombre_base = nombre_a_mostrar
                    numero_extraido = None
                        
                documentos_para_mostrar.append({
                    'id': documento.id,
                    'nombre': nombre_base,
                    'numero': numero_extraido,
                    'diccionario': documento.diccionario,
                    'doc': documento,
                    # ✅ El término exacto que el usuario vio en la lista
                    'termino_mostrado': nombre_a_mostrar, 
                })

    # 🧮 Ordenar si no es búsqueda exacta
    if tipo_coincidencia != 'exacto':
        def clave_ordenamiento_documento(doc):
            # Crea la cadena completa (nombre + numero) para la función clave_ordenamiento
            texto = doc['nombre']
            if doc['numero'] is not None:
                texto += str(doc['numero'])
            return clave_ordenamiento(texto)

        documentos_para_mostrar.sort(key=clave_ordenamiento_documento)

    # 💾 Gestión de Sesión (Limpia y Crucial)
    # Almacena el ID y el término de CADA resultado, indexado por su posición.
    request.session['busqueda_resultados'] = [
        (doc['id'], doc['termino_mostrado']) for doc in documentos_para_mostrar
    ]
    # Almacena la cadena de consulta completa para el botón "Volver"
    request.session['busqueda_params'] = request.GET.urlencode()


    # 🎯 Renderizar resultados
    return render(request, 'principal/index.html', {
        'documentos': documentos_para_mostrar,
        'diccionarios': lista_diccionarios,
        'termino': texto_buscado,
        'tipo_busqueda': tipo_coincidencia,
        'diccionario_id': diccionario_id,
        'tema_busqueda': tema_filtro,
        'total': len(documentos_para_mostrar)
    })



# PROCEDIMIENTO DE DETALLES DE UN ARCHIVO

def documento_detalle(request, identificador, indice):
    """
    Muestra los detalles de un documento. Usa el ÍNDICE para obtener el término correcto
    y gestionar la navegación secuencial.
    """
    
    # 1. Obtener el documento base
    documento = get_object_or_404(Documento.objects.select_related('diccionario'), pk=identificador)

    # 2. Inicializar variables de contexto
    termino_a_mostrar = documento.termino
    prev_result = None
    next_result = None
    parametros_busqueda = request.session.get('busqueda_params', '')

    # 3. Lógica de Navegación y Término Mostrado
    lista_resultados = request.session.get('busqueda_resultados')
    
    if lista_resultados:
        try:
            indice_actual = indice
            
            # ✅ Obtener el término exacto
            termino_a_mostrar = lista_resultados[indice_actual][1]
            
            # ➡️ Siguiente resultado
            if indice_actual < len(lista_resultados) - 1:
                next_id = lista_resultados[indice_actual + 1][0]
                next_indice = indice_actual + 1
                next_result = (next_id, next_indice)
                
            # ⬅️ Resultado anterior
            if indice_actual > 0:
                prev_id = lista_resultados[indice_actual - 1][0]
                prev_indice = indice_actual - 1
                prev_result = (prev_id, prev_indice)
                
        except (IndexError, TypeError):
            # Fallo en el índice o en el formato de sesión: se usa el término por defecto y se anula la navegación
            termino_a_mostrar = documento.termino
            prev_result = None
            next_result = None

    # 4. Renderizar la plantilla
    return render(request, 'principal/documento_detalle.html', {
        'documento': documento,
        # Estas variables son las que la plantilla usa para generar los enlaces
        'prev_result': prev_result, 
        'next_result': next_result,
        'params': parametros_busqueda,
        'termino': termino_a_mostrar, 
    })














