#!/usr/bin/env python3
"""Genera las portadas 1100x600 del blog (diseño aprobado el 30/11/2026).

- Nota con foto propia (está en FOTOS): la foto a sangre completa, degradado abajo, título blanco, raya roja y logo.
- Nota sin foto: plantilla "lámina" clara con la imagen del equipo.
El diseño negro con barra roja anterior quedó reemplazado: no volver a usarlo.

Escribe en assets/img/blog/<slug>.webp. Después correr scripts/generate_thumbs.py (miniaturas de assets/img/blog/t/).
Requiere Chrome (headless) y Pillow.
Uso: python3 scripts/generate_blog_thumbs.py [slug-prefijo ...]
"""
import html, json, os, sys, tempfile
from pathlib import Path
from PIL import Image, ImageChops

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from captura import Chrome
P = "assets/img/productos/"

# slug-prefijo: (kicker, título, subtítulo, [imágenes de producto])
SPEC = {
 "hofmann-geoliner-880": ("NOVEDAD · HOFMANN", "Hofmann Geoliner 880", "Alineadora 3D de paso directo con IA", ["alineadora-3d-hofmann-geoliner-880"]),
 "como-centrar-una-rueda": ("GUÍA TÉCNICA · BALANCEO", "Cómo centrar una rueda en la balanceadora", "Conos, tuercas rápidas y adaptadores", ["set-de-4-conos-de-centrado-haweka", "tuerca-rapida-progrip-haweka"]),
 "mantenimiento-de-un-elevador": ("GUÍA TÉCNICA · ELEVADORES", "Mantenimiento de un elevador de taller", "Checklist diario, mensual y anual", ["elevador-dos-columnas-rotary-lift-spoa10"]),
 "que-compresor-y-red-de-aire": ("GUÍA TÉCNICA · AIRE COMPRIMIDO", "Qué compresor y qué red de aire necesita tu taller", "Caudal, presión y red de cañerías", ["llave-pistola-neumatica-de-impacto-kuani-ki-1481"]),
 "instalamos-tres-elevadores": ("INSTALACIÓN · ELEVADORES", "Tres elevadores para Punto Flash", "Instalación de elevadores de dos columnas", ["elevador-dos-columnas-4-toneladas-trivium-pro-monofasico"]),
 "que-tipo-de-elevador-elegir": ("GUÍA TÉCNICA · ELEVADORES", "Qué elevador elegir para cambio de aceite", "Cómo elegir según tu lubricentro", ["elevador-tijera-corto-3-toneladas-trivium-pro-e30-monofasico"]),
 "servicios-integrales": ("SERVICIOS · TODO EL PAÍS", "Servicios integrales para tus máquinas", "Instalación, mantenimiento y más en toda Argentina", ["@assets/img/servicio-posventa-trivium.webp"]),
 "geoliner-630": ("PRODUCTO · ALINEADORAS", "Geoliner 630", "La alineadora 3D compacta que revoluciona los talleres", ["alineadora-3d-para-autos-hofmann-geoliner-630"]),
 "la-importancia-del-mantenimiento": ("CASO DE ÉXITO · MANTENIMIENTO", "Mantenimiento preventivo en equipos de taller", "Caso exitoso: Lions Group", ["elevador-dos-columnas-rotary-lift-spoa10"]),
 "especificaciones-del-piso": ("GUÍA TÉCNICA · INSTALACIÓN", "El piso para un elevador de dos columnas", "Especificaciones para la instalación", ["elevador-dos-columnas-rotary-lift-spoa10-trio"]),
 "geometria-de-ruedas": ("GUÍA TÉCNICA · ALINEACIÓN", "Geometría de ruedas", "Todo lo que necesitás saber para mantener tu vehículo", ["alineadora-3d-para-autos-hofmann-geoliner-609"]),
 "instalamos-una-josam": ("INSTALACIÓN · ALINEADORAS", "Josam CV-Aligner en Mendoza", "Tecnología Snap-on para alinear vehículos pesados", ["alineadora-para-camiones-con-tecnologia-de-camara-josam-cv-aligner"]),
 "equipamiento-completo-para-repuestera": ("INSTALACIÓN · TRIVIUM PRO", "Repuestera del Milagro", "Nueva instalación Trivium Pro en Las Lajitas, Salta", ["balanceadora-con-pantalla-y-puntero-laser-g66"]),
 "errores-comunes": ("GUÍA TÉCNICA · BALANCEO", "Errores comunes al usar una balanceadora", "Y cómo evitarlos", ["balanceadora-de-ruedas-hofmann-geodyna-7200-para-gomeria"]),
 "como-se-alinea": ("GUÍA TÉCNICA · ALINEACIÓN", "¿Cómo se alinea un vehículo con una alineadora 3D?", "Guía de alineación 3D", ["alineadora-3d-para-autos-hofmann-geoliner-609"]),
 "hofmann-y-john-bean": ("MARCAS · HOFMANN · JOHN BEAN", "Hofmann y John Bean", "Dos marcas, una misma tecnología", ["alineadora-3d-hofmann-geoliner-880"]),
 "por-que-es-tan-importante": ("GUÍA TÉCNICA · ALINEADORAS", "Mantené actualizada tu alineadora", "Hofmann y John Bean", ["alineadora-3d-para-autos-hofmann-geoliner-630"]),
 "por-que-elegir-un-elevador": ("GUÍA TÉCNICA · ELEVADORES", "Brazos All-Vehicle de Rotary Lift", "Por qué elegir un elevador con brazos All-Vehicle", ["elevador-dos-columnas-spo55"]),
 "para-que-sirve-el-brazo": ("GUÍA TÉCNICA · DESARMADORAS", "El brazo auxiliar de la desarmadora", "Para qué sirve en neumáticos run-flat", ["brazo-auxiliar-para-neumaticos-run-flat-y-de-talon-bajo"]),
 "alineacion-de-colectivos": ("CASO · ALINEACIÓN DE PESADOS", "Alineación de colectivos", "Tecnología sueca: Josam CV-Aligner", ["alineadora-para-camiones-con-tecnologia-de-camara-josam-cv-aligner"]),
 "formacion-tecnica": ("CAPACITACIÓN · ALINEADORAS", "Formación técnica en Geoliner 630", "Neumáticos Pons – Córdoba", ["alineadora-3d-para-autos-hofmann-geoliner-630"]),
 "cuanto-espacio-dejar": ("GUÍA TÉCNICA · INSTALACIÓN", "Espacio entre alineadora y elevador", "Recomendaciones para una instalación óptima", ["elevador-tijera-largo-con-kit-de-alineacion"]),
 "la-importancia-de-balancear": ("GUÍA TÉCNICA · BALANCEO", "La importancia de balancear ruedas", "Beneficios clave para talleres y gomerías", ["balanceadora-de-ruedas-hofmann-geodyna-7600p"]),
 "ventajas-de-la-alineacion-de-camiones": ("GUÍA TÉCNICA · PESADOS", "Alineación de camiones", "Ventajas para empresas de mantenimiento", ["alineadora-para-camiones-con-tecnologia-de-camara-josam-cv-aligner"]),
 "capacitacion-y-puesta": ("SERVICIO · ALINEADORAS", "Capacitación y puesta en marcha", "Alineadora Hofmann Geoliner 630", ["alineadora-3d-para-autos-hofmann-geoliner-630"]),
 "existen-diferencias-reales": ("MARCAS · HOFMANN · JOHN BEAN", "Hofmann vs. John Bean", "¿Existen diferencias reales entre sus máquinas?", ["balanceadora-de-ruedas-hofmann-geodyna-9000p"]),
 "elevador-de-4-columnas-vs": ("GUÍA TÉCNICA · ELEVADORES", "4 columnas vs. tijera larga", "Cuál elegir para alineación", ["elevador-4-columnas-unite-pl-fs50", "elevador-tijera-largo-con-kit-de-alineacion"]),
 "balanceadoras-de-ruedas-con": ("GUÍA TÉCNICA · BALANCEO", "Balanceadoras: con o sin monitor", "Cuál elegir", ["balanceadora-con-pantalla-y-puntero-laser-g66", "balanceadora-de-ruedas-s901-trivium-pro"]),
 "la-importancia-de-ofrecer": ("GUÍA TÉCNICA · SERVICIOS", "Rotación de neumáticos", "Un servicio para sumar en tu taller o gomería", ["elevador-tijera-4500-kg-pl45h-para-gomeria-rotacion-balanceo-trivium-pro"]),
 "como-funciona-la-alineacion-3d": ("GUÍA TÉCNICA · ALINEACIÓN", "Cómo funciona la alineación 3D", "Tecnología y beneficios", ["alineadora-3d-hofmann-geoliner-880"]),
 "autocalibracion": ("GUÍA TÉCNICA · BALANCEO", "Autocalibración de balanceadoras", "Qué es y por qué es importante", ["balanceadora-de-ruedas-hofmann-geodyna-7400l"]),
 "como-elegir-la-alineadora": ("GUÍA DE COMPRA · ALINEADORAS", "Cómo elegir la alineadora ideal", "Para tu taller", ["alineadora-3d-para-autos-hofmann-geoliner-609"]),
 "como-elegir-el-elevador": ("GUÍA DE COMPRA · ELEVADORES", "Elevador para hacer alineación", "Cómo elegir el adecuado", ["elevador-tijera-alineacion-forward-lift-nbs40a-48"]),
 "diferencias-entre-maquinas": ("GUÍA TÉCNICA · TALLER", "Motores monofásicos y trifásicos", "Ventajas de cada uno en las máquinas de taller", ["desarmadora-para-neumaticos-de-auto-y-camioneta-monfasica-24-pulgadas-trivium-pro"]),
 "diferencias-entre-elevadores": ("GUÍA DE COMPRA · ELEVADORES", "Piso libre vs. travesaño al piso", "Diferencias entre elevadores de 2 columnas", ["elevador-dos-columnas-cuatro-toneladas-piso-libre", "elevador-dos-columnas-4-toneladas-trivium-pro-monofasico"]),
 "entendiendo-la-configuracion": ("GUÍA TÉCNICA · PESADOS", "Qué es un camión 6×2", "Configuración y uso en Argentina", ["balanceadora-de-ruedas-para-camion-y-pesados-u850-150-kilos-trivium-pro"]),
 "como-manejar-un-taller": ("GUÍA PARA TALLERES", "Cómo manejar un taller de autos", "De forma eficiente", ["elevador-dos-columnas-rotary-lift-spoa10"]),
 "como-abrir-un-taller": ("GUÍA PARA EMPRENDEDORES", "Cómo abrir un taller de alineación y balanceo", "Equipos y pasos para empezar", ["alineadora-3d-para-autos-hofmann-geoliner-630", "balanceadora-de-ruedas-hofmann-geodyna-7200-para-gomeria"]),
 "como-funcionan-las-desarmadoras": ("GUÍA TÉCNICA · DESARMADORAS", "Desarmadoras para neumáticos run-flat", "Guía para talleres y gomerías", ["desarmadora-con-brazo-auxiliar-para-run-flat-1256-s-pro-trivium-center"]),
 "los-beneficios-de-tener": ("GUÍA TÉCNICA · ALINEADORAS", "Una alineadora en tu taller", "Beneficios para talleres y gomerías", ["alineadora-3d-para-autos-hofmann-geoliner-609"]),
 "alineadoras-5d": ("GUÍA TÉCNICA · ALINEACIÓN", "Alineadoras 5D", "El mito de las «dimensiones» en equipos de alineación", ["alineadora-3d-para-autos-hofmann-geoliner-630"]),
 "como-funciona-una-alineadora": ("GUÍA TÉCNICA · ALINEADORAS", "Cómo funciona una alineadora", "Y su importancia en talleres y gomerías", ["alineadora-3d-para-autos-hofmann-geoliner-609"]),
 "como-mantener-tu-desarmadora": ("GUÍA TÉCNICA · DESARMADORAS", "Mantené tu desarmadora", "Mantenimiento preventivo en óptimas condiciones", ["desarmadora-para-neumaticos-de-auto-y-camioneta-monfasica-24-pulgadas-trivium-pro"]),
 "por-que-incorporar": ("GUÍA DE COMPRA · BALANCEADORAS", "Una balanceadora para tu gomería", "Por qué es una decisión inteligente", ["balanceadora-de-ruedas-hofmann-geodyna-7100-para-gomeria"]),
 "como-instalar-una-gomeria": ("GUÍA PARA EMPRENDEDORES", "Cómo instalar una gomería", "Guía completa para emprender con éxito", ["desarmadora-hofmann-monty-1270-con-desmontadora-de-neumaticos", "balanceadora-de-ruedas-hofmann-geodyna-7200-para-gomeria"]),
 "como-empezar-un-lubricentro": ("BLOG · LUBRICENTROS", "Cómo empezar un lubricentro", "Equipamiento y recomendaciones clave", ["elevador-dos-columnas-6000-kg-vehiculos-electricos"]),
 "equipamiento-esencial": ("GUÍA PARA EMPRENDEDORES", "Equipamiento para tu taller de neumáticos", "Lo esencial para empezar", ["desarmadora-hofmann-monty-3300-20-con-desmontadora-de-neumaticos", "balanceadora-de-ruedas-hofmann-geodyna-7200-para-gomeria"]),
 "certificacion-ali": ("GUÍA TÉCNICA · ELEVADORES", "Certificación ALI", "Qué es y por qué importa al elegir un elevador", ["elevador-dos-columnas-challenger-lifts-vle10"]),
 "las-maquinas-del-taller": ("CASO · TRIVIUM ARGÜELLO", "Las máquinas del taller Trivium Argüello", "Alineación, arme y desarme, balanceo", ["alineadora-3d-para-autos-hofmann-geoliner-630"]),
 "es-rentable-una-gomeria-como-calcular-ganancias-": ("GUÍA DE NEGOCIO · GOMERÍAS", "¿Es rentable una gomería?", "Ingresos, costos y punto de equilibrio", ["elevador-tijera-4500-kg-pl45h-para-gomeria-rotacion-balanceo-trivium-pro", "balanceadora-con-pantalla-y-puntero-laser-g66"]),
 "es-rentable-un-lubricentro-como-calcular-la-gana": ("GUÍA DE NEGOCIO · LUBRICENTROS", "¿Es rentable un lubricentro?", "Ganancia por servicio y punto de equilibrio", ["elevador-tijera-corto-3-toneladas-trivium-pro-e30-monofasico"]),
 "es-rentable-un-taller-mecanico-como-calcular-gan": ("GUÍA DE NEGOCIO · TALLERES", "¿Es rentable un taller mecánico?", "Ganancias, costos y equipos necesarios", ["elevador-dos-columnas-4-toneladas-trivium-pro-monofasico"]),
 "es-rentable-un-taller-de-alineacion-y-balanceo-i": ("GUÍA DE NEGOCIO · ALINEACIÓN Y BALANCEO", "¿Es rentable un taller de alineación y balanceo?", "Inversión, retorno y punto de equilibrio", ["alineadora-3d-para-autos-hofmann-geoliner-630"]),
 "como-abrir-un-taller-de-frenos-equipamiento-serv": ("GUÍA DE NEGOCIO · TALLER DE FRENOS", "Cómo abrir un taller de frenos", "Equipamiento, servicios y rentabilidad", ["elevador-tijera-rotary-lift-baja-altura"]),
 "elevador-tijera-tipos-capacidades-y-cual-elegir-": ("GUÍA DE COMPRA · ELEVADORES TIJERA", "Elevador tijera: cuál elegir", "Tipos, capacidades y usos", ["elevador-tijera-largo-con-kit-de-alineacion"]),
 "elevador-tijera-movil-para-detailing-por-que-con": ("GUÍA DE COMPRA · DETAILING", "Elevador tijera móvil para detailing", "Por qué conviene y cómo elegirlo", ["elevador-tijera-portatil-trivium-pro-b30m"]),
 "como-montar-un-taller-de-detailing-equipamiento-": ("GUÍA DE NEGOCIO · DETAILING", "Cómo montar un taller de detailing", "Equipamiento y servicios que más rinden", ["rmr6"]),
 "elevador-tijera-de-sobrepiso-plancha-elevadora-p": ("GUÍA DE COMPRA · GOMERÍAS", "Plancha elevadora para gomería", "Elevador tijera de sobrepiso: ventajas y modelos", ["elevador-tijera-ultradelgado-unite-pl-b30y", "elevador-tijera-4500-kg-pl45h-para-gomeria-rotacion-balanceo-trivium-pro"]),
 "como-elegir-una-desarmadora-de-neumaticos-tipos-": ("GUÍA DE COMPRA · DESARMADORAS", "Cómo elegir una desarmadora de neumáticos", "Tipos, tamaños y modelos", ["desarmadora-para-neumaticos-de-auto-y-camioneta-monfasica-24-pulgadas-trivium-pro"]),
 "elevador-de-4-columnas-para-que-sirve-capacidade": ("GUÍA DE COMPRA · ELEVADORES 4 COLUMNAS", "Elevador de 4 columnas: para qué sirve", "Capacidades y cuándo conviene", ["elevador-4-columnas-unite-pl-fs50"]),
 "como-elegir-un-elevador-de-2-columnas-capacidad-": ("GUÍA DE COMPRA · ELEVADORES 2 COLUMNAS", "Cómo elegir un elevador de 2 columnas", "Capacidad, brazos y altura", ["elevador-dos-columnas-rotary-lift-spoa10"]),
 "servicios-para-sumar-ticket-en-una-gomeria-y-que": ("GUÍA DE NEGOCIO · GOMERÍAS", "Servicios para sumar ticket en tu gomería", "Qué ofrecer y qué equipos necesitás", ["balanceadora-de-ruedas-hofmann-geodyna-7600p"]),
 "como-equipar-un-taller-para-autos-electricos-e-h": ("GUÍA TÉCNICA · VEHÍCULOS ELÉCTRICOS", "Taller para autos eléctricos e híbridos", "Elevador, baterías y herramientas", ["elevador-dos-columnas-6000-kg-vehiculos-electricos", "elevador-de-baterias-para-autos-electricos"]),
 "como-montar-una-gomeria-para-camiones-y-vehiculo": ("GUÍA DE NEGOCIO · GOMERÍA DE CAMIONES", "Cómo montar una gomería para camiones", "Equipos necesarios para vehículos pesados", ["desarmadora-para-ruedas-de-camiones-monty-4250p", "balanceadora-para-ruedas-de-camion-geodyna-980l"]),
 "como-montar-un-taller-de-motos-elevador-y-equipa": ("GUÍA DE NEGOCIO · TALLER DE MOTOS", "Cómo montar un taller de motos", "Elevador y equipamiento necesario", ["elevador-para-moto-direct-lift-procycle-dt", "elevador-para-motos-mt07-trivium-center-454-kilos"]),
 "como-elegir-una-balanceadora-de-ruedas-capacidad": ("GUÍA DE COMPRA · BALANCEADORAS", "Cómo elegir una balanceadora de ruedas", "Capacidad, tecnología y modelos", ["balanceadora-de-ruedas-hofmann-geodyna-7400l"]),
 "cuanto-cuesta-un-elevador-para-taller-que-influy": ("GUÍA DE COMPRA · ELEVADORES", "¿Cuánto cuesta un elevador para taller?", "Qué influye en el precio y cómo comparar", ["elevador-dos-columnas-rotary-lift-spoa10", "elevador-tijera-corto-3-toneladas-trivium-pro-e30-monofasico"]),
 "rotary-lift-o-trivium-pro-que-linea-conviene-seg": ("GUÍA DE COMPRA · MARCAS", "Rotary Lift o Trivium Pro", "Qué línea conviene según tu taller", ["elevador-dos-columnas-rotary-lift-spoa10", "elevador-dos-columnas-4-toneladas-trivium-pro-monofasico"]),
 "trivium-center-ahora-es-trivium-pro-que-cambia-y": ("NOVEDADES · TRIVIUM PRO", "Trivium Center ahora es Trivium Pro", "Qué cambia y dónde encontrarnos", ["elevador-dos-columnas-4-toneladas-trivium-pro-monofasico"]),
 "que-equipos-necesita-un-taller-mecanico-lista-co": ("GUÍA PARA EMPRENDEDORES", "Equipos para un taller mecánico", "Lista completa por prioridad", ["elevador-dos-columnas-4-toneladas-trivium-pro-monofasico", "balanceadora-de-ruedas-hofmann-geodyna-7600p"]),
 "rotary-lift-en-argentina-elevadores-para-taller-": ("MARCAS PREMIUM · ROTARY LIFT", "Rotary Lift en Argentina", "Elevadores premium y certificación ALI", ["elevador-dos-columnas-rotary-lift-spoa10", "elevador-dos-columnas-spo55"]),
 "challenger-lifts-elevadores-snap-on-que-ofrecen-": ("MARCAS PREMIUM · CHALLENGER LIFTS", "Challenger Lifts (Snap-on)", "Elevadores premium certificados ALI", ["elevador-dos-columnas-challenger-lifts-vle10"]),
 "direct-lift-y-forward-lift-las-lineas-de-rotary-": ("MARCAS PREMIUM · DIRECT LIFT Y FORWARD LIFT", "Direct Lift y Forward Lift", "Tijeras, estacionamiento y motos", ["elevador-para-moto-direct-lift-procycle-dt"]),
 "hofmann-equipos-de-taller-premium-alineadoras-ba": ("MARCAS PREMIUM · HOFMANN", "Hofmann: equipos premium de taller", "Alineadoras, balanceadoras y desarmadoras", ["alineadora-3d-hofmann-geoliner-880", "balanceadora-de-ruedas-hofmann-geodyna-7400l"]),
 "alineadoras-hofmann-geoliner-comparativa-320-609": ("GUÍA DE COMPRA · ALINEADORAS HOFMANN", "Alineadoras Hofmann Geoliner", "Comparativa 320, 609, 630 y 880", ["alineadora-3d-para-autos-hofmann-geoliner-630", "alineadora-3d-hofmann-geoliner-880"]),
 "balanceadoras-hofmann-geodyna-cual-elegir-7100-7": ("GUÍA DE COMPRA · BALANCEADORAS HOFMANN", "Balanceadoras Hofmann Geodyna", "Cuál elegir según tu volumen de trabajo", ["balanceadora-de-ruedas-hofmann-geodyna-7400l", "balanceadora-de-ruedas-hofmann-geodyna-78002p"]),
 "desarmadoras-hofmann-monty-cual-elegir-1270-3300": ("GUÍA DE COMPRA · DESARMADORAS HOFMANN", "Desarmadoras Hofmann Monty", "Cuál elegir: 1270, 3300, 8800 y 4250P", ["desarmadora-hofmann-monty-3300-20-con-desmontadora-de-neumaticos", "desarmadora-para-ruedas-de-camiones-monty-4250p"]),
 "taller-premium-o-taller-economico-dos-formas-de-": ("GUÍA DE COMPRA · EQUIPAR UN TALLER", "Taller premium o económico", "Rotary, Hofmann y Trivium Pro", ["elevador-dos-columnas-rotary-lift-spoa10", "elevador-dos-columnas-4-toneladas-trivium-pro-monofasico"]),
 "trivium-pro-la-linea-economica-que-es-que-incluy": ("MARCAS · TRIVIUM PRO", "Trivium Pro: la línea económica", "Qué incluye y para quién es", ["elevador-dos-columnas-4-toneladas-trivium-pro-monofasico", "balanceadora-con-pantalla-y-puntero-laser-g66"]),
 "neumaticos-trivium-la-gomeria-de-cordoba-donde-u": ("NEUMÁTICOS TRIVIUM · CÓRDOBA", "Neumáticos Trivium", "La gomería del grupo: Córdoba y San Justo", ["alineadora-3d-para-autos-hofmann-geoliner-630", "desarmadora-con-brazo-auxiliar-para-run-flat-1256-s-pro-trivium-center"]),
 "reparacion-de-pinchaduras-en-la-gomeria-procedim": ("GUÍA TÉCNICA · GOMERÍA", "Reparación de pinchaduras", "Procedimiento, parches y herramientas", ["desarmadora-hofmann-monty-1270-con-desmontadora-de-neumaticos"]),
 "tuercas-y-bulones-de-seguridad-en-el-taller-colo": ("GUÍA TÉCNICA · GOMERÍA", "Tuercas de seguridad", "Colocación, extracción y herramientas", ["llave-pistola-neumatica-de-impacto-kuani-ki-1481"]),
 "reparar-esparragos-de-maza-y-roscas-danadas-en-e": ("GUÍA TÉCNICA · GOMERÍA", "Espárragos y roscas", "Reparación en el taller: herramientas y procedimiento", ["elevador-de-ruedas-para-balanceadoras-u-l01"]),
 "donde-colocar-los-neumaticos-nuevos-como-asesorar": ("GUÍA TÉCNICA · GOMERÍA", "Dónde colocar los neumáticos nuevos", "Cómo asesorar al cliente en el mostrador", ["desarmadora-hofmann-monty-3300-20-con-desmontadora-de-neumaticos", "balanceadora-de-ruedas-hofmann-geodyna-7600p"]),
 "neumaticos-direccionales-asimetricos-y-4x4": ("GUÍA TÉCNICA · GOMERÍA", "Errores de montaje en la gomería", "Direccionales, asimétricos y 4x4", ["desarmadora-hofmann-monty-1270-con-desmontadora-de-neumaticos"]),
 "arme-y-desarme-y-rotacion-los-servicios-base-de-": ("GUÍA TÉCNICA · GOMERÍA", "Arme, desarme y rotación", "Los servicios base y el equipo que necesitan", ["desarmadora-hofmann-monty-3300-20-con-desmontadora-de-neumaticos", "elevador-tijera-4500-kg-pl45h-para-gomeria-rotacion-balanceo-trivium-pro"]),
 "gomeria-en-buenos-aires-equipamiento-y-servicios": ("GUÍA PARA GOMERÍAS · BUENOS AIRES", "Gomería en Buenos Aires", "Equipamiento y servicios para el oeste del conurbano", ["balanceadora-de-ruedas-hofmann-geodyna-7400l", "alineadora-3d-para-autos-hofmann-geoliner-630"]),
 "cuanto-cuesta-equipar-un-taller-rangos-de-refere": ("GUÍA · INVERSIÓN", "Cuánto cuesta equipar un taller", "Rangos de referencia por equipo y por tipo de taller", ["elevador-dos-columnas-rotary-lift-spoa10", "balanceadora-de-ruedas-hofmann-geodyna-7600p"]),
 "en-cuanto-tiempo-se-paga-un-equipo-de-taller-eje": ("GUÍA · RETORNO", "En cuánto tiempo se paga un equipo", "Fórmula y tres escenarios de volumen", ["alineadora-3d-para-autos-hofmann-geoliner-630"]),
 "elevador-usado-o-nuevo-cual-conviene-para-tu-tal": ("GUÍA · COMPRA", "Elevador usado o nuevo", "Qué conviene y qué revisar", ["elevador-dos-columnas-rotary-lift-spoa10"]),
 "rotary-lift-spoa10-vs-challenger-vle10-vs-triviu": ("COMPARATIVA · ELEVADORES", "SPOA10 vs VLE10 vs PL-4.0-2A", "Tres elevadores de dos columnas", ["elevador-dos-columnas-rotary-lift-spoa10", "elevador-dos-columnas-challenger-lifts-vle10"]),
 "elevador-de-2-columnas-vs-4-columnas-cual-convie": ("COMPARATIVA · ELEVADORES", "Elevador de 2 vs 4 columnas", "Cuál conviene según tu trabajo", ["elevador-dos-columnas-cuatro-toneladas-piso-libre", "elevador-4-columnas-unite-pl-fs50"]),
 "balanceadora-trivium-pro-vs-hofmann-geodyna-cual": ("COMPARATIVA · BALANCEADORAS", "Trivium Pro vs Hofmann Geodyna", "Balanceadoras: cuál conviene", ["balanceadora-con-pantalla-y-puntero-laser-g66", "balanceadora-de-ruedas-hofmann-geodyna-7100-para-gomeria"]),
 "desarmadora-trivium-pro-vs-hofmann-monty-cual-co": ("COMPARATIVA · DESARMADORAS", "Trivium Pro vs Hofmann Monty", "Desarmadoras: cuál conviene", ["desarmadora-con-brazo-auxiliar-para-run-flat-1256-s-pro-trivium-center", "desarmadora-hofmann-monty-1270-con-desmontadora-de-neumaticos"]),
 "preguntas-rapidas-sobre-elevadores-de-taller-res": ("PREGUNTAS RÁPIDAS · ELEVADORES", "Preguntas rápidas sobre elevadores", "Respuestas cortas para talleres", ["elevador-dos-columnas-rotary-lift-spoa10"]),
 "preguntas-rapidas-sobre-alineadoras-y-balanceado": ("PREGUNTAS RÁPIDAS · ALINEACIÓN", "Preguntas rápidas: alineadoras y balanceadoras", "Respuestas cortas para talleres y gomerías", ["alineadora-3d-para-autos-hofmann-geoliner-630", "balanceadora-de-ruedas-hofmann-geodyna-7600p"]),
 "preguntas-rapidas-sobre-gomerias-y-desarmadoras-": ("PREGUNTAS RÁPIDAS · GOMERÍA", "Preguntas rápidas sobre gomerías", "Respuestas cortas para armar tu gomería", ["desarmadora-con-brazo-auxiliar-para-run-flat-1256-s-pro-trivium-center"]),
 "alineacion-y-balanceo-en-que-se-diferencian-y": ('GUÍA TÉCNICA · ALINEACIÓN Y BALANCEO', 'Alineación y balanceo: la diferencia', 'Qué corrige cada una y cuándo hace falta', ['alineadora-3d-para-autos-hofmann-geoliner-630', 'balanceadora-de-ruedas-hofmann-geodyna-7600p']),
 "sintomas-de-un-auto-desalineado-o-desbalancea": ('GUÍA TÉCNICA · DIAGNÓSTICO', 'Síntomas de desalineación y desbalanceo', 'Cómo diagnosticar en el mostrador', ['alineadora-3d-para-autos-hofmann-geoliner-609']),
 "cada-cuantos-kilometros-alinear-balancear-y-r": ('GUÍA TÉCNICA · MANTENIMIENTO', 'Cada cuántos km alinear, balancear y rotar', 'Intervalos de referencia y recordatorio al cliente', ['balanceadora-de-ruedas-hofmann-geodyna-7400l', 'alineadora-3d-para-autos-hofmann-geoliner-630']),
 "desgaste-irregular-de-neumaticos-que-dice-cad": ('GUÍA TÉCNICA · DIAGNÓSTICO', 'Desgaste irregular de neumáticos', 'Qué dice cada patrón y cómo explicarlo', ['alineadora-3d-para-autos-hofmann-geoliner-630']),
 "presion-de-neumaticos-como-asesorar-al-client": ('GUÍA TÉCNICA · GOMERÍA', 'Presión de neumáticos', 'Cómo asesorar al cliente en la gomería', ['inflador-de-neumaticos-unite', 'inflador-de-neumaticos-digital-ki-79d01']),
 "nitrogeno-en-neumaticos-conviene-ofrecerlo-en": ('GUÍA TÉCNICA · GOMERÍA', 'Nitrógeno en neumáticos', '¿Conviene ofrecerlo en la gomería?', ['inflador-de-neumaticos-unite']),
 "cambio-de-valvulas-de-neumaticos-un-servicio-": ('GUÍA TÉCNICA · GOMERÍA', 'Cambio de válvulas de neumáticos', 'Un servicio chico que conviene hacer siempre', ['desarmadora-hofmann-monty-1270-con-desmontadora-de-neumaticos']),
 "que-incluye-un-presupuesto-de-neumaticos-como": ('GUÍA DE NEGOCIO · GOMERÍAS', 'Qué incluye un presupuesto de neumáticos', 'Cómo armarlo para que el cliente compare con claridad', ['balanceadora-de-ruedas-hofmann-geodyna-7600p']),
 "como-distribuir-un-taller-layout-y-circulacio": ('GUÍA TÉCNICA · INSTALACIÓN', 'Cómo distribuir un taller', 'Layout y circulación de vehículos', ['elevador-dos-columnas-rotary-lift-spoa10-trio']),
 "que-capacidad-de-elevador-necesito-para-picku": ('GUÍA DE COMPRA · ELEVADORES', 'Capacidad de elevador para pickups y SUV', 'Cómo elegir con margen', ['elevador-dos-columnas-6000-kg-vehiculos-electricos', 'elevador-4-columnas-unite-pl-fs50']),
 "sensores-tpms-en-el-taller-que-son-y-que-hay-": ('GUÍA TÉCNICA · GOMERÍA', 'Sensores TPMS en el taller', 'Qué hay que saber antes de ofrecer el servicio', ['desarmadora-con-brazo-auxiliar-para-run-flat-1256-s-pro-trivium-center']),
 "calibracion-adas-y-alineacion-en-autos-nuevos": ('GUÍA TÉCNICA · ALINEACIÓN', 'Calibración ADAS y alineación', 'Qué tiene que saber el taller con autos nuevos', ['alineadora-3d-hofmann-geoliner-880']),
 "llave-de-impacto-neumatica-como-elegir-torque": ('GUÍA DE COMPRA · HERRAMIENTAS NEUMÁTICAS', 'Llave de impacto neumática: cómo elegir', 'Torque, tamaño y uso en la gomería', ['llave-pistola-neumatica-de-impacto-kuani-ki-1488', 'llave-de-impacto-neumatica-kuani-ki-1481-mt']),
 "checklist-de-seguridad-para-un-taller-elevado": ('GUÍA TÉCNICA · SEGURIDAD', 'Checklist de seguridad para un taller', 'Elevadores, aire comprimido y pisos', ['elevador-dos-columnas-challenger-lifts-vle10']),
 "alineacion-de-camiones-con-eje-desplazado": ("GUÍA TÉCNICA · CAMIONES", "Camión con un eje desplazado", "La referencia está en la línea central del chasis", ["alineadora-para-camiones-con-tecnologia-de-camara-josam-cv-aligner"]),
 "alineacion-de-flotas-y-camiones-como-ofrecer-": ('GUÍA DE NEGOCIO · FLOTAS', 'Alineación de flotas y camiones', 'Cómo ofrecer el servicio a empresas', ['alineadora-para-camiones-con-tecnologia-de-camara-josam-cv-aligner']),
 "como-cotizar-una-instalacion-de-equipos-que-h": ('GUÍA PARA TALLERES · INSTALACIÓN', 'Cómo cotizar una instalación', 'Qué preparar antes de que lleguen los equipos', ['elevador-dos-columnas-4-toneladas-trivium-pro-monofasico']),
}

