from django.db import models

class Diccionario(models.Model):
    nombre = models.CharField(max_length=255, unique=True)
    autor = models.CharField(max_length=255)
    descripcion = models.TextField(blank=True)
    fecha_creacion = models.DateTimeField()
    fecha_modificacion = models.DateTimeField(auto_now=True)


    def __str__(self):
        return self.nombre
    

class Documento(models.Model):
    diccionario = models.ForeignKey(Diccionario, on_delete=models.CASCADE, related_name='documentos')
    archivo = models.FileField(upload_to='documentos/')
    nombre = models.CharField(max_length=255)
    termino = models.CharField(max_length=255, null=True, blank=True)
    fecha_subida = models.DateTimeField(auto_now_add=True)

    @property
    def is_image(self):
        # Verifica si el archivo existe y si la extensión es una de las de imagen
        return self.archivo and self.archivo.name.lower().endswith(('.png', '.jpg', '.jpeg', '.gif', '.webp'))

    @property
    def is_pdf(self):
        # Verifica si el archivo existe y si la extensión es .pdf
        return self.archivo and self.archivo.name.lower().endswith('.pdf')