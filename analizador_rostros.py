import os
import face_recognition
from pathlib import Path

def analizar_rostros_carpeta(carpeta_principal):
    """
    Analiza todas las imágenes en una carpeta y verifica si son la misma persona
    """
    print("🔍 Iniciando análisis de rostros...")
    
    # Buscar imágenes solo en la carpeta principal (sin subcarpetas)
    extensiones = ('.jpg', '.jpeg', '.png', '.bmp', '.tiff')
    rutas_imagenes = []
    
    # Solo archivos en la carpeta principal, sin recursividad
    for archivo in Path(carpeta_principal).iterdir():
        if archivo.is_file() and archivo.suffix.lower() in extensiones:
            rutas_imagenes.append(archivo)
    
    # Eliminar duplicados basados en el nombre del archivo (sin números entre paréntesis)
    nombres_unicos = set()
    rutas_unicas = []
    
    for ruta in rutas_imagenes:
        # Extraer nombre base sin (1), (2), etc.
        nombre_base = ruta.stem
        if '(' in nombre_base and ')' in nombre_base:
            # Remover números entre paréntesis
            nombre_base = nombre_base.split('(')[0].strip()
        
        if nombre_base not in nombres_unicos:
            nombres_unicos.add(nombre_base)
            rutas_unicas.append(ruta)
    
    if not rutas_unicas:
        print("❌ No se encontraron imágenes en la carpeta")
        return
    
    print("📁 Encontradas {} imágenes únicas".format(len(rutas_unicas)))
    print("📋 Archivos a procesar:")
    for ruta in rutas_unicas:
        print("   - {}".format(ruta.name))
    
    # Variables para el análisis
    codificacion_referencia = None
    referencia_nombre = None
    resultados = []
    
    for i, ruta_imagen in enumerate(rutas_unicas, 1):
        print("\n[{}/{}] Procesando: {}".format(i, len(rutas_unicas), ruta_imagen.name))
        
        try:
            # Cargar imagen
            imagen = face_recognition.load_image_file(str(ruta_imagen))
            
            # Detectar rostros
            codificaciones = face_recognition.face_encodings(imagen)
            
            if not codificaciones:
                print("   ❌ No se detectaron rostros")
                resultados.append((ruta_imagen.name, "sin_rostros", 0))
                continue
            
            print("   ✅ Rostros detectados: {}".format(len(codificaciones)))
            
            if codificacion_referencia is None:
                # Primera imagen con rostro - establecer como referencia
                codificacion_referencia = codificaciones[0]
                referencia_nombre = ruta_imagen.name
                print("   👤 Establecida como referencia principal")
                resultados.append((ruta_imagen.name, "referencia", 100))
            else:
                # Comparar con referencia
                coincidencias = face_recognition.compare_faces(
                    [codificacion_referencia], 
                    codificaciones[0], 
                    tolerance=0.5
                )
                
                # Calcular similitud exacta
                distancia = face_recognition.face_distance([codificacion_referencia], codificaciones[0])[0]
                similitud = (1 - distancia) * 100
                
                if coincidencias[0]:
                    print("   ✅ MISMA persona (similitud: {:.1f}%)".format(similitud))
                    resultados.append((ruta_imagen.name, "misma_persona", similitud))
                else:
                    print("   ⚠️  PERSONA DIFERENTE (similitud: {:.1f}%)".format(similitud))
                    resultados.append((ruta_imagen.name, "persona_diferente", similitud))
                    
        except Exception as e:
            print("   💥 Error: {}".format(str(e)))
            resultados.append((ruta_imagen.name, "error", 0))
    
    # Generar reporte final
    generar_reporte(resultados, referencia_nombre)

def generar_reporte(resultados, referencia_nombre):
    """Genera un reporte detallado del análisis"""
    
    print("\n" + "="*60)
    print("📊 REPORTE FINAL DEL ANÁLISIS")
    print("="*60)
    
    total = len(resultados)
    misma_persona = len([r for r in resultados if r[1] == "misma_persona"])
    persona_diferente = len([r for r in resultados if r[1] == "persona_diferente"])
    sin_rostros = len([r for r in resultados if r[1] == "sin_rostros"])
    referencia = len([r for r in resultados if r[1] == "referencia"])
    
    print("📁 Total de imágenes procesadas: {}".format(total))
    print("👤 Imagen de referencia: {}".format(referencia_nombre))
    print("✅ Imágenes de la misma persona: {}".format(misma_persona))
    print("⚠️  Imágenes de personas diferentes: {}".format(persona_diferente))
    print("❌ Imágenes sin rostros detectados: {}".format(sin_rostros))
    
    if misma_persona + persona_diferente > 0:
        porcentaje_coincidencia = (misma_persona / (misma_persona + persona_diferente)) * 100
        print("📈 Porcentaje de coincidencia: {:.1f}%".format(porcentaje_coincidencia))
    
    # Mostrar imágenes problemáticas
    if persona_diferente > 0:
        print("\n🔍 Imágenes con personas diferentes:")
        for nombre, estado, similitud in resultados:
            if estado == "persona_diferente":
                print("   - {} (similitud: {:.1f}%)".format(nombre, similitud))
    
    if sin_rostros > 0:
        print("\n❌ Imágenes sin rostros detectados:")
        for nombre, estado, similitud in resultados:
            if estado == "sin_rostros":
                print("   - {}".format(nombre))

# USO DEL PROGRAMA
if __name__ == "__main__":
    # 👇 USA TU CARPETA DE FOTOS
    CARPETA_FOTOS = r"d:\fotos-s1"
    
    # Verificar si la carpeta existe
    if not os.path.exists(CARPETA_FOTOS):
        print("❌ La carpeta {} no existe".format(CARPETA_FOTOS))
        print("📁 Por favor, crea la carpeta y coloca tus fotos allí")
    else:
        analizar_rostros_carpeta(CARPETA_FOTOS)