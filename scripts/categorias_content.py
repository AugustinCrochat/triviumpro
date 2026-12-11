"""Contenido propio de cada categoría: frase de entrada, "¿Cuál me conviene?" y tabla.

Lo usa scripts/generate_pretty_urls.py. Las tablas se arman desde data/catalog.json,
así que se actualizan solas al sumar o sacar equipos. Los textos resumen criterios
que ya están en las guías y notas publicadas: si cambia un criterio, cambiarlo allá
también. {min}, {max} y {n} se reemplazan con la capacidad mínima, la máxima y la
cantidad de equipos de la categoría.

Columnas posibles de la tabla: cap (capacidad), alt (altura de elevación),
sello (origen o marcado CE), ideal (resumen de la ficha) y precio.
"""

# Elevación cargada en el catálogo que no parece la altura de elevación real
# (SPOA10TRIO: 121 mm es la altura del adaptador; DSD32: 35 mm; SPO55: 3486 mm,
# muy por encima de sus pares). No se muestra en la tabla hasta confirmar el dato.
ELEVACION_DUDOSA = {'1010017', '1010011', 'P-5083'}

# Tipos de elevador para la tabla de la categoría raíz /categoria/elevadores/.
TIPOS_ELEVADOR = [
    ('elevadores-2-columnas', 'Dos columnas', 'Mecánica general: acceso total a la parte baja del vehículo, en poco espacio.'),
    ('elevadores-4-columnas', 'Cuatro columnas', 'Alineación, estacionamiento y vehículos pesados: el vehículo sube apoyado en las ruedas.'),
    ('elevadores-tijera', 'Tijera', 'Gomería, frenos y alineación, según el modelo; sin columnas.'),
    ('elevadores-pesados', 'Pesados', 'Camiones, colectivos y camionetas largas: los modelos de mayor capacidad de 2 y 4 columnas.'),
    ('elevadores-motos', 'Motos', 'Plataforma con traba para la rueda delantera, de ascenso neumático o manual.'),
]