FOTOS = {  # slug-prefijo: (foto de scripts/portadas_fotos/, encuadre)
 "alineacion-de-camiones-con-eje-desplazado": ("josam-cabezal", "50% 52%"),
 "instalamos-una-josam-cv-aligner": ("josam-mendoza", "50% 30%"),
 "formacion-tecnica-en-alineadora": ("capacitacion-pons", "50% 30%"),
 "equipamiento-completo-para-repuestera": ("repuestera", "55% 30%"),
 "capacitacion-y-puesta-en-marcha": ("capacitacion-rodavial", "50% 30%"),
 "servicios-integrales": ("puesta-en-marcha", "45% 20%"),
 "instalamos-tres-elevadores": ("punto-flash", "50% 30%"),
 "la-importancia-del-mantenimiento-preventivo": ("lions-group", "45% 30%"),
 "alineacion-de-colectivos": ("colectivos", "55% 40%"),
 "ventajas-de-la-alineacion-de-camiones": ("josam-rueda", "55% 40%"),
 "que-tipo-de-elevador-elegir": ("elevador-pickup", "50% 30%"),
 "como-manejar-un-taller": ("elevador-rotary", "40% 30%"),
 "cuanto-espacio-dejar": ("bahia-alineacion", "65% 50%"),
 "especificaciones-del-piso": ("piso-elevador", "50% 40%"),
 "como-se-alinea-un-vehiculo": ("target-3d", "50% 40%"),
 "geometria-de-ruedas": ("geometria", "55% 35%"),
 "como-funcionan-las-desarmadoras": ("runflat", "50% 15%"),
 "las-maquinas-del-taller": ("arguello-alineacion", "50% 20%"),
 "neumaticos-trivium-la-gomeria": ("arguello-fachada", "50% 30%"),
 "la-importancia-de-ofrecer": ("rotacion", "50% 25%"),
 "entendiendo-la-configuracion": ("camion-6x2", "50% 30%"),
 "como-elegir-el-elevador": ("tecnico-alineacion", "50% 25%"),
}

