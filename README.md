# Proyecto Final · Caso 1: Banca Horizonte — Morosidad y rentabilidad de la cartera de crédito

Maestría en Big Data y Ciencias de Datos · Fundamentos de Ciencias de Datos · Universidad Latina de Panamá
Estudiantes: Maureen Michelle Cuevas Wolfschoon, Rigoberto Mike Moreno Quirós, Julio Vásquez Martínez · Profesor: Mgtr. Miguel A. Villarreal G.

## Pregunta central
¿Qué productos, sucursales y clientes generan más ganancia y más riesgo de no pagar, y qué debe hacer la gerencia el próximo trimestre?

## Qué hay en cada carpeta
```
datos/
  generar_datos.py              # cómo se simularon los datos (ajustados a cifras de APC Experian y la SBP)
  crudos/                       # ventas de Panamá, David y Colón (cada una con su formato), cartera y metas
  procesados/                   # base central, cartera con probabilidad de mora, lista de cobranza, resultados
notebooks/
  caso1_banca_horizonte.ipynb   # unir y limpiar → colocación → morosidad → perfil → modelo → provisiones y metas
excel/
  Tablero_Banca_Horizonte.xlsx  # tablero con tablas (SUMIFS) y gráficos
figuras/                        # gráficos del informe
informe/                        # informe (Word) y presentación (PowerPoint)
```

## Trabajo en equipo
Los tres integrantes participamos en todas las etapas: limpieza de datos (Python), tablero (Excel), modelo (scikit-learn), informe, presentación y repositorio.

## Cómo ejecutar el cuaderno
**Opción fácil (sin instalar nada):** abrirlo en Google Colab con este enlace y elegir *Entorno de ejecución → Ejecutar todas*:
https://colab.research.google.com/github/mikecaf7/proyecto-banca-horizonte/blob/main/notebooks/caso1_banca_horizonte.ipynb

**En la computadora (Anaconda o Python):**
```bash
pip install pandas numpy matplotlib scikit-learn jupyter
cd notebooks
jupyter notebook caso1_banca_horizonte.ipynb
```

## Nota
Los datos son simulados con fines académicos, pero ajustados a cifras públicas del sistema bancario panameño.
