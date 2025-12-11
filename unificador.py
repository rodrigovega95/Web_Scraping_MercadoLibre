import pandas as pd
import glob
import os

print("--- INICIANDO UNIFICACIÓN DE ARCHIVOS ---")

# 1. Buscamos todos los archivos .xlsx en la carpeta actual
# El asterisco * funciona como comodín: "cualquier_cosa.xlsx"
archivos_excel = glob.glob("*.xlsx")

nombre_final = "productos.xlsx"

# Si el archivo final ya existe de una prueba anterior, lo sacamos de la lista
# para no intentar unirlo consigo mismo (eso daría error o duplicados).
if nombre_final in archivos_excel:
    archivos_excel.remove(nombre_final)

lista_de_tablas = []

print(f"Se encontraron {len(archivos_excel)} archivos para unir.\n")

for archivo in archivos_excel:
    try:
        # Leemos el archivo individual
        df_temp = pd.read_excel(archivo)
        
        # TRUCO PRO: Agregamos una columna nueva con el nombre del archivo
        # Así sabrás de qué categoría vino cada producto en la tabla final.
        nombre_categoria = os.path.splitext(archivo)[0] # Quita el .xlsx
        df_temp['Categoría'] = nombre_categoria
        
        # Agregamos a nuestra lista maestra
        lista_de_tablas.append(df_temp)
        print(f"  [OK] Procesado: {archivo} ({len(df_temp)} filas)")
        
    except Exception as e:
        print(f"  [ERROR] No se pudo leer {archivo}: {e}")

# 2. Unimos todo (Concatenar)
if lista_de_tablas:
    # pd.concat toma la lista de DataFrames y los pega uno abajo del otro
    df_final = pd.concat(lista_de_tablas, ignore_index=True)
    
    # Reordenamos columnas para que 'Categoría' aparezca primero (estético)
    cols = ['Categoría'] + [c for c in df_final.columns if c != 'Categoría']
    df_final = df_final[cols]
    
    # Guardamos
    df_final.to_excel(nombre_final, index=False)
    
    print("\n" + "="*40)
    print(f"¡ÉXITO! Archivo maestro creado: {nombre_final}")
    print(f"Total de productos recopilados: {len(df_final)}")
    print("="*40)
else:
    print("No se encontraron archivos Excel para unir.")