def trim(path, out):
    im = Image.open(path).convert("RGB")
    diff = ImageChops.difference(im, Image.new("RGB", im.size, (255, 255, 255))).convert("L").point(lambda v: 255 if v > 14 else 0)
    bb = diff.getbbox()
    if bb:
        pad = 4
        bb = (max(bb[0]-pad, 0), max(bb[1]-pad, 0), min(bb[2]+pad, im.width), min(bb[3]+pad, im.height))
        im = im.crop(bb)
    im.save(out)

BASE = """<!doctype html><meta charset="utf-8"><link href="https://fonts.googleapis.com/css2?family=Archivo:wdth,wght@62..125,100..900&display=swap" rel="stylesheet">
<style>*{margin:0;padding:0;box-sizing:border-box}body{width:1100px;height:600px;position:relative;overflow:hidden;font-family:Archivo,sans-serif}
h1{font-weight:800;letter-spacing:-.015em}</style>"""
LOGO = Path(ROOT, "assets/img/logo-trivium.svg").as_uri()

# Achica el título hasta que ninguna palabra se salga de la columna y el bloque no pise el rótulo.
AJUSTE = """(()=>{const h=document.querySelector('h1'),t=document.querySelector('.txt');let f=parseFloat(getComputedStyle(h).fontSize);
const mal=()=>h.scrollWidth>h.clientWidth+1||t.getBoundingClientRect().bottom>+t.dataset.fin||t.getBoundingClientRect().top<30;
while(mal()&&f>30)h.style.fontSize=(--f)+'px';return !mal()})()"""


