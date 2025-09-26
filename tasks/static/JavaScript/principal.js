document.addEventListener('DOMContentLoaded', function() {
    // Selecciona todos los botones con la clase 'confirm-delete-btn'
    const deleteButtons = document.querySelectorAll('.confirm-delete-btn');

    deleteButtons.forEach(button => {
        button.addEventListener('click', function(event) {
            event.preventDefault(); // Evita la navegación inmediata del enlace

            const deleteUrl = this.dataset.deleteUrl;
            const itemName = this.dataset.itemName || 'este elemento'; // Texto por defecto si no hay nombre
            const itemType = this.dataset.itemType || 'elemento'; // Texto por defecto si no hay tipo

            Swal.fire({
                title: '¿Estás seguro?',
                html: `Vas a eliminar ${itemType} <strong>${itemName}</strong>.<br><br>¡Esta acción no se puede deshacer!`,
                icon: 'question',
                showCancelButton: true,
                confirmButtonColor: '#dc3545', 
                cancelButtonColor: '#6c757d',
                confirmButtonText: 'Sí, eliminar',
                cancelButtonText: 'No, cancelar',
                reverseButtons: true,
                focusCancel: true
            }).then((result) => {
                if (result.isConfirmed) {
                    // Si el usuario confirma, redirige a la URL de eliminación
                    window.location.href = deleteUrl;
                } else if (result.dismiss === Swal.DismissReason.cancel) {
                    // Si el usuario cancela, muestra un mensaje de cancelación
                    Swal.fire(
                        'Cancelado',
                        `La eliminación de ${itemType} <strong>${itemName}</strong> ha sido cancelada.`,
                        'info'
                    );
                }
            });
        });
    });
});


//Configurar tabla o cartas
document.addEventListener('DOMContentLoaded', function () {
            const selector = document.getElementById('vistaSelector');
            const cartas = document.getElementById('vistaCartas');
            const tabla = document.getElementById('vistaTabla');

            // Restaurar la vista desde localStorage
            const vistaGuardada = localStorage.getItem('vistaSeleccionada') || 'tabla';
            selector.value = vistaGuardada;

            if (vistaGuardada === 'cartas') {
                cartas.style.display = 'block';
                tabla.style.display = 'none';
            } else {
                cartas.style.display = 'none';
                tabla.style.display = 'block';
            }

            // Escuchar cambios y guardar la vista seleccionada
            selector.addEventListener('change', function () {
                const vista = this.value;
                localStorage.setItem('vistaSeleccionada', vista);

                if (vista === 'cartas') {
                    cartas.style.display = 'block';
                    tabla.style.display = 'none';
                } else {
                    cartas.style.display = 'none';
                    tabla.style.display = 'block';
                }
            });
        });

//Al presionar el registro
document.addEventListener('DOMContentLoaded', function() {
    var rows = document.querySelectorAll('#tabla tbody tr td[data-href]');
    rows.forEach(function(row) {
    row.addEventListener('click', function(e) {
        if (e.target.tagName.toLowerCase() === 'a' ||
            e.target.closest('a')) {
        return;
        }
        window.location = this.dataset.href;
    });
    });
});

// Informacion de diccionario
document.addEventListener('DOMContentLoaded', function () {
    const items = document.querySelectorAll('.mostrar-diccionario');

    items.forEach(function (el) {
        el.addEventListener('click', function (e) {
            e.preventDefault();

            const nombre = this.dataset.nombre;
            const autor = this.dataset.autor;
            const descripcion = this.dataset.descripcion;
            const fecha_creacion = this.dataset.fecha_creacion;

            Swal.fire({
                title:`<span style="color: #002A5A;">Ficha de ${nombre}</span>`,
                html: `
                    <p><strong>Autor:</strong> ${autor}</p>
                    <p><strong>Descripción:</strong> ${descripcion}</p>
                    <p><strong>Fecha de creación:</strong> ${fecha_creacion}</p>
                `,
                customClass: {
                    title: 'blue-title-swal' // Clase CSS personalizada para el título
                }
            });
        });
    });
});