CATEGORIAS = {
    'elevadores': {
        'lead': 'Elevadores de dos columnas, cuatro columnas, tijera y para motos, de marcas '
                'como Rotary Lift, Challenger Lifts y la línea económica Trivium Pro.',
        'elegir': (
            '<p>El tipo de elevador depende del trabajo que más hacés. Para mecánica general en un '
            'taller multimarca, el estándar es uno de <a href="../elevadores-2-columnas/">dos columnas</a> '
            'de 4 a 4,5 toneladas. Para alinear, conviene uno de <a href="../elevadores-4-columnas/">cuatro '
            'columnas</a> o un <a href="../elevadores-tijera/">tijera</a> largo. Para gomería y cambio de '
            'neumáticos alcanza un tijera bajo.</p>'
            '<p>Elegí la capacidad con margen sobre el vehículo más pesado que vayas a levantar: '
            '4 toneladas para autos y SUV livianos, 5 o más para camionetas y utilitarios. Antes de '
            'comprar, confirmá la altura del local, el estado del piso y si tenés corriente monofásica '
            'o trifásica.</p>'
        ),
        'tabla': 'tipos',
    },
    'elevadores-2-columnas': {
        'lead': 'Elevadores de dos columnas de {min} a {max} kg: el estándar para mecánica general, '
                'con piso libre o travesaño al piso.',
        'elegir': (
            '<p><strong>Capacidad.</strong> Para autos y SUV livianos alcanza un equipo de 4 toneladas; '
            'para camionetas y utilitarios, 5 toneladas o más. Siempre con margen sobre el vehículo más '
            'pesado del taller. Los autos eléctricos pesan más: hay modelos de 6.000 kg pensados para ellos.</p>'
            '<p><strong>Piso libre o travesaño al piso.</strong> El de piso libre no deja nada entre las '
            'columnas; el de travesaño al piso es más económico y deja un perfil bajo en el piso. '
            'Lo comparamos en <a href="../../blog/diferencias-entre-elevadores-de-2-columnas-de-piso-libre-y-travesano-al-piso/">piso libre vs. travesaño al piso</a>.</p>'
            '<p><strong>El piso.</strong> Un elevador de dos columnas se ancla al hormigón, que tiene que '
            'tener espesor y resistencia suficientes. Revisá las '
            '<a href="../../blog/especificaciones-del-piso-para-la-instalacion-de-un-elevador-de-dos-columnas/">especificaciones del piso</a> '
            'antes de comprar.</p>'
            '<p><strong>Premium o económico.</strong> Rotary Lift, con sus líneas Forward Lift y Direct Lift, y '
            'Challenger Lifts (Snap-on) son la gama premium, con varios modelos certificados por ALI. La línea '
            'Trivium Pro lleva marcado CE y es la opción de menor inversión.</p>'
        ),
        'tabla': ['cap', 'alt', 'ideal', 'precio'],
    },
    'elevadores-4-columnas': {
        'lead': 'Elevadores de cuatro columnas de {min} a {max} kg para alineación, estacionamiento '
                'y servicio de vehículos pesados.',
        'elegir': (
            '<p>Un elevador de cuatro columnas levanta el vehículo apoyado en las ruedas, sobre dos rieles. '
            'No hace falta ubicar brazos ni puntos de apoyo, y el vehículo queda sobre una superficie plana.</p>'
            '<p><strong>Para alinear</strong>, buscá un modelo compatible con kit de alineación (placas '
            'giratorias y deslizantes) y Rolling Jack. <strong>Para estacionar</strong> un vehículo sobre '
            'otro y duplicar una cochera, hay modelos móviles. <strong>Para camiones y colectivos</strong>, '
            'los de mayor capacidad llegan a {max} kg.</p>'
            '<p>Si dudás entre este tipo y un tijera largo para alinear, leé '
            '<a href="../../blog/elevador-de-4-columnas-vs-elevador-de-tijera-largo-cual-elegir-para-alineacion/">4 columnas vs. tijera largo</a>.</p>'
        ),
        'tabla': ['cap', 'alt', 'ideal', 'precio'],
    },
    'elevadores-tijera': {
        'lead': 'Elevadores tijera de {min} a {max} kg: portátiles, de baja altura, de sobrepiso, '
                'empotrables y de alineación.',
        'elegir': (
            '<p>Un elevador tijera ocupa poco espacio y deja libre el frente y el fondo del vehículo. '
            'Se eligen por familia:</p>'
            '<ul><li><strong>Portátil de media altura:</strong> neumáticos, frenos y detailing; se mueve y no necesita obra civil.</li>'
            '<li><strong>Baja altura y sobrepiso:</strong> gomerías y vehículos de chasis bajo, sin obra civil.</li>'
            '<li><strong>Empotrable:</strong> queda a nivel del piso y deja la circulación libre.</li>'
            '<li><strong>De alineación:</strong> plataformas largas y niveladas para montar una alineadora.</li></ul>'
            '<p>Para trabajos que exigen acceso total bajo el vehículo, como la transmisión o el escape '
            'completo, suele ser mejor un <a href="../elevadores-2-columnas/">elevador de dos columnas</a>. '
            'Más detalle en <a href="../../blog/elevador-tijera-tipos-capacidades-y-cual-elegir-para-tu-taller/">tipos de elevador tijera</a>.</p>'
        ),
        'tabla': ['cap', 'alt', 'ideal', 'precio'],
    },
    'elevadores-pesados': {
        'lead': 'Elevadores para camiones, colectivos y camionetas largas, de {min} a {max} kg, '
                'de dos y cuatro columnas.',
        'elegir': (
            '<p>Para vehículos pesados hay dos caminos. Un elevador de <strong>cuatro columnas</strong> de alta '
            'capacidad levanta el vehículo apoyado en las ruedas: el Rotary Lift SM30S llega a {max} kg y tiene '
            'certificación ALI Gold. Uno de <strong>dos columnas</strong> como el SPO16 Cargo, con brazos de tres '
            'etapas, sirve para camionetas largas y camiones.</p>'
            '<p>Elegí la capacidad con margen sobre el vehículo más pesado que vayas a levantar y revisá la '
            'altura del local y el piso antes de comprar. Para armar el resto del taller, mirá '
            '<a href="../../blog/como-montar-una-gomeria-para-camiones-y-vehiculos-pesados-equipos-necesarios/">cómo montar una gomería para camiones</a>.</p>'
        ),
        'tabla': ['cap', 'alt', 'ideal', 'precio'],
    },
    'elevadores-motos': {
        'lead': 'Elevadores para motos de hasta {max} kg, con plataforma y traba para la rueda delantera.',
        'elegir': (
            '<p>Una moto es liviana pero inestable: el elevador la sube y la mantiene firme con una traba '
            'en la rueda delantera, para trabajar a una altura cómoda.</p>'
            '<p>La diferencia principal está en el ascenso, neumático o manual, y en el uso. La ProCycle DT de '
            'Rotary Lift es móvil y la XLT-DT suma extensiones para cuatriciclos y todoterreno; la MT07 '
            'de Trivium Pro sube de forma manual o neumática e incluye prensa de rueda. Para el resto del '
            'taller, mirá <a href="../../blog/como-montar-un-taller-de-motos-elevador-y-equipamiento-necesario/">cómo montar un taller de motos</a>.</p>'
        ),
        'tabla': ['cap', 'alt', 'ideal', 'precio'],
    },
    'alineadoras': {
        'lead': 'Alineadoras 3D Hofmann Geoliner para autos y camionetas, Josam para camiones y '
                'colectivos, y calibración ADAS.',
        'elegir': (
            '<p>Una alineadora 3D mide los ángulos de las ruedas con cámaras, sin cables hasta las ruedas. '
            'Para autos y SUV, la línea Hofmann Geoliner va de equipos compactos sin consola (609) a equipos '
            'de paso directo de alta productividad (880). Para camiones, colectivos y remolques está la '
            'Josam CV-Aligner.</p>'
            '<p>La alineadora necesita un elevador de cuatro columnas, un tijera largo o una fosa: definilo '
            'antes de comprar. Si vas a calibrar cámaras y radares de asistencia a la conducción, sumá el '
            'sistema Hofmann EZ-ADAS.</p>'
        ),
        'tabla': ['sello', 'ideal', 'precio'],
    },
    'balanceadoras': {
        'lead': 'Balanceadoras de ruedas para autos, camionetas y camiones: Hofmann Geodyna y la '
                'línea económica Trivium Pro.',
        'elegir': (
            '<p><strong>Capacidad de rueda.</strong> Para autos y camionetas, de 65 a 70 kg. Para camiones, '
            'la mínima razonable es 150 kg; la Geodyna 980L llega a 250 kg.</p>'
            '<p><strong>Volumen y tipo de llanta.</strong> Con mucho trabajo valen los ciclos cortos y la '
            'medición automática. Con llantas de aleación conviene el modo de peso dividido y oculto, y un '
            'puntero láser que marque dónde va el contrapeso.</p>'
            '<p><strong>Premium o económica.</strong> Las Geodyna de Hofmann (Snap-on) son el estándar de '
            'talleres de alto volumen. La línea Trivium Pro / Unite ofrece monitor, autocalibración y puntero '
            'láser con una inversión menor. Comparación completa en '
            '<a href="../../blog/balanceadora-trivium-pro-vs-hofmann-geodyna-cual-conviene/">Trivium Pro vs. Hofmann Geodyna</a>.</p>'
        ),
        'tabla': ['cap', 'ideal', 'precio'],
        'cap_titulo': 'Rueda máx.',
    },
    'desarmadoras': {
        'lead': 'Desarmadoras de neumáticos para autos, camionetas y camiones, con brazo auxiliar o '
                'tecnología sin palanca.',
        'elegir': (
            '<p><strong>Perfil bajo y run flat.</strong> Hace falta un brazo auxiliar o un sistema sin '
            'palanca. Las Hofmann Monty 3300 están certificadas WDK para neumáticos UHP y run flat.</p>'
            '<p><strong>Tamaño de llanta.</strong> Revisá el rango de sujeción: de 12" a 26" para autos y '
            'camionetas, y hasta 32" en camiones con una desarmadora específica como la Monty 4250P.</p>'
            '<p><strong>Volumen.</strong> A más ruedas por día, más rinde una máquina automatizada como la '
            'Monty 8800, que además cuida la llanta y el esfuerzo del operario. Todas usan aire comprimido: '
            'dimensioná bien el compresor.</p>'
        ),
        'tabla': ['sello', 'ideal', 'precio'],
    },
    'herramientas-neumaticas': {
        'lead': 'Llaves de impacto y llaves crique neumáticas Kuani, de Taiwán, para gomería, taller y camiones.',
        'elegir': (
            '<p><strong>Torque en reversa.</strong> Es el que afloja una tuerca trabada. Las llaves de impacto '
            'del catálogo van de 678 Nm (KI-1478, corta) a 3.390 Nm (KI-1845-6, para servicio intensivo).</p>'
            '<p><strong>Avance limitado.</strong> Modelos como la KI-1481 limitan el avance a 108 Nm para '
            'acercar la tuerca sin pasarse. El ajuste final siempre se hace con llave de torque.</p>'
            '<p><strong>Peso y aire.</strong> En una jornada de muchas ruedas, una llave de 2,3 kg cansa menos '
            'que una de 8 kg. Sin el caudal y la presión que pide la herramienta, ninguna rinde: ver '
            '<a href="../../blog/que-compresor-y-red-de-aire-necesita-un-taller-o-una-gomeria/">compresor y red de aire</a>.</p>'
        ),
        'tabla': ['sello', 'ideal', 'precio'],
    },
}