def con_foto(kicker, titulo, foto, pos):
    fs = 54 if len(titulo) <= 34 else 46
    return BASE + f"""<style>body{{color:#fff;background:#12171b}}
.f{{position:absolute;inset:0;width:1100px;height:600px;object-fit:cover;object-position:{pos}}}
.v{{position:absolute;inset:0;background:linear-gradient(to top,rgba(10,13,16,.95) 0,rgba(10,13,16,.82) 24%,rgba(10,13,16,.34) 46%,rgba(10,13,16,0) 66%)}}
.txt{{position:absolute;left:48px;bottom:40px;width:820px}}
.k{{display:flex;align-items:center;gap:14px;font-size:21px;font-weight:700;font-stretch:76%;letter-spacing:.09em;text-transform:uppercase;margin-bottom:14px}}.k i{{width:54px;height:6px;background:#ff1e00}}
h1{{font-size:{fs}px;font-stretch:112%;line-height:1.06;text-shadow:0 2px 14px rgba(0,0,0,.45)}}
.logo{{position:absolute;right:36px;bottom:38px;height:54px}}</style>
<img class="f" src="{foto}"><div class="v"></div>
<div class="txt" data-fin="580"><div class="k"><i></i>{kicker}</div><h1>{titulo}</h1></div><img class="logo" src="{LOGO}">"""


