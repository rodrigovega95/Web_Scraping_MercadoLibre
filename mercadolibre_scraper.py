import requests
from bs4 import BeautifulSoup
import pandas as pd
import time
import random

# --- CONFIGURACIÓN ---
headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
}

# Lista de objetivos: (URL, Nombre_del_Archivo)
objetivos = [
    ("https://www.mercadolibre.com.ar/mas-vendidos/MLA1652", "Notebooks"),
    ("https://www.mercadolibre.com.ar/mas-vendidos/MLA1652?attribute_id=BRAND&attribute_value_id=7294334", "Notebooks Asus"),
    ("https://www.mercadolibre.com.ar/mas-vendidos/MLA6049", "Auriculares"),
    ("https://www.mercadolibre.com.ar/mas-vendidos/MLA2048", "Controles"),
    ("https://www.mercadolibre.com.ar/mas-vendidos/MLA430598", "Almacenamiento"),
    ("https://www.mercadolibre.com.ar/mas-vendidos/MLA1042?attribute_id=BRAND&attribute_value_id=1054", "Camaras Canon"),
    ("https://www.mercadolibre.com.ar/mas-vendidos/MLA1042?attribute_id=BRAND&attribute_value_id=1116", "Camaras Nikon"),
    ("https://www.mercadolibre.com.ar/mas-vendidos/MLA1055", "Celulares_Smartphones"),
    ("https://www.mercadolibre.com.ar/mas-vendidos/MLA1055?attribute_id=BRAND&attribute_value_id=9344", "Celus Apple"),
    ("https://www.mercadolibre.com.ar/mas-vendidos/MLA1271?attribute_id=BRAND&attribute_value_id=1071300", "Perfumes Armaf"),
    ("https://www.mercadolibre.com.ar/mas-vendidos/MLA1271?attribute_id=BRAND&attribute_value_id=13247761", "Perfumes Lattafa"),
    ("https://www.mercadolibre.com.ar/mas-vendidos/MLA1271?attribute_id=BRAND&attribute_value_id=2484930", "Perfumes Al Haramain")
]

print(f"--- INICIANDO SCRAPING MASIVO ({len(objetivos)} categorías) ---\n")

for url, nombre_categoria in objetivos:
    
    # Limpiamos el nombre del archivo por seguridad (evita errores con barras /)
    nombre_seguro = nombre_categoria.replace("/", "-").replace("\\", "-")
    print(f"--> Procesando: {nombre_categoria}...")
    
    try:
        response = requests.get(url, headers=headers)
        
        if response.status_code == 200:
            soup = BeautifulSoup(response.text, 'html.parser')
            productos_data = []
            
            # 1. Buscar tarjetas (Prioridad: Diseño Poly, Respaldo: Diseño Viejo)
            dom_cards = soup.find_all('div', class_='poly-card__content')
            if not dom_cards:
                 dom_cards = soup.find_all('div', class_='ui-recommendations-card__content')

            # 2. Iterar sobre cada producto encontrado
            for card in dom_cards:
                try:
                    # --- EXTRACCIÓN DE TÍTULO ---
                    titulo_tag = card.find('a', class_='poly-component__title')
                    if not titulo_tag: titulo_tag = card.find('a', class_='ui-recommendations-card__link')
                    titulo = titulo_tag.text.strip() if titulo_tag else "Sin título"

                    # --- EXTRACCIÓN DE MARCA ---
                    marca_tag = card.find('span', class_='poly-phrase-label')
                    if not marca_tag: marca_tag = card.find('span', class_='ui-recommendations-card__pill')
                    marca = marca_tag.text.strip() if marca_tag else "No especificada"

                    # --- EXTRACCIÓN Y LIMPIEZA DE PRECIO ---
                    precio_tag = card.find('span', class_='andes-money-amount__fraction')
                    precio_texto = precio_tag.text.strip() if precio_tag else "0"
                    
                    # PASO CRÍTICO: Eliminar el punto de los miles (ej: "1.200" -> "1200")
                    precio_limpio = precio_texto.replace('.', '')
                    
                    # Convertir a número entero para que Excel lo entienda
                    try:
                        precio_final = int(precio_limpio)
                    except ValueError:
                        precio_final = 0 # Si falla la conversión, ponemos 0
                    
                    # Guardamos los datos limpios
                    productos_data.append({
                        'Producto': titulo,
                        'Marca': marca,
                        'Precio': precio_final
                    })
                except Exception as e_prod:
                    # Si falla un producto específico, continuamos con el siguiente
                    continue

            # 3. Guardar el archivo individual si hay datos
            if productos_data:
                df = pd.DataFrame(productos_data)
                nombre_archivo = f"{nombre_seguro}.xlsx"
                df.to_excel(nombre_archivo, index=False)
                print(f"    [OK] Guardado: {nombre_archivo} ({len(productos_data)} items)")
            else:
                print(f"    [ALERTA] No se encontraron datos para {nombre_categoria}. Revisar HTML.")

        else:
            print(f"    [ERROR] No se pudo conectar. Código: {response.status_code}")

    except Exception as e:
        print(f"    [ERROR CRÍTICO] Fallo general en {nombre_categoria}: {e}")

    # 4. PAUSA ALEATORIA (Anti-bloqueo)
    tiempo_espera = random.uniform(5, 10)
    print(f"    ... Pausa de seguridad ({tiempo_espera:.1f}s) ...\n")
    time.sleep(tiempo_espera)

print("--- ¡PROCESO COMPLETADO! ---")