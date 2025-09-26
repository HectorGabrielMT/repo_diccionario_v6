from django.urls import path
from .views import diccionario_views, autenticacion_views, principal_views

urlpatterns = [

    # Modulo de control de diccionarios

    path('diccionario/', diccionario_views.vista_panel_diccionario, name='vista_panel_diccionario'),
    path('diccionario/crear', diccionario_views.vista_crear_diccionario, name='vista_crear_diccionario'),
    path('diccionario/editar/<int:diccionario_id>/', diccionario_views.vista_editar_diccionario, name='vista_editar_diccionario'),
    path('diccionario/coleccion/<int:diccionario_id>/', diccionario_views.vista_coleccion_diccionario, name='vista_coleccion_diccionario'),
    path('diccionario/termino/', diccionario_views.vista_termino_documento, name='vista_termino_documento'),
    path('diccionario/termino/editar/<int:documento_id>/', diccionario_views.vista_termino_editar, name='vista_termino_editar'),

    path('diccionario/creando', diccionario_views.crear_diccionario, name='crear_diccionario'),
    path('diccionario/editando/<int:diccionario_id>/', diccionario_views.editar_diccionario, name='editar_diccionario'),
    path('diccionario/eliminando/<int:diccionario_id>/', diccionario_views.eliminar_diccionario, name='eliminar_diccionario'),
    path('diccionario/subiendo/documento<int:diccionario_id>/', diccionario_views.subir_documentos, name='subir_documentos'),
    path('diccionario/eliminando/documento/<int:documento_id>/', diccionario_views.eliminar_documento, name='eliminar_documento'),
    path('diccionario/editar/termino/<int:documento_id>/', diccionario_views.editar_termino, name='editar_termino'),


    # Modulo de control de Autenticacion y ajustes de usuario

    path('autenticacion/', autenticacion_views.vista_autenticacion, name='vista_autenticacion'),
    path('usuario/', autenticacion_views.vista_usuario, name='vista_usuario'),
    
    path('autenticar/', autenticacion_views.autenticar_usuario, name='autenticar_usuario'),
    path('cerrar_sesion/', autenticacion_views.cerrar_sesion, name='cerrar_sesion'),
    path('usuario/editar/usuario', autenticacion_views.editar_usuario, name='editar_usuario'),
    path('usuario/editar/clave', autenticacion_views.editar_clave, name='editar_clave'),
    


    # Modulo de la aplicacion principal

    path('', principal_views.vista_principal, name='vista_principal'),
    
    path('busqueda/', principal_views.busqueda, name='busqueda'),
    #path('ver/<int:identificador>', principal_views.documento_detalle, name='documento_detalle'),
    path('documento/<int:identificador>/<int:indice>/', principal_views.documento_detalle, name='documento_detalle'),
]