def lamina(kicker, titulo, sub, imgs):
    fs = 60 if len(titulo) <= 28 else 54 if len(titulo) <= 38 else 47
    ims = "".join(f'<img src="{i}">' for i in imgs)
    return BASE + f"""<style>body{{background:#fff;color:#12171b}}
.fotos{{position:absolute;display:flex;align-items:center;justify-content:center;gap:14px;left:634px;top:56px;width:420px;height:488px}}
.fotos img{{object-fit:contain;mix-blend-mode:multiply;min-width:0;flex:1;height:100%;width:100%}}
h1{{font-size:{fs}px;font-stretch:118%;line-height:1.04}}
.marco{{position:absolute;inset:22px;border:2px solid #12171b}}
.col{{position:absolute;left:22px;top:22px;width:586px;height:556px;border-right:2px solid #12171b}}
.txt{{position:absolute;left:36px;top:40px;width:522px}}
.cota{{height:28px;margin:26px 0 14px;width:522px;position:relative}}
.cota i{{position:absolute;left:0;right:0;top:13px;height:3px;background:#ff1e00}}
.cota:before,.cota:after{{content:'';position:absolute;top:0;width:3px;height:28px;background:#ff1e00}}.cota:before{{left:0}}.cota:after{{right:0}}
.sub{{font-size:31px;line-height:1.25;color:#434d55;font-weight:500}}
.rot{{position:absolute;left:0;bottom:0;width:100%;height:86px;border-top:2px solid #12171b;display:flex}}
.rot>div{{display:flex;align-items:center;padding:0 28px}}
.rot .l{{border-right:2px solid #12171b}}.rot img{{height:44px}}.cat{{font-size:25px;line-height:1.1;font-stretch:76%;font-weight:700;letter-spacing:.05em;text-transform:uppercase}}</style>
<div class="fotos">{ims}</div><div class="marco"></div>
<div class="col"><div class="txt" data-fin="472"><h1>{titulo}</h1><div class="cota"><i></i></div><p class="sub">{sub}</p></div>
<div class="rot"><div class="l"><img src="{LOGO}"></div><div><span class="cat">{kicker}</span></div></div></div>"""


