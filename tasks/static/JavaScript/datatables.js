$(document).ready(function() {
    if ($.fn.DataTable.isDataTable('#tabla')) {
        $('#tabla').DataTable().destroy();
    }
    $('#tabla').DataTable({
        paging: true,
        searching: true,
        ordering: true,
        language: {
            "sProcessing":     "Procesando...",
            "sLengthMenu":     "Filas mostradas : _MENU_",
            "sZeroRecords":    "No se encontraron resultados",
            "sEmptyTable":     "No hay datos disponibles en la tabla",
            "sInfo":           "",
            "sInfoEmpty":      "Mostrando 0 a 0 de 0 registros",
            "sInfoFiltered":   "(filtrado de _MAX_ registros en total)",
            "sSearch":         "Buscar:",
            "oPaginate": {
                "sFirst":      "Primero",
                "sLast":       "Último",
                "sNext":       "Siguiente",
                "sPrevious":   "Anterior"
            }
        }
    });

    // Manejar la activación de pestañas para ajustar DataTables
    $('#myTab button').on('shown.bs.tab', function (event) {
        if ($(event.target).attr('id') === 'dictionary-management-tab') {
            if ($.fn.DataTable.isDataTable('#tabla')) {
                $('#tabla').DataTable().columns.adjust().draw();
            }
        }
    });
});