# Notas del blog para las categorías que no tenían (las raíz ya tienen las suyas
# en CATEGORY_BLOG_POSTS de generate_pretty_urls.py).
NOTAS_SUBCATEGORIA = {
    'elevadores-2-columnas': [
        'como-elegir-un-elevador-de-2-columnas-capacidad-brazos-y-altura',
        'diferencias-entre-elevadores-de-2-columnas-de-piso-libre-y-travesano-al-piso',
        'especificaciones-del-piso-para-la-instalacion-de-un-elevador-de-dos-columnas',
        'que-capacidad-de-elevador-necesito-para-pickups-y-suv',
        'elevador-de-2-columnas-vs-4-columnas-cual-conviene',
        'por-que-elegir-un-elevador-con-brazos-all-vehicle-de-rotary-lift',
        'instalamos-tres-elevadores-de-dos-columnas-para-punto-flash',
    ],
    'elevadores-4-columnas': [
        'elevador-de-4-columnas-para-que-sirve-capacidades-y-cuando-conviene',
        'elevador-de-4-columnas-vs-elevador-de-tijera-largo-cual-elegir-para-alineacion',
        'como-elegir-el-elevador-adecuado-para-hacer-alineacion',
        'elevador-de-2-columnas-vs-4-columnas-cual-conviene',
        'direct-lift-y-forward-lift-las-lineas-de-rotary-lift-tijera-estacionamiento-y-motos',
    ],
    'elevadores-tijera': [
        'elevador-tijera-tipos-capacidades-y-cual-elegir-para-tu-taller',
        'elevador-tijera-de-sobrepiso-plancha-elevadora-para-gomeria-ventajas-y-modelos',
        'elevador-tijera-movil-para-detailing-por-que-conviene-y-como-elegirlo',
        'elevador-de-4-columnas-vs-elevador-de-tijera-largo-cual-elegir-para-alineacion',
        'que-tipo-de-elevador-elegir-para-cambio-de-aceite',
    ],
    'elevadores-pesados': [
        'como-montar-una-gomeria-para-camiones-y-vehiculos-pesados-equipos-necesarios',
        'elevador-de-4-columnas-para-que-sirve-capacidades-y-cuando-conviene',
        'rotary-lift-en-argentina-elevadores-para-taller-linea-completa-y-certificacion-ali',
    ],
    'elevadores-motos': [
        'como-montar-un-taller-de-motos-elevador-y-equipamiento-necesario',
        'direct-lift-y-forward-lift-las-lineas-de-rotary-lift-tijera-estacionamiento-y-motos',
    ],
    'herramientas-neumaticas': [
        'llave-de-impacto-neumatica-como-elegir-torque-tamano-y-uso-en-la-gomeria',
        'que-compresor-y-red-de-aire-necesita-un-taller-o-una-gomeria',
        'tuercas-y-bulones-de-seguridad-en-el-taller-colocacion-extraccion-y-herramientas',
        'reparar-esparragos-de-maza-y-roscas-danadas-en-el-taller-herramientas-y-procedimiento',
    ],
    'accesorios-balanceo': [
        'como-centrar-una-rueda-en-la-balanceadora-conos-tuercas-rapidas-y-adaptadores',
        'errores-comunes-al-usar-una-balanceadora-y-como-evitarlos',
        'balanceadoras-de-ruedas-con-o-sin-monitor-cual-elegir',
    ],
    'aire-comprimido': [
        'que-compresor-y-red-de-aire-necesita-un-taller-o-una-gomeria',
        'checklist-de-seguridad-para-un-taller-elevadores-aire-comprimido-y-pisos',
    ],
    'equipamiento-taller': [
        'que-equipos-necesita-un-taller-mecanico-lista-completa-por-prioridad',
        'checklist-de-seguridad-para-un-taller-elevadores-aire-comprimido-y-pisos',
        'como-equipar-un-taller-para-autos-electricos-e-hibridos-elevador-y-herramientas',
    ],
    'muebles-taller': [
        'como-distribuir-un-taller-layout-y-circulacion-de-vehiculos',
        'que-equipos-necesita-un-taller-mecanico-lista-completa-por-prioridad',
    ],
}