def main():
    only = sys.argv[1:]
    posts = json.load(open(os.path.join(ROOT, "data/blog.json"), encoding="utf-8"))
    tmp = tempfile.mkdtemp()
    sin_spec = []
    with Chrome() as chrome:
        for p in posts:
            if only and not any(p["slug"].startswith(o) for o in only):
                continue
            key = max((k for k in SPEC if p["slug"].startswith(k)), key=len, default=None)
            if not key:
                sin_spec.append(p["slug"])
                continue
            kicker, title, sub, imgs = SPEC[key]
            kicker, title, sub = (html.escape(x) for x in (kicker, title, sub))
            title = title.replace("PL-4.0-2A", '<span style="white-space:nowrap">PL-4.0-2A</span>')   # modelo: no partirlo
            foto = next((v for k, v in FOTOS.items() if p["slug"].startswith(k)), None)
            if foto:
                pagina = con_foto(kicker, title, Path(ROOT, "scripts/portadas_fotos", foto[0] + ".webp").as_uri(), foto[1])
            else:
                srcs = []
                for j, name in enumerate(imgs):
                    src = os.path.join(ROOT, name[1:] if name.startswith("@") else P + name + ".webp")
                    dst = os.path.join(tmp, f"{p['id']}_{j}.png")
                    trim(src, dst); srcs.append(Path(dst).as_uri())
                pagina = lamina(kicker, title, sub, srcs)
            h = Path(tmp, f"{p['id']}.html"); png = os.path.join(tmp, f"{p['id']}.png")
            h.write_text(pagina, encoding="utf-8")
            chrome.capturar(h.as_uri(), png, ajuste=AJUSTE)
            Image.open(png).convert("RGB").save(os.path.join(ROOT, p["image"]), "WEBP", quality=85)
            print("✔", "foto  " if foto else "lámina", p["slug"])
    if sin_spec:
        sys.exit("Sin portada (agregar a SPEC): " + ", ".join(sin_spec))


if __name__ == "__main__":
    main()
