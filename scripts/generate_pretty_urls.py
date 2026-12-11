import os
import json
import re
import html as html_lib
import shutil

# Paths
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_PATH = os.path.join(BASE_DIR, 'data', 'catalog.json')
from site_config import SITE_URL, ORG_NAME, load_chrome
from dolar import dolar_blue_compra
from categorias_content import CATEGORIAS, ELEVACION_DUDOSA, NOTAS_SUBCATEGORIA, TIPOS_ELEVADOR


def esc(s):
    return html_lib.escape(str(s or ''), quote=True)


def strip_tags(s):
    """Texto plano a partir de HTML, para meta descriptions."""
    text = re.sub(r'<[^>]+>', ' ', s or '')
    text = html_lib.unescape(text)
    return re.sub(r'\s+', ' ', text).strip()


def clamp(text, limit=158):
    """Recorta en el límite de palabra, sin cortar al medio."""
    text = re.sub(r'\s+', ' ', (text or '')).strip()
    if len(text) <= limit:
        return text
    cut = text[:limit].rsplit(' ', 1)[0].rstrip(' .,;:·-')
    return cut + '…'


def load_public_offers():
    """Precios públicos + dólar del día, para las offers del Product schema.

    Entra todo lo público en data/prices-publico.json. Los ítems con
    tienda:false llevan 'tienda': False: se ven sólo en su ficha (igual que en
    site.js), no en grillas, guías ni feeds. El dólar sale de dolar.py, igual que en
    generate_meta_catalog.py: sin cotización no se genera nada.
    """
    from datetime import date, timedelta

    path = os.path.join(BASE_DIR, 'data', 'prices-publico.json')
    if not os.path.exists(path):
        return {}, None
    with open(path, encoding='utf-8') as f:
        prices = json.load(f)

    rate = dolar_blue_compra()

    valid = (date.today() + timedelta(days=30)).isoformat()
    out = {}
    for sku, rec in prices['items'].items():
        base = rec['fixed_ars'] if rec.get('fixed_ars') is not None else rec['usd'] * rate
        iva = rec.get('iva', prices['meta']['default_iva'])
        out[sku] = {
            'price': round(base * (1 + iva / 100), 2),
            'iva': iva,
            'modelo': rec.get('modelo'),
            'tienda': rec.get('tienda') is not False,
            'valid': valid,
        }
    return out, rate


# <title> orientado a búsqueda de compra. El H1 sigue siendo el nombre corto.
CATEGORY_TITLES = {
    'elevadores': 'Elevadores para taller y gomería',
    'elevadores-2-columnas': 'Elevador de 2 columnas para taller y gomería',
    'elevadores-4-columnas': 'Elevador de 4 columnas para alineación y taller',
    'elevadores-tijera': 'Elevador tijera para autos y gomería',
    'elevadores-pesados': 'Elevadores para camiones y pesados',
    'elevadores-motos': 'Elevadores de motos para taller',
    'alineadoras': 'Alineadoras de autos 3D y para camiones',
    'balanceadoras': 'Balanceadoras de ruedas para gomería',
    'desarmadoras': 'Desarmadoras de neumáticos para gomería',
}


# Qué distingue a cada subtipo de elevador (va en la meta description, junto al
# rango de capacidad y las marcas que hay hoy en el catálogo). Son las búsquedas
# que traían clics: "elevador tijera para autos", "elevador de motos", etc.
CATEGORY_HOOKS = {
    'elevadores-tijera': "Elevadores tijera para autos: portátiles, empotrables y de alineación",
    'elevadores-2-columnas': "Elevadores de 2 columnas con piso libre o travesaño al piso",
    'elevadores-4-columnas': "Elevadores de 4 columnas para alineación, estacionamiento y vehículos pesados",
    'elevadores-motos': "Elevadores de motos con ascenso neumático o manual",
    'alineadoras': "Alineadoras 3D para autos y camiones, y calibración ADAS",
}


def _kg(n):
    return f"{n:,}".replace(',', '.')


# Posicionamiento por marca: Trivium Pro es la línea económica; Hofmann, Rotary
# Lift y Challenger Lifts son las marcas de mayor calibre. (título, descripción)
BRAND_SEO = {
    'trivium-pro': (
        "Equipos de taller económicos",
        "Trivium Pro, línea económica: {n} equipos para talleres y gomerías "
        "(elevadores, balanceadoras, desarmadoras) a precio accesible. Instalación "
        "a cotizar en todo el país."),
    'hofmann': (
        "Hofmann Argentina: alineadoras y balanceadoras",
        "Hofmann (Snap-on): {n} equipos de alineación, balanceo y desarmado de mayor "
        "calibre para talleres de alto volumen. Instalación a cotizar en todo el país."),
    'rotary-lift': (
        "Rotary Lift Argentina: elevadores para taller",
        "Rotary Lift: {n} elevadores de mayor calibre para talleres, concesionarias "
        "y flotas. Distribuidor oficial; instalación a cotizar en todo el país."),
    'josam': (
        "Josam Argentina: alineadora de camiones y colectivos",
        "Josam (Suecia, grupo Snap-on): alineación de camiones y colectivos por cámara con el CV-Aligner. "
        "Instalación a cotizar en todo el país."),
    'haweka': (
        "Haweka Argentina: accesorios y herramientas para balanceo de ruedas",
        "Haweka®, Alemania: {n} accesorios y herramientas para balanceo de ruedas — conos de "
        "centrado, tuercas rápidas, calibres y pinzas para contrapesos. Envíos a todo el país."),
    'prevost': (
        "Prevost Argentina: redes de aire comprimido de aluminio",
        "Prevost Piping System: red modular de aire comprimido 100 % aluminio, sin soldadura y con "
        "garantía de 10 años del fabricante. Proyecto e instalación en todo el país."),
    'direct-lift': (
        "Direct Lift Argentina: elevadores tijera y portátiles",
        "Direct Lift (Rotary Solutions): {n} elevadores tijera y portátiles de diseño compacto para "
        "talleres y garajes. Instalación a cotizar en todo el país."),
    'forward-lift': (
        "Forward Lift Argentina: elevadores de gran capacidad",
        "Forward Lift: elevadores de gran capacidad para vehículos pesados y elevadores tijera para "
        "alineación. Instalación a cotizar en todo el país."),
    'challenger-lifts': (
        "Challenger Lifts Argentina: elevadores",
        "Challenger Lifts (Snap-on): elevadores certificados ALI de mayor calibre "
        "para uso intensivo. Instalación a cotizar en todo el país."),
}


def product_meta_description(prod):
    """Meta description de ficha: nombre + un diferencial + llamado a cotizar.

    Antes se usaban los bullets crudos, que en varias fichas son etiquetas
    sueltas ("Eléctricos a batería · Exóticos de perfil bajo"): no dicen qué
    es el equipo. El nombre ya trae tipo, capacidad, marca y modelo.
    """
    cta = " Cotizá envío e instalación a todo el país."
    extra = ''
    for b in prod.get('bullets') or []:
        b = re.sub(r'\s+', ' ', strip_tags(b)).replace(' : ', ': ').strip()
        if len(b) >= 35:
            extra = b.rstrip('. ')
            break
    if prod.get('summary'):
        extra = strip_tags(prod['summary']).rstrip('. ')
    base = prod['name'].strip().rstrip('.')
    head = f"{base}. {extra}."
    if len(head) + len(cta) > 158:
        # El diferencial es lo que distingue la ficha de las demás: antes de
        # perderlo, probar con un llamado más corto.
        cta = " Cotizá en todo el país."
    if len(head) + len(cta) > 158:
        head = f"{base}."
    return clamp(head, 158 - len(cta)) + cta


def ali_cert_html(prod, root):
    """Bloque 'Certificación ALI' de la ficha (el mismo que arma site.js al hidratar)."""
    a = prod.get('ali')
    if not a:
        return ''
    url = ('https://www.autolift.org/ali-directory-of-certified-car-lifts/search-certified-car-lifts/'
           f"?productCat={a['cat']}&manufac={a['manufac']}&ModNum&rateval=%3D&rateload&searchsubmit=Search&lift_id={a['lift_id']}")
    logo = ''
    if os.path.exists(os.path.join(BASE_DIR, 'assets/img/iconos/ali-validated.png')):
        logo = f'<img src="{root}assets/img/iconos/ali-validated.png" alt="" width="56" height="56">'
    desde = f" · desde {a['date'][:4]}" if a.get('date') else ''
    fam = ' (familia)' if a.get('family') else ''
    return (f'<a class="pd-ali" href="{esc(url)}" target="_blank" rel="noopener noreferrer" '
            f'aria-label="Ver la certificación ALI de {esc(a["model"])} en el directorio de ALI">{logo}'
            f'<span><b>Certificación ALI</b><small>Modelo certificado {esc(a["model"])}{fam}{desde}</small>'
            f'<em>Ver certificado en el directorio de ALI ↗</em></span></a>')


def make_seo_block(canonical, description, jsonld=None):
    """canonical + meta description + JSON-LD. Los OG se agregan aparte."""
    description = clamp(description, 160) if len(description or '') > 160 else description
    out = [
        f'<link rel="canonical" href="{esc(canonical)}">',
        f'<meta name="description" content="{esc(description)}">',
        # max-image-preview:large habilita las vistas previas grandes en Google
        # (Discover incluido); sin esto Google recorta la imagen a thumbnail.
        '<meta name="robots" content="index, follow, max-image-preview:large">',
    ]
    for block in (jsonld or []):
        payload = json.dumps(block, ensure_ascii=False, separators=(',', ':'))
        # Evita cerrar el <script> antes de tiempo si algún texto trae "</script>"
        payload = payload.replace('</', '<\\/')
        out.append(f'<script type="application/ld+json">{payload}</script>')
    return '\n'.join(out)


def listing_cover(kind, slug):
    """URL absoluta de la portada 1200x630 de una categoría o marca (scripts/generate_listing_covers.py).
    Si no hay (categoría sin productos), la portada general del sitio: nunca el logo SVG, que Google y
    las redes no usan como imagen de vista previa."""
    rel = f"assets/img/og/{kind}-{slug}.jpg"
    if os.path.exists(os.path.join(BASE_DIR, rel)):
        return f"{SITE_URL}/{rel}"
    return f"{SITE_URL}/assets/img/og-trivium.png"


def collection_jsonld(name, url, description, cover):
    """CollectionPage con su imagen principal: es la foto que Google puede mostrar junto al resultado."""
    return {"@context": "https://schema.org", "@type": "CollectionPage", "name": name, "url": url,
            "description": description, "inLanguage": "es-AR", "image": cover,
            "primaryImageOfPage": {"@type": "ImageObject", "url": cover, "width": 1200, "height": 630},
            "isPartOf": {"@type": "WebSite", "name": ORG_NAME, "url": SITE_URL + '/'}}


def itemlist_jsonld(products, brands_by_slug=None):
    """ItemList de una categoría o marca: ayuda a Google (y a un asistente de
    compras) a entender que la página es un listado de productos concretos, no
    sólo texto — mismo criterio que las 'rich results' de listados de e-commerce."""
    items = []
    for i, p in enumerate(products, 1):
        items.append({
            "@type": "ListItem",
            "position": i,
            "url": f"{SITE_URL}/producto/{p['slug']}/",
            "name": p['name'],
            **({"image": f"{SITE_URL}/{p['image']}"} if p.get('image') else {}),
        })
    return {"@context": "https://schema.org", "@type": "ItemList",
            "itemListElement": items}


def faq_jsonld(items):
    """items: lista de (pregunta, respuesta en texto plano)."""
    return {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [
            {
                "@type": "Question",
                "name": q,
                "acceptedAnswer": {"@type": "Answer", "text": a},
            }
            for q, a in items
        ],
    }


def faq_html(title, items):
    """<details>/<summary> nativos: sin JS, visibles para usuarios y crawlers
    por igual, a diferencia del resto del cuerpo que sólo lleva contenido
    prerenderizado para el crawler porque site.js lo pisa al hidratar."""
    if not items:
        return ''
    entries = ''.join(
        f'<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>'
        for q, a in items
    )
    return f'<div class="container"><h2>{esc(title)}</h2>{entries}</div>'


# Preguntas frecuentes por categoría raíz: apuntan a las búsquedas reales
# ("elevador de auto", "alineadora computarizada") y a las comparaciones que
# resuelven un LLM al recomendar equipamiento (línea premium vs. económica).
CATEGORY_FAQS = {
    'elevadores': [
        ("¿Qué elevador de auto conviene para un taller multimarca?",
         "Para un taller que recibe autos y SUVs en general, el estándar es un elevador "
         "de dos columnas de 4 a 4,5 toneladas, como los Rotary Lift SPOA. Si el taller "
         "también levanta utilitarios o camionetas pesadas, conviene sumar un elevador "
         "de cuatro columnas o uno de mayor capacidad."),
        ("¿Elevador de dos columnas o de cuatro columnas, cuál elegir?",
         "El de dos columnas ocupa menos espacio y da acceso total a la parte baja del "
         "vehículo, ideal para mecánica general. El de cuatro columnas es más estable "
         "para alineación, service rápido y almacenaje de vehículos, y no requiere "
         "puntos de levante específicos."),
        ("¿Cuál es la diferencia entre un elevador Rotary Lift y uno de la línea Trivium Pro?",
         "Rotary Lift es la marca premium: fabricación en EE.UU., mayor vida útil y "
         "el estándar de los talleres de concesionarias. La línea Trivium Pro es "
         "equipamiento económico propio, pensado para talleres que buscan una "
         "relación precio-calidad más ajustada sin resignar norma de seguridad."),
        ("¿Los elevadores para motos y para camiones son distintos a los de auto?",
         "Sí. Un elevador para motos usa una plataforma y trabas específicas para dos "
         "ruedas, y uno para camiones o vehículos pesados tiene mayor capacidad de "
         "carga y columnas reforzadas. Trivium Pro tiene líneas dedicadas a cada caso."),
    ],
    'alineadoras': [
        ("¿Qué es una alineadora computarizada y para qué sirve?",
         "Es un equipo con cámaras o sensores que mide el ángulo de las ruedas "
         "(convergencia, caída, avance) contra la especificación del fabricante, para "
         "corregir el desgaste irregular de neumáticos y la dirección del vehículo."),
        ("¿Hofmann es una marca líder en alineadoras?",
         "Sí, Hofmann (Snap-on) es una de las marcas de referencia mundial en "
         "alineación de precisión, con equipos 3D e IA para talleres y concesionarias."),
        ("¿Qué alineadora conviene para un taller que recién arranca?",
         "Depende del volumen de autos por día y del presupuesto: una alineadora 3D "
         "de entrada da precisión suficiente para la mayoría de los talleres, mientras "
         "que los equipos Hofmann de alta gama suman mayor velocidad de medición y "
         "reportes para clientes exigentes."),
    ],
    'balanceadoras': [
        ("¿Qué balanceadora necesito para ruedas de auto y camioneta?",
         "Una balanceadora electrónica estándar cubre autos y SUVs; si el taller "
         "también trabaja con ruedas de camioneta o llantas grandes, conviene un "
         "modelo con mayor capacidad de diámetro y peso de rueda."),
        ("¿Qué diferencia hay entre una balanceadora manual y una automática?",
         "La automática mide y posiciona el punto de balanceo sin que el operario "
         "gire la rueda a mano, lo que agiliza el trabajo y reduce el margen de "
         "error en talleres de alto volumen."),
    ],
    'desarmadoras': [
        ("¿Qué desarmadora de neumáticos conviene para una gomería?",
         "Para uso general de autos alcanza una desarmadora estándar sin brazo de "
         "ayuda; para llantas de aleación, run-flat o de camioneta conviene un modelo "
         "con brazo de ayuda y mordazas que no dañen la llanta."),
        ("¿Las desarmadoras sirven también para llantas de aleación?",
         "Sí, siempre que tengan mordazas protegidas o de plástico para no marcar la "
         "llanta; es un punto a revisar antes de comprar si el taller trabaja con "
         "aros de aleación."),
    ],
}


HOME_FAQS = [
    ("¿Qué máquinas de taller vende Trivium Pro?",
     "Elevadores de auto, alineadoras, balanceadoras y desarmadoras de neumáticos, "
     "más herramientas neumáticas, muebles de taller y equipos de aire comprimido. "
     "Catálogo completo en pro.trivium.ar/catalogo/."),
    ("¿Trivium Pro es representante oficial de Rotary Lift y Hofmann en Argentina?",
     "Sí, Trivium Pro representa e importa de forma oficial a Rotary Lift (elevadores, "
     "EE.UU.) y Hofmann (alineadoras y balanceadoras, Snap-on), con instalación y "
     "servicio técnico propios en todo el país."),
    ("¿Trivium Pro tiene una línea de equipamiento más económica?",
     "Sí, Trivium Pro es también la marca propia de la empresa: una línea de "
     "elevadores, balanceadoras, desarmadoras y equipamiento de taller de precio más "
     "accesible que las marcas premium, pensada para talleres que arrancan o amplían "
     "capacidad sin resignar norma de seguridad."),
    ("¿Trivium Pro instala el equipamiento o solo lo vende?",
     "Instala. El equipo técnico propio hace el montaje, la puesta en marcha y el "
     "servicio post-venta en todo el país, no sólo la venta del equipo. La "
     "instalación se cotiza aparte del precio del equipo."),
    ("¿Hacen envíos de equipamiento de taller a todo el país?",
     "Sí, Trivium Pro envía e instala en todo el territorio argentino, no sólo en "
     "Córdoba y Buenos Aires. El envío y la instalación se cotizan aparte."),
]


# Notas técnicas del blog que ya existen y responden justo lo que busca
# alguien en esa categoría — evita escribir contenido nuevo redundante:
# el blog ya tiene guías profundas, sólo faltaba enlazarlas desde acá.
CATEGORY_BLOG_POSTS = {
    'elevadores': [
        'cuanto-cuesta-un-elevador-para-taller-que-influye-en-el-precio',
        'rotary-lift-o-trivium-pro-que-linea-conviene-segun-tu-taller',
        'que-equipos-necesita-un-taller-mecanico-lista-completa-por-prioridad',
        'como-equipar-un-taller-para-autos-electricos-e-hibridos-elevador-y-herramientas',
        'como-montar-un-taller-de-motos-elevador-y-equipamiento-necesario',
        'elevador-tijera-tipos-capacidades-y-cual-elegir-para-tu-taller',
        'como-elegir-un-elevador-de-2-columnas-capacidad-brazos-y-altura',
        'elevador-de-4-columnas-para-que-sirve-capacidades-y-cuando-conviene',
        'elevador-tijera-movil-para-detailing-por-que-conviene-y-como-elegirlo',
        'elevador-tijera-de-sobrepiso-plancha-elevadora-para-gomeria-ventajas-y-modelos',
        'es-rentable-un-lubricentro-como-calcular-la-ganancia-y-el-punto-de-equilibrio',
        'es-rentable-un-taller-mecanico-como-calcular-ganancias-y-que-equipos-necesitas',
        'como-abrir-un-taller-de-frenos-equipamiento-servicios-y-rentabilidad',
        'como-montar-un-taller-de-detailing-equipamiento-y-servicios-que-mas-rinden',
        'mantenimiento-de-un-elevador-de-taller-checklist-diario-mensual-y-anual',
        'como-elegir-el-elevador-adecuado-para-hacer-alineacion',
        'diferencias-entre-elevadores-de-2-columnas-de-piso-libre-y-travesano-al-piso',
        'elevador-de-4-columnas-vs-elevador-de-tijera-largo-cual-elegir-para-alineacion',
        'que-tipo-de-elevador-elegir-para-cambio-de-aceite',
        'por-que-elegir-un-elevador-con-brazos-all-vehicle-de-rotary-lift',
        'especificaciones-del-piso-para-la-instalacion-de-un-elevador-de-dos-columnas',
    ],
    'alineadoras': [
        'es-rentable-un-taller-de-alineacion-y-balanceo-inversion-y-retorno',
        'hofmann-geoliner-880-alineadora-3d-de-paso-directo-con-ia',
        'como-elegir-la-alineadora-de-autos-ideal-para-tu-taller',
        'como-funciona-una-alineadora-y-su-importancia-en-talleres-y-gomerias',
        'como-se-alinea-un-vehiculo-con-una-alineadora-3d',
        'alineadoras-5d-el-mito-de-las-dimensiones-en-equipos-de-alineacion',
        'los-beneficios-de-tener-una-alineadora-en-tu-taller-o-gomeria',
        'como-funciona-la-alineacion-3d-de-autos-tecnologia-y-beneficios',
    ],
    'balanceadoras': [
        'como-elegir-una-balanceadora-de-ruedas-capacidad-tecnologia-y-modelos',
        'como-montar-una-gomeria-para-camiones-y-vehiculos-pesados-equipos-necesarios',
        'es-rentable-una-gomeria-como-calcular-ganancias-y-punto-de-equilibrio',
        'servicios-para-sumar-ticket-en-una-gomeria-y-que-equipos-necesitas',
        'como-centrar-una-rueda-en-la-balanceadora-conos-tuercas-rapidas-y-adaptadores',
        'balanceadoras-de-ruedas-con-o-sin-monitor-cual-elegir',
        'autocalibracion-en-una-balanceadora-de-ruedas-que-es-y-por-que-es-importante',
        'errores-comunes-al-usar-una-balanceadora-y-como-evitarlos',
        'por-que-incorporar-una-balanceadora-de-ruedas-en-tu-gomeria-es-una-decision-inteligente',
        'la-importancia-de-balancear-ruedas-beneficios-clave-para-talleres-y-gomerias',
    ],
    'desarmadoras': [
        'como-montar-una-gomeria-para-camiones-y-vehiculos-pesados-equipos-necesarios',
        'como-elegir-una-desarmadora-de-neumaticos-tipos-tamanos-y-modelos',
        'es-rentable-una-gomeria-como-calcular-ganancias-y-punto-de-equilibrio',
        'para-que-sirve-el-brazo-auxiliar-en-una-desarmadora-de-neumaticos',
        'como-funcionan-las-desarmadoras-para-neumaticos-runflat-guia-para-talleres-y-gomerias',
        'como-mantener-tu-desarmadora-trivium-center-en-optimas-condiciones',
        'equipamiento-esencial-para-comenzar-tu-taller-de-neumaticos',
    ],
}


# Guía de compra (/guias/) que corresponde a cada categoría.
CATEGORY_GUIDES = {
    'elevadores': ('elevadores-para-taller', 'Guía de compra: cómo elegir un elevador para taller'),
    'elevadores-2-columnas': ('elevadores-para-taller', 'Guía de compra: cómo elegir un elevador para taller'),
    'elevadores-4-columnas': ('elevadores-para-taller', 'Guía de compra: cómo elegir un elevador para taller'),
    'elevadores-tijera': ('elevadores-para-taller', 'Guía de compra: cómo elegir un elevador para taller'),
    'elevadores-pesados': ('elevadores-para-taller', 'Guía de compra: cómo elegir un elevador para taller'),
    'alineadoras': ('alineadoras-3d', 'Guía de compra: cómo elegir una alineadora 3D'),
    'balanceadoras': ('balanceadoras-de-ruedas', 'Guía de compra: cómo elegir una balanceadora de ruedas'),
    'desarmadoras': ('desarmadoras-de-neumaticos', 'Guía de compra: cómo elegir una desarmadora de neumáticos'),
}


# Categorías sin guía propia que se resuelven con la guía de equipar una gomería
# o con la de su equipo principal.
CATEGORY_GUIDES.update({
    'accesorios-balanceo': ('balanceadoras-de-ruedas', 'Guía de compra: cómo elegir una balanceadora de ruedas'),
    'herramientas-neumaticas': ('equipar-una-gomeria', 'Guía: cómo equipar una gomería'),
    'aire-comprimido': ('equipar-una-gomeria', 'Guía: cómo equipar una gomería'),
    'equipamiento-taller': ('equipar-una-gomeria', 'Guía: cómo equipar una gomería'),
    'muebles-taller': ('equipar-una-gomeria', 'Guía: cómo equipar una gomería'),
})


_FICHAS_EXTRA = {}
try:
    with open(os.path.join(BASE_DIR, 'data', 'fichas_extra.json'), encoding='utf-8') as _f:
        _FICHAS_EXTRA = json.load(_f)
except OSError:
    pass


_RELATED_MAPS = None


# Notas que una ficha tiene que mostrar primero, aunque el enlazado automático no las detecte.
NOTAS_FIJAS_PRODUCTO = {
    'alineadora-de-camiones-josam-cv-aligner': [
        'alineacion-de-camiones-con-eje-desplazado-referencia-linea-central-josam',
        'alineacion-de-flotas-y-camiones-como-ofrecer-el-servicio-a-empresas',
    ],
}


def _notas_producto(prod, catalog, blog_by_slug, root):
    """Hasta 3 notas del blog de la familia del producto (elevadores, alineadoras...) debajo de la ficha."""
    cats = {c['slug']: c for c in catalog['categories']}
    c = cats.get(prod.get('category'), {})
    raiz = c.get('parent') or prod.get('category')
    # Primero las notas que nombran este modelo (scripts/related.py), después las de la familia.
    import related
    global _RELATED_MAPS
    if _RELATED_MAPS is None:
        _RELATED_MAPS = related.build()
    slugs = []
    for x in NOTAS_FIJAS_PRODUCTO.get(prod['slug'], []) + _RELATED_MAPS['product_posts'].get(prod['slug'], [])[:3] + CATEGORY_BLOG_POSTS.get(raiz, []):
        if x in blog_by_slug and x not in slugs:
            slugs.append(x)
    slugs = slugs[:4]
    return blog_links_html("Notas y guías relacionadas", slugs, blog_by_slug, root) if slugs else ''


def product_guide_html(cat_slug, root, faqs=None, notas=''):
    """Enlaces internos de la ficha hacia su guía de compra y al hub de zonas.

    Va en #pd-guide, fuera de #pd-wrap, porque producto.html reescribe #pd-wrap
    al hidratar y lo prerenderizado ahí no sobrevive al JS.
    """
    g = CATEGORY_GUIDES.get(cat_slug)
    parts = []
    if g:
        parts.append(f'<a href="{esc(root)}guias/{esc(g[0])}/">{esc(g[1])} →</a>')
    parts.append(f'<a href="{esc(root)}zonas/">Envíos, instalación y posventa en todo el país →</a>')
    items = ''.join(f'<li>{p}</li>' for p in parts)
    faq = ''
    if faqs:
        faq = ('<div class="container cat-faq" style="padding-top:28px;padding-bottom:8px"><h2>Preguntas frecuentes</h2>' +
               ''.join(f'<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>' for q, a in faqs) + '</div>')
    return (faq + f'<div class="container"><h2>Antes de comprar</h2>'
            f'<ul class="guia-lista">{items}</ul></div>' + notas)


def quick_qa_html(prod, spec, offer, root, wa):
    """Preguntas rápidas de la ficha: botones que despliegan una respuesta armada con los datos del
    producto (ficha técnica, origen, certificación, precio público). Sin IA: si falta el dato, la
    respuesta lleva a la cotización. Va en #pd-qa; producto.html lo mueve debajo del resumen."""
    contacto = f'{root}contacto/'
    nombre = prod['name']
    qa = []
    ideal = spec.get('ideal') or ''
    resumen = (spec.get('resumen') or spec.get('destacado') or '').rstrip('. ')
    if resumen:
        qa.append(('¿Para qué sirve?', esc(resumen) + (f'. Ideal para {esc(ideal)}.' if ideal else '.')))
    if spec['specs']:
        filas = '; '.join(f'{esc(a)}: {esc(b)}' for a, b in spec['specs'][:5])
        qa.append(('¿Qué medidas y capacidad tiene?', filas + '. El detalle completo está en la ficha técnica.'))
    elec = [(a, b) for a, b in spec['specs'] if any(k in a.lower() for k in ('motor', 'aliment', 'voltaje', 'fuente', 'energ', 'conexión', 'conexion'))]
    if elec:
        qa.append(('¿Qué alimentación eléctrica necesita?', '; '.join(f'{esc(a)}: {esc(b)}' for a, b in elec[:3]) + '.'))
    if spec.get('ali'):
        a = spec['ali']
        cert = f'Sí: el modelo {esc(a["model"])} figura en el directorio de ALI (Automotive Lift Institute) como elevador certificado.'
    elif spec.get('ce'):
        cert = 'Tiene marcado CE (declaración de conformidad del fabricante). No es una certificación ALI.'
    else:
        cert = 'Consultanos por la documentación y certificaciones de este modelo.'
    qa.append(('¿Tiene certificación?', cert))
    if spec.get('origen'):
        qa.append(('¿De qué origen es?', f'Origen de fabricación: {esc(spec["origen"][1])}.'))
    if offer:
        monto = '$ ' + f"{round(offer['price']):,}".replace(',', '.')
        precio = f'{monto} con IVA incluido. La instalación no está incluida. '
    else:
        precio = 'Este equipo se cotiza a medida. '
    qa.append(('¿Cuánto cuesta?', precio + f'<a href="{esc(contacto)}">Pedí tu cotización</a>.'))
    qa.append(('¿Hay financiación?', f'Sí, hay planes de pago. Consultá las condiciones y <a href="{esc(contacto)}">pedí tu cotización</a> para empezar.'))
    qa.append(('¿Incluye instalación?', 'No: la instalación se cotiza aparte del equipo. Hacemos instalación, puesta en marcha y capacitación en todo el país.'))
    qa.append(('¿Tiene garantía y servicio técnico?', 'Sí. Trivium Pro ofrece garantía y servicio técnico oficial en todo el país, con repuestos originales y equipo técnico propio.'))
    chips = ''.join(f'<button type="button" class="pd-qa-chip" aria-expanded="false" aria-controls="qa{i}">{esc(q)}</button>' for i, (q, a) in enumerate(qa))
    panels = ''.join(f'<div class="pd-qa-panel" id="qa{i}" hidden><strong>{esc(q)}</strong> {a}</div>' for i, (q, a) in enumerate(qa))
    msg = f'Hola Trivium, tengo una consulta sobre el {nombre}: '
    return ('<section class="pd-qa" aria-label="Preguntas rápidas"><h2>Preguntas rápidas</h2>'
            f'<div class="pd-qa-chips">{chips}</div>{panels}'
            f'<a class="pd-qa-more" href="{esc(wa)}{esc(msg.replace(" ", "%20"))}" target="_blank" rel="noopener">¿Otra duda? Escribinos por WhatsApp</a>'
            '<noscript><style>.pd-qa-panel[hidden]{display:block}</style></noscript></section>')


# Guías por tipo de taller que también se enlazan desde la categoría (además de CATEGORY_GUIDES):
# sin esto, concesionaria, chapa y pintura o fábricas casi no recibían enlaces internos.
CATEGORY_GUIDES_EXTRA = {
    'elevadores': ['seguridad-y-certificacion-de-elevadores', 'equipos-premium-para-taller', 'equipos-de-taller-economicos'],
    'elevadores-2-columnas': ['equipar-un-taller-mecanico', 'equipar-una-concesionaria'],
    'elevadores-4-columnas': ['equipar-un-taller-de-tren-delantero', 'equipos-para-flotas-y-taller-propio'],
    'elevadores-tijera': ['equipar-un-taller-de-detailing', 'equipar-un-taller-de-chapa-y-pintura'],
    'elevadores-pesados': ['equipos-para-flotas-y-taller-propio', 'equipos-para-fabricas-y-plantas-industriales'],
    'elevadores-motos': ['equipar-un-taller-mecanico'],
    'alineadoras': ['equipar-un-taller-de-tren-delantero', 'equipar-una-concesionaria'],
    'balanceadoras': ['equipar-una-gomeria', 'equipos-premium-para-taller'],
    'desarmadoras': ['equipar-una-gomeria', 'equipos-de-taller-economicos'],
    'herramientas-neumaticas': ['herramientas-y-maquinas-para-taller', 'equipos-para-fabricas-y-plantas-industriales'],
    'equipamiento-taller': ['herramientas-y-maquinas-para-taller', 'equipar-un-taller-mecanico'],
    'muebles-taller': ['herramientas-y-maquinas-para-taller'],
    'accesorios-balanceo': ['herramientas-y-maquinas-para-taller'],
    'aire-comprimido': ['equipos-para-fabricas-y-plantas-industriales', 'equipar-un-taller-de-chapa-y-pintura'],
}


def guide_link_html(slug, root):
    from guias_content import GUIAS
    h1 = {g['slug']: g['h1'] for g in GUIAS}
    g = CATEGORY_GUIDES.get(slug)
    links = []
    if g:
        links.append((g[0], g[1]))
    links += [(s, h1[s]) for s in CATEGORY_GUIDES_EXTRA.get(slug, []) if s in h1 and (not g or s != g[0])]
    if not links:
        return ''
    return ('<div class="container"><h2>Antes de comprar</h2>'
            + ''.join(f'<p><a href="{esc(root)}guias/{esc(s)}/">{esc(t)} →</a></p>' for s, t in links) + '</div>')


def blog_links_html(title, slugs, blog_by_slug, root):
    """Grilla de notas del blog relacionadas, con las mismas clases prod-card
    que usa el blog para 'Más noticias': no suma CSS nueva."""
    posts = [blog_by_slug[s] for s in slugs if s in blog_by_slug]
    if not posts:
        return ''
    cards = ''.join(
        f'<a class="prod-card" href="{esc(root)}blog/{esc(p["slug"])}/">'
        f'<div class="body"><h3>{esc(html_lib.unescape(p["title"]))}</h3></div></a>'
        for p in posts
    )
    return (f'<div class="container"><h2>{esc(title)}</h2>'
            f'<div class="prod-grid">{cards}</div></div>')


def breadcrumb_jsonld(items):
    """items: lista de (nombre, url_absoluta). El último suele ir sin url."""
    elements = []
    for i, (name, url) in enumerate(items, start=1):
        el = {"@type": "ListItem", "position": i, "name": name}
        if url:
            el["item"] = url
        elements.append(el)
    return {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": elements,
    }


def breadcrumb_html(items, root):
    """items: lista de (nombre, href_relativo o None para el actual)."""
    parts = []
    for name, href in items:
        if href:
            parts.append(f'<a href="{esc(root + href)}">{esc(name)}</a>')
        else:
            parts.append(f'<span>{esc(name)}</span>')
    return ' <span class="sep">/</span> '.join(parts)


def brand_logo_rel(slug):
    """'assets/img/marcas/logo-<slug>.<ext>' si el archivo existe (svg, webp o png),
    si no None.

    Fuente de verdad = el archivo en disco, no un mapa a mano: así no puede
    desincronizarse del BRAND_LOGOS de site.js (pasó con Prevost: tenía el
    archivo pero faltaba en el mapa y nunca mostraba su logo)."""
    for ext in ('svg', 'webp', 'png'):
        rel = f'assets/img/marcas/logo-{slug}.{ext}'
        if os.path.exists(os.path.join(BASE_DIR, rel)):
            return rel
    return None


def price_tag_html(sku, offers_by_sku, en_ficha=False):
    """Réplica estática de cardPriceHtml() de site.js. En la ficha aclara que la
    instalación no está incluida en el precio."""
    offer = (offers_by_sku or {}).get(sku)
    if not offer or (not offer['tienda'] and not en_ficha):
        return ''
    monto = '$ ' + f"{round(offer['price']):,}".replace(',', '.')
    iva = offer['iva']
    iva_lbl = (str(int(iva)) if float(iva).is_integer() else str(iva).replace('.', ',')) + '%'
    nota = ' · Instalación no incluida' if en_ficha else ''
    return f'<div class="price-tag">{monto}<span>IVA {iva_lbl} incluido{nota}</span></div>'


# Espejo de ORIGIN_BADGES de assets/js/site.js (sellos de origen sobre la foto):
# id -> dict(file, text, href, name, plain). "name" es el país (o "Marcado CE");
# country=True si es un país real, para countryOfOrigin del JSON-LD.
ORIGIN_BADGES = {
    'made-in-usa': dict(file='usa.svg', text='Made in USA', href='origen/estados-unidos/', name='Estados Unidos', country=True),
    'made-in-italy': dict(file='italy.svg', text='Made in Italy', href='origen/italia/', name='Italia', country=True),
    'made-in-germany': dict(file='germany.svg', text='Made in Germany', href='origen/alemania/', name='Alemania', country=True),
    'made-in-sweden': dict(file='sweden.svg', text='Made in Sweden', href='origen/suecia/', name='Suecia', country=True),
    'made-in-taiwan': dict(file='taiwan.svg', text='Made in Taiwan', href='origen/taiwan/', name='Taiwán', country=True),
    'ce-ue': dict(file='ce.webp', text='Marcado CE', href='origen/marcado-ce/', name='Marcado CE', country=False, plain=True),
}


def origin_badge_html(prod, root):
    """Sello sobre la foto de la tarjeta: etiqueta informativa, sin enlace (ver
    originBadgeHtml en site.js; sólo la ficha de producto lo enlaza)."""
    for bid in prod.get('badges') or []:
        b = ORIGIN_BADGES.get(bid)
        if b:
            cls = 'origin-badge' + (' origin-badge--plain' if b.get('plain') else '')
            # Texto SVG con textLength: se estira al ancho exacto de la bandera.
            t = b["text"].upper()
            w = round(len(t) * 4.8)
            return (f'<span class="{cls}" title="{esc(b["text"])}">'
                    f'<img src="{esc(root)}assets/img/iconos/origen/{b["file"]}" alt="">'
                    f'<svg class="ob-text" viewBox="0 0 {w} 9" aria-hidden="true">'
                    f'<text x="0" y="7.3" textLength="{w}" lengthAdjust="spacingAndGlyphs">{esc(t)}</text></svg></span>')
    return ''


def eager_first_images(grid_html, n=4):
    """Las primeras fotos de la grilla son el LCP: sin loading=lazy y la primera con fetchpriority alta."""
    for i in range(n):
        new = ' fetchpriority="high"' if i == 0 else ''
        grid_html = grid_html.replace(' loading="lazy" width="400" height="300"', new + ' width="400" height="300" data-e', 1)
    return grid_html.replace(' data-e', '')


def hay_dato(v):
    """Devuelve el valor si está cargado; '' si falta ("—", "-" o vacío)."""
    t = str(v or '').strip()
    return '' if t in ('', '—', '-') else t


def _num(v):
    """'4.535 kg' -> 4535 (0 si no hay dato)."""
    d = re.sub(r'\D', '', hay_dato(v).split(',')[0])
    return int(d) if d else 0


def categoria_elegir_html(slug, prods, cats_by_slug, brands_by_slug, offers_by_sku, root):
    """Frase de entrada y sección "¿Cuál me conviene?" de la categoría (scripts/categorias_content.py).
    Devuelve (lead, sección); vacíos si la categoría no tiene contenido propio."""
    c = CATEGORIAS.get(slug)
    if not c or not prods:
        return '', ''
    caps = [_num(p.get('capacity')) for p in prods if _num(p.get('capacity'))]
    datos = {'min': _kg(min(caps)) if caps else '', 'max': _kg(max(caps)) if caps else '', 'n': len(prods)}
    lead = esc(c['lead'].format(**datos))
    elegir = c['elegir'].replace('{max}', datos['max']).replace('{min}', datos['min'])

    if c['tabla'] == 'tipos':
        filas = []
        for sub, nombre, para in TIPOS_ELEVADOR:
            extra = cats_by_slug.get(sub, {}).get('productos_extra') or []
            ps = [p for p in prods if p.get('category') == sub or p['slug'] in extra]
            if not ps:
                continue
            cs = [_num(p.get('capacity')) for p in ps if _num(p.get('capacity'))]
            rango = (f'{_kg(min(cs))} a {_kg(max(cs))} kg' if cs and min(cs) != max(cs)
                     else (f'{_kg(cs[0])} kg' if cs else ''))
            filas.append(f'<tr><td><a href="{esc(root)}categoria/{esc(sub)}/">{esc(nombre)}</a></td>'
                         f'<td>{esc(para)}</td><td class="num">{esc(rango)}</td><td class="num">{len(ps)}</td></tr>')
        tabla = ('<div class="tabla-wrap"><table><thead><tr><th>Tipo</th><th>Para qué</th>'
                 '<th>Capacidad</th><th>Modelos</th></tr></thead><tbody>' + ''.join(filas) + '</tbody></table></div>')
    else:
        cols = c['tabla']
        titulos = {'cap': c.get('cap_titulo', 'Capacidad'), 'alt': 'Elevación', 'sello': 'Origen',
                   'ideal': 'Para qué sirve', 'precio': 'Precio final'}
        filas = []
        for p in prods:
            marca = brands_by_slug.get(p.get('brand'), {}).get('name', '')
            celdas = [f'<td><a href="{esc(root)}producto/{esc(p["slug"])}/">{esc(html_lib.unescape(p["name"]))}</a>'
                      + (f'<span class="marca">{esc(marca)}</span>' if marca else '') + '</td>']
            for col in cols:
                if col == 'cap':
                    celdas.append(f'<td class="num">{esc(hay_dato(p.get("capacity")))}</td>')
                elif col == 'alt':
                    alt = '' if p.get('sku') in ELEVACION_DUDOSA else hay_dato(p.get('lift_height'))
                    celdas.append(f'<td class="num">{esc(alt)}</td>')
                elif col == 'sello':
                    b = next((ORIGIN_BADGES[i] for i in (p.get('badges') or []) if i in ORIGIN_BADGES), None)
                    celdas.append(f'<td>{esc(b["name"]) if b else ""}</td>')
                elif col == 'ideal':
                    celdas.append(f'<td>{esc(p.get("summary") or "")}</td>')
                elif col == 'precio':
                    o = (offers_by_sku or {}).get(p.get('sku'))
                    txt = ('$ ' + f"{round(o['price']):,}".replace(',', '.')) if o and o.get('tienda') else 'Consultar'
                    celdas.append(f'<td class="precio">{esc(txt)}</td>')
            filas.append('<tr>' + ''.join(celdas) + '</tr>')
        tabla = ('<div class="tabla-wrap"><table><thead><tr><th>Modelo</th>'
                 + ''.join(f'<th>{esc(titulos[col])}</th>' for col in cols)
                 + '</tr></thead><tbody>' + ''.join(filas) + '</tbody></table></div>')
        if 'precio' in cols:
            tabla += ('<p class="nota-precios">Precios en pesos con IVA incluido. La instalación se cotiza '
                      'aparte. Los equipos sin precio se cotizan a medida.</p>')
    seccion = f'<div class="container"><h2>¿Cuál me conviene?</h2>{elegir}{tabla}</div>'
    return lead, seccion


def product_card_html(prod, brands_by_slug, root, offers_by_sku=None):
    """Réplica estática de productCard() de site.js, para que el HTML traiga los links."""
    brand = brands_by_slug.get(prod.get('brand'), {})
    brand_name = brand.get('name', '')
    img = ''
    if prod.get('image'):
        # Miniatura de scripts/generate_thumbs.py si existe (la original pesa 5-10 veces más)
        src = prod['image']
        thumb = re.sub(r'^(assets/img/productos/)([^/]+)$', r'\1t/\2', src)
        if thumb != src and os.path.exists(thumb):
            src = thumb
        img = (f'<img src="{esc(root + src)}" alt="{esc(prod["name"])}" '
               f'loading="lazy" width="400" height="300">')
    logo = brand_logo_rel(prod.get('brand', ''))
    thumb_brand = (f'<span class="thumb-brand"><img src="{esc(root + logo)}" alt="{esc(brand_name)}"></span>'
                   if logo else '')
    # Como site.js: sólo los datos cargados ("—" o "" no se muestran al comprador).
    specs = ''
    cap, alt = hay_dato(prod.get('capacity')), hay_dato(prod.get('lift_height'))
    if not (cap or alt):
        # Renglón invisible, como en site.js: alinea la grilla y deja el "Consultar precio" del CSS.
        specs = '<div class="spec" style="visibility: hidden"><span>— <b>—</b></span><span>— <b>—</b></span></div>'
    else:
        specs = ('<div class="spec">'
                 + (f'<span>Capacidad <b>{esc(cap)}</b></span>' if cap else '')
                 + (f'<span>Altura <b>{esc(alt)}</b></span>' if alt else '')
                 + '</div>')
    price = price_tag_html(prod.get('sku', ''), offers_by_sku)
    return (
        f'<a class="prod-card" href="{esc(root)}producto/{esc(prod["slug"])}/">'
        f'<div class="thumb">{img}{thumb_brand}{origin_badge_html(prod, root)}</div>'
        f'<div class="body">'
        + (f'<span class="brand-tag">{esc(brand_name)}</span>' if brand_name else '')
        + f'<h3>{esc(prod["name"])}</h3>'
        f'{specs}'
        f'{price}'
        f'</div></a>'
    )


def replace_empty_el(content, el_id, inner):
    """Rellena un contenedor vacío (<div id="x"></div>) con HTML prerenderizado.

    El JS lo sobrescribe al hidratar; esto existe para que el crawler vea el
    contenido y los links sin ejecutar JavaScript.

    Busca la etiqueta de cierre que corresponde contando anidamiento: el
    contenido inyectado trae <div> adentro, y un regex no-greedy cortaría en
    el primer </div>.
    """
    open_re = re.compile(
        r'<(?P<tag>\w+)[^>]*\bid="' + re.escape(el_id) + r'"[^>]*?(?P<self>/?)>'
    )
    m = open_re.search(content)
    if not m or m.group('self') == '/':
        return content

    tag = m.group('tag')
    start = m.end()
    depth = 1
    scan = re.compile(rf'<(/?){tag}\b[^>]*?(/?)>', re.I)
    pos = start
    while depth:
        nxt = scan.search(content, pos)
        if not nxt:
            return content  # markup desbalanceado: no tocar
        if nxt.group(1) == '/':
            depth -= 1
        elif nxt.group(2) != '/':
            depth += 1
        pos = nxt.end()
        if depth == 0:
            return content[:start] + inner + content[nxt.start():]
    return content


def make_og_block(title, description, image_url, url, og_type="website"):
    t = html_lib.escape(title, quote=True)
    d = html_lib.escape(description, quote=True)
    img = html_lib.escape(image_url, quote=True)
    u = html_lib.escape(url, quote=True)
    return (
        f'<meta property="og:type" content="{og_type}">\n'
        f'<meta property="og:site_name" content="{ORG_NAME}">\n'
        f'<meta property="og:title" content="{t}">\n'
        f'<meta property="og:description" content="{d}">\n'
        f'<meta property="og:image" content="{img}">\n'
        f'<meta property="og:url" content="{u}">\n'
        f'<meta name="twitter:card" content="summary_large_image">\n'
        f'<meta name="twitter:title" content="{t}">\n'
        f'<meta name="twitter:description" content="{d}">\n'
        f'<meta name="twitter:image" content="{img}">'
    )


def create_index_file(target_dir, template_path, root_depth, title=None, description=None,
                      og=None, seo=None, body=None):
    if not os.path.exists(target_dir):
        os.makedirs(target_dir)

    with open(template_path, 'r', encoding='utf-8') as f:
        content = f.read()

    # Adjust root path
    root_val = '../' * root_depth
    content = content.replace('meta name="tv-root" content=""', f'meta name="tv-root" content="{root_val}"')

    # Adjust asset paths (very basic replacement, assuming they start with assets/ or scripts/)
    # Better to use the rootPath() function in JS, but CSS/JS links in HTML need correction
    content = content.replace('href="assets/', f'href="{root_val}assets/')
    content = content.replace('src="assets/', f'src="{root_val}assets/')
    content = content.replace('src="scripts/', f'src="{root_val}scripts/')

    # Update title
    if title:
        # Google muestra ~60 caracteres: si con la marca se pasa, se prioriza el nombre completo del producto.
        completo = f"{title} — {ORG_NAME}"
        if len(completo) > 62 and len(title) >= 40:
            completo = title
        content = re.sub(r'<title>[^<]*</title>', lambda m: f'<title>{html_lib.escape(completo)}</title>', content, count=1)

    # Inject OG tags
    if og:
        og_block = make_og_block(og['title'], og.get('description', ''), og.get('image', ''), og['url'], og.get('type', 'website'))
        content = content.replace('</head>', og_block + '\n</head>', 1)

    # canonical + meta description + JSON-LD
    if seo:
        content = content.replace('</head>', seo + '\n</head>', 1)

    # Header y footer: los inyecta site.js en el cliente, así que sin esto el
    # crawler ve la página sin navegación ni enlaces internos.
    header, footer = load_chrome(root_val)
    if header:
        content = replace_empty_el(content, 'site-header', header)
        content = replace_empty_el(content, 'site-footer', footer)

    # Contenido prerenderizado dentro de los contenedores que hidrata el JS
    for el_id, inner in (body or {}).items():
        content = replace_empty_el(content, el_id, inner)

    target_path = os.path.join(target_dir, 'index.html')
    with open(target_path, 'w', encoding='utf-8') as f:
        f.write(content)

def update_static_pages(catalog):
    """Completa las páginas sueltas: chrome, canonical, description y JSON-LD.

    index.html, /catalogo/, /marcas/, /blog/ y las institucionales no salen de
    ninguna plantilla — sus templates ya no existen en la raíz, así que el
    generador las salteaba y quedaban sin nada. Se editan a mano, así que acá
    sólo se agrega lo que falta, de forma idempotente: se limpia lo inyectado
    antes y se vuelve a poner. El contenido editorial no se toca.
    """
    n_prod = len(catalog['products'])
    n_cat = len(catalog['categories'])
    n_marcas = len(catalog['brands'])

    # carpeta: (nombre para las migas, descripción, título completo).
    # El título va explícito y no derivado del que había: la home usaba el
    # formato "Sitio — Bajada", así que reescribir sólo el sufijo la dejaba en
    # "Trivium Center — Trivium Pro".
    paginas = {
        '': (None,
             f"Trivium Pro (antes Trivium Center): elevadores, alineadoras, balanceadoras y "
             f"desarmadoras para talleres y gomerías. Representantes oficiales de Rotary Lift y Hofmann.",
             f"{ORG_NAME} (ex Trivium Center): equipamiento para talleres"),
        'catalogo': ("Catálogo",
             f"{n_prod} equipos para taller y gomería en {n_cat} categorías: elevadores, "
             f"alineadoras, balanceadoras y desarmadoras. Envíos y servicio técnico en todo el país.",
             "Catálogo de equipos para taller: elevadores y alineadoras"),
        'instalacion-posventa-y-servicios': ("Servicios",
             "Instalación, puesta en marcha, mantenimiento preventivo y servicio "
             "post-venta de equipamiento de taller en todo el país.",
             f"Instalación y posventa — {ORG_NAME}"),
        'nosotros': ("Nosotros",
             f"{ORG_NAME}: equipamiento para talleres y gomerías en Argentina. "
             f"Representantes oficiales de Rotary Lift y Hofmann, con servicio "
             f"técnico e instalación propios.",
             f"Nosotros — {ORG_NAME}"),
        'equipos': ("Equipos",
             f"Elevadores, alineadoras, balanceadoras y desarmadoras para talleres y gomerías. "
             f"Línea económica {ORG_NAME} y premium de marcas importadas.",
             "Elevadores, alineadoras, balanceadoras y desarmadoras"),
        'contacto': ("Contacto",
             "Pedí tu cotización de equipamiento para taller. Atendemos consultas "
             "técnicas y comerciales en todo el país.",
             f"Contacto — {ORG_NAME}"),
        'lista-precios': ("Lista de precios",
             f"Lista de precios actualizada de equipamiento para taller {ORG_NAME}: "
             f"precio de lista y precio final con IVA de cada equipo, lista para "
             f"imprimir o descargar en PDF.",
             f"Lista de precios — {ORG_NAME}"),
        'terminos-y-condiciones': ("Términos y condiciones", "Términos y condiciones de compra de Trivium Pro: precios, pagos con Mercado Pago, entrega, garantía y defensa del consumidor.", f"Términos y condiciones de compra — {ORG_NAME}"),
        'cambios-devoluciones-y-arrepentimiento': ("Cambios y devoluciones", "Cómo cambiar, devolver o revocar una compra en Trivium Pro: 10 días corridos, botón de arrepentimiento y garantía.", f"Cambios, devoluciones y arrepentimiento — {ORG_NAME}"),
        'envios-y-entregas': ("Envíos y entregas", "Envíos de equipamiento para taller a todo el país: costo y plazo según destino, retiro en Buenos Aires y recepción del equipo. Instalación aparte.", f"Envíos y entregas — {ORG_NAME}"),
        'politica-de-privacidad': ("Política de privacidad", "Cómo Trivium Pro trata tus datos personales: qué datos recolectamos, para qué los usamos, con quién los compartimos y cómo ejercer tus derechos.", f"Política de privacidad — {ORG_NAME}"),
        'blog': ("Blog",
             "Notas técnicas para talleres y gomerías: alineación, balanceo, elevadores, "
             "desarmadoras y gestión del taller. Cómo elegir, instalar y mantener cada equipo.",
             f"Blog técnico para talleres y gomerías — {ORG_NAME}"),
    }

    for carpeta, (nombre, desc, titulo) in paginas.items():
        path = os.path.join(BASE_DIR, carpeta, 'index.html') if carpeta else os.path.join(BASE_DIR, 'index.html')
        if not os.path.exists(path):
            continue
        with open(path, encoding='utf-8') as fh:
            content = fh.read()

        root_val = '../' if carpeta else ''
        header, footer = load_chrome(root_val)
        if header:
            content = replace_empty_el(content, 'site-header', header)
            content = replace_empty_el(content, 'site-footer', footer)

        # El <title> y los OG están escritos a mano en cada archivo: hay que
        # reescribirlos o queda el nombre viejo del sitio tras el rebranding.
        content = re.sub(r'<title>.*?</title>',
                         f'<title>{html_lib.escape(titulo)}</title>',
                         content, count=1, flags=re.S)
        content = re.sub(r'\n?<meta property="og:[^>]*>', '', content)
        content = re.sub(r'\n?<meta name="twitter:[^>]*>', '', content)
        content = re.sub(r'\n?<link rel="canonical"[^>]*>', '', content)
        content = re.sub(r'\n?<meta name="description"[^>]*>', '', content)
        content = re.sub(r'\n?<meta name="robots"[^>]*>', '', content)
        content = re.sub(r'\n?<script type="application/ld\+json">.*?</script>', '',
                         content, flags=re.S)

        url = f"{SITE_URL}/{carpeta}/" if carpeta else f"{SITE_URL}/"
        if carpeta:
            jsonld = [breadcrumb_jsonld([("Inicio", f"{SITE_URL}/"), (nombre, url)])]
        else:
            # No hay SearchAction: el sitio no tiene buscador. Declarar uno que no
            # funciona es peor que no declarar nada — Google lo detecta al probarlo.
            #
            # No es LocalBusiness: Trivium Pro vende a talleres en todo el país,
            # no es un local a donde el público llega a comprar un elevador. La
            # dirección de Av. Donato Álvarez 7971 es la de Neumáticos Trivium
            # (misma razón social, TRIVIUM CENTER S.A.), así que va como address
            # de la Organization, no como local de esta marca.
            jsonld = [{
                "@context": "https://schema.org",
                "@type": ["Organization", "LocalBusiness"],
                # @id estable: el institucional (trivium.ar) y Neumáticos Trivium
                # referencian a esta unidad por el mismo id, y ésta declara a
                # Trivium Center como su organización madre. Cierra el grafo.
                "@id": f"{SITE_URL}/#organization",
                "name": ORG_NAME,
                "alternateName": ["Trivium Center", "Trivium Pro Argentina", "Trivium Center Pro"],
                "legalName": "Trivium Center S.A.",
                "parentOrganization": {"@id": "https://trivium.ar/#organization"},
                "url": f"{SITE_URL}/",
                "logo": f"{SITE_URL}/assets/img/logo-trivium.svg",
                "description": desc,
                "areaServed": {"@type": "Country", "name": "Argentina"},
                "address": {
                    "@type": "PostalAddress",
                    "streetAddress": "Av. Donato Álvarez 7971",
                    "addressLocality": "Córdoba",
                    "addressCountry": "AR",
                },
                "email": "info@trivium.ar",
                "telephone": "+54 9 11 2701-5294",
                "contactPoint": [{
                    "@type": "ContactPoint",
                    "contactType": "sales",
                    "telephone": "+54 9 11 2701-5294",
                    "email": "info@trivium.ar",
                    "areaServed": "AR",
                    "availableLanguage": "Spanish",
                }],
                "sameAs": [
                    "https://www.instagram.com/pro.trivium/",
                    "https://www.facebook.com/profile.php?id=61571497817317",
                    "https://www.youtube.com/channel/UCkyhOuIT5A9nZ7qCAszVIaQ",
                ],
            }, {
                "@context": "https://schema.org",
                "@type": "WebSite",
                "name": ORG_NAME,
                "alternateName": ["Trivium Center", "Trivium Pro Argentina"],
                "url": f"{SITE_URL}/",
            }, faq_jsonld(HOME_FAQS)]

        # /equipos/ tiene portada propia (generate_listing_covers.py); el resto, la general del sitio
        og_img = 'og/equipos.jpg' if carpeta == 'equipos' else 'og-trivium.png'
        og = make_og_block(titulo, desc,
                           f"{SITE_URL}/assets/img/{og_img}", url)
        content = content.replace('</head>', og + '\n' + make_seo_block(url, desc, jsonld) + '\n</head>', 1)
        with open(path, 'w', encoding='utf-8') as fh:
            fh.write(content)
    print(f"  -> {len(paginas)} páginas sueltas con chrome, canonical, description y JSON-LD")


def main():
    print("Generating pretty URLs...")
    
    with open(DATA_PATH, 'r', encoding='utf-8') as f:
        catalog = json.load(f)

    offers_by_sku, dolar_rate = load_public_offers()
    print(f"  ({len(offers_by_sku)} equipos con precio público para el schema Offer)")

    blog_path = os.path.join(BASE_DIR, 'data', 'blog.json')
    blog_by_slug = {}
    if os.path.exists(blog_path):
        with open(blog_path, encoding='utf-8') as f:
            blog_by_slug = {p['slug']: p for p in json.load(f)}

    # 1. Main Pages
    main_pages = {
        'nosotros.html': 'nosotros',
        'servicios.html': 'instalacion-posventa-y-servicios',
        'contacto.html': 'contacto',
        'catalogo.html': 'catalogo'
    }
    
    for template, folder in main_pages.items():
        template_path = os.path.join(BASE_DIR, template)
        if os.path.exists(template_path):
            print(f"  -> {folder}/")
            create_index_file(os.path.join(BASE_DIR, folder), template_path, 1)

    brands_by_slug = {b['slug']: b for b in catalog['brands']}
    cats_by_slug = {c['slug']: c for c in catalog['categories']}
    root2 = '../../'

    def descendants(slug):
        """Una categoría padre incluye los productos de sus hijas."""
        kids = {c['slug'] for c in catalog['categories'] if c.get('parent') == slug}
        return {slug} | kids

    sidebar_cats = ''.join(
        f'<li><a href="{root2}categoria/{esc(c["slug"])}/">{esc(c["name"])}</a></li>'
        for c in catalog['categories']
    )
    sidebar_brands = ''.join(
        f'<li><a href="{root2}marca/{esc(b["slug"])}/">{esc(b["name"])}</a></li>'
        for b in catalog['brands']
    )

    def _origin_count(bid):
        return sum(1 for p in catalog['products'] if bid in (p.get('badges') or []))

    sidebar_origen = ''.join(
        f'<li><a href="{root2}{b["href"]}">{esc(b["name"])}<b>{_origin_count(bid)}</b></a></li>'
        for bid, b in ORIGIN_BADGES.items()
    )

    # 2. Categories
    cat_template = os.path.join(BASE_DIR, 'categoria.html')
    if os.path.exists(cat_template):
        for cat in catalog['categories']:
            slug = cat['slug']
            print(f"  -> categoria/{slug}/")
            fam = descendants(slug)
            # productos_extra: equipos que se muestran también acá sin cambiar su categoría
            # (Pesados reúne los de mayor capacidad de 2 y 4 columnas).
            extra = cat.get('productos_extra') or []
            prods = [p for p in catalog['products'] if p.get('category') in fam or p['slug'] in extra]
            url = f"{SITE_URL}/categoria/{slug}/"
            tagline = cat.get('tagline') or ''
            # Las subcategorías de elevadores se llaman "Tijera" o "2 Columnas"
            # porque en el menú cuelgan de "Elevadores", pero como <title> y H1
            # no compiten por nada: ahí va el nombre largo.
            nombre = cat.get('seo_name') or cat['name']
            # En las 4 categorías donde compite gente buscando "barato" contra
            # gente buscando "el mejor", el <meta description> nombra las dos
            # puntas (Rotary Lift/Hofmann premium, Trivium Pro económica) para
            # calzar con ambas intenciones de búsqueda.
            if slug in ('elevadores', 'alineadoras', 'balanceadoras', 'desarmadoras'):
                premium = ("Rotary Lift y Challenger Lifts" if slug == 'elevadores' else "Hofmann")
                gama = (f"Premium de mayor calibre ({premium}) y línea económica "
                        "Trivium Pro.")
            else:
                gama = "Representantes oficiales Rotary Lift y Hofmann en Argentina."
            desc = clamp(
                f"{nombre} para taller: {len(prods)} equipos. {gama} "
                f"Instalación a cotizar en todo el país."
            )
            if slug in CATEGORY_HOOKS:
                partes = [CATEGORY_HOOKS[slug]]
                if slug.startswith('elevadores'):
                    caps = [int(re.sub(r'\D', '', str(p.get('capacity', ''))) or 0) for p in prods]
                    caps = [c for c in caps if c]
                    if caps and max(caps) - min(caps) < max(caps) * 0.05:
                        partes[0] += f", hasta {_kg(max(caps))} kg"
                    elif caps:
                        partes[0] += f", de {_kg(min(caps))} a {_kg(max(caps))} kg"
                marcas = []
                for p in prods:
                    n = brands_by_slug.get(p.get('brand'), {}).get('name')
                    if n and n not in marcas:
                        marcas.append(n)
                if marcas:
                    partes.append(", ".join(marcas[:-1]) + " y " + marcas[-1] if len(marcas) > 1 else marcas[0])
                # Si con el cierre se pasa del largo de Google, se saca el cierre
                # entero antes que cortar una frase a la mitad.
                larga = ". ".join(partes) + ". Instalación a cotizar en todo el país."
                desc = larga if len(larga) <= 158 else ". ".join(partes) + "."

            crumbs = [("Inicio", ""), ("Catálogo", "catalogo/")]
            if cat.get('parent') and cat['parent'] in cats_by_slug:
                parent = cats_by_slug[cat['parent']]
                crumbs.append((parent['name'], f"categoria/{parent['slug']}/"))
            crumbs.append((cat['name'], None))
            jsonld = [breadcrumb_jsonld([
                (n, SITE_URL + '/' + (h or '')) if h is not None else (n, url)
                for n, h in crumbs
            ])]
            _cover = listing_cover('categoria', slug)
            jsonld.append(collection_jsonld(nombre, url, desc, _cover))
            if prods:
                jsonld.append(itemlist_jsonld(prods))
            # Las FAQ van sólo en la categoría raíz (elevadores, no
            # elevadores-tijera): ahí es donde busca la gente y donde un LLM
            # arma la comparación premium/económica, no en cada subtipo.
            faqs = CATEGORY_FAQS.get(slug, [])
            if faqs:
                jsonld.append(faq_jsonld(faqs))
            posts_html = blog_links_html(
                "Guías relacionadas", CATEGORY_BLOG_POSTS.get(slug) or NOTAS_SUBCATEGORIA.get(slug, []),
                blog_by_slug, root2)
            cat_lead, cat_elegir = categoria_elegir_html(
                slug, prods, cats_by_slug, brands_by_slug, offers_by_sku, root2)
            posts_html = guide_link_html(slug, root2) + posts_html
            grid = ''.join(product_card_html(p, brands_by_slug, root2, offers_by_sku) for p in prods)
            grid = eager_first_images(grid)
            create_index_file(
                os.path.join(BASE_DIR, 'categoria', slug), cat_template, 2,
                title=CATEGORY_TITLES.get(slug, nombre),
                og={'type': 'website', 'title': f"{nombre} — Equipamiento de taller",
                    'description': desc, 'image': _cover,
                    'url': url},
                seo=make_seo_block(url, desc, jsonld),
                body={
                    'crumbs': breadcrumb_html(crumbs, root2),
                    'cat-title': esc(nombre),
                    'cat-tag': esc(tagline),
                    'cat-count': f"{len(prods)} productos",
                    'count': f"{len(prods)} productos",
                    'cat-list': sidebar_cats,
                    'brand-list': sidebar_brands,
                    'origin-list': sidebar_origen,
                    'grid': grid,
                    'cat-lead': cat_lead,
                    'cat-elegir': cat_elegir,
                    'cat-faq': faq_html(f"Preguntas frecuentes sobre {nombre.lower()}", faqs),
                    'cat-posts': posts_html,
                },
            )

    # 3. Brands (using marca/ prefix as per old site)
    if os.path.exists(cat_template):
        for brand in catalog['brands']:
            slug = brand['slug']
            print(f"  -> marca/{slug}/")
            prods = [p for p in catalog['products'] if p.get('brand') == slug]
            url = f"{SITE_URL}/marca/{slug}/"
            note = brand.get('note') or ''
            desc = clamp(
                f"{brand['name']} en Argentina: {len(prods)} equipos disponibles. {note}. "
                f"Venta, instalación y servicio post-venta en todo el país por {ORG_NAME}."
            )
            brand_title = f"{brand['name']} Argentina"
            if slug in BRAND_SEO:
                brand_title, desc = BRAND_SEO[slug]
                desc = clamp(desc.format(n=len(prods)))
            crumbs = [("Inicio", ""), ("Marcas", "marcas/"), (brand['name'], None)]
            jsonld = [breadcrumb_jsonld([
                (n, SITE_URL + '/' + (h or '')) if h is not None else (n, url)
                for n, h in crumbs
            ])]
            # La marca como entidad (schema.org/Brand): nombre descriptivo, logo y url,
            # para buscadores y asistentes de IA.
            try:
                from marcas_content import MARCAS as _MARCAS
            except ImportError:
                _MARCAS = {}
            _mi = _MARCAS.get(slug, {})
            brand_ld = {"@context": "https://schema.org", "@type": "Brand",
                        "@id": f"{SITE_URL}/marca/{slug}/#brand", "name": brand['name'], "url": url}
            if _mi:
                brand_ld["alternateName"] = _mi['nombre_seo']
                brand_ld["description"] = f"{_mi['resumen']} {_mi['desc']}"
            _logo = brand_logo_rel(slug)
            if _logo:
                brand_ld["logo"] = f"{SITE_URL}/{_logo}"
            jsonld.append(brand_ld)
            _cover = listing_cover('marca', slug)
            jsonld.append(collection_jsonld(f"{brand['name']} en Argentina", url, desc, _cover))
            if prods:
                jsonld.append(itemlist_jsonld(prods))
            grid = ''.join(product_card_html(p, brands_by_slug, root2, offers_by_sku) for p in prods)
            grid = eager_first_images(grid)
            create_index_file(
                os.path.join(BASE_DIR, 'marca', slug), cat_template, 2,
                title=brand_title,
                og={'type': 'website', 'title': f"{brand['name']} en Argentina",
                    'description': desc, 'image': _cover,
                    'url': url},
                seo=make_seo_block(url, desc, jsonld),
                body={
                    'crumbs': breadcrumb_html(crumbs, root2),
                    'cat-title': esc(brand['name']),
                    'cat-tag': esc(note),
                    'cat-count': f"{len(prods)} productos",
                    'count': f"{len(prods)} productos",
                    'cat-list': sidebar_cats,
                    'brand-list': sidebar_brands,
                    'origin-list': sidebar_origen,
                    'grid': grid,
                    'cat-posts': (
                        f'<div class="container"><h2>Antes de comprar</h2>'
                        f'<p><a href="{root2}guias/equipos-de-taller-economicos/">'
                        f'Equipos de taller económicos: cuándo conviene la línea Trivium Pro →</a></p></div>'
                        if slug == 'trivium-pro' else ''),
                },
            )

    # 4. Products
    prod_template = os.path.join(BASE_DIR, 'producto.html')
    if os.path.exists(prod_template):
        for prod in catalog['products']:
            slug = prod['slug']
            url = f"{SITE_URL}/producto/{slug}/"
            brand = brands_by_slug.get(prod.get('brand'), {})
            cat = cats_by_slug.get(prod.get('category'), {})

            if prod.get('summary'):
                raw_desc = prod['summary']
            elif prod.get('bullets'):
                raw_desc = ' · '.join(prod['bullets'][:3])
            else:
                raw_desc = strip_tags(prod.get('html_description', '')) or prod['name']
            desc = product_meta_description(prod)

            og = {
                'type': 'product',
                'title': prod['name'],
                'description': desc,
                'image': f"{SITE_URL}/{prod['image']}" if prod.get('image') else '',
                'url': url,
            }

            # --- migas ---
            crumbs = [("Inicio", ""), ("Catálogo", "catalogo/")]
            if cat:
                if cat.get('parent') and cat['parent'] in cats_by_slug:
                    par = cats_by_slug[cat['parent']]
                    crumbs.append((par['name'], f"categoria/{par['slug']}/"))
                crumbs.append((cat['name'], f"categoria/{cat['slug']}/"))
            crumbs.append((prod['name'], None))

            # --- structured data ---
            product_ld = {
                "@context": "https://schema.org",
                "@type": "Product",
                "name": prod['name'],
                "description": strip_tags(raw_desc),
                "url": url,
                "sku": prod.get('sku', ''),
                "category": cat.get('name', ''),
            }
            if prod.get('image'):
                product_ld["image"] = [f"{SITE_URL}/{i}" for i in
                                       (prod.get('images') or [prod['image']])]
            if brand:
                product_ld["brand"] = {"@type": "Brand", "name": brand['name']}
            # País de fabricación (schema.org/countryOfOrigin) sólo si el sello es un
            # país; "Marcado CE" no es un origen y no se declara como tal.
            for bid in prod.get('badges') or []:
                ob = ORIGIN_BADGES.get(bid)
                if ob and ob.get('country'):
                    product_ld["countryOfOrigin"] = {"@type": "Country", "name": ob['name']}
                    break
            props = []
            # "—" es el placeholder del catálogo para "sin dato": no se declara como valor.
            if prod.get('capacity') and prod['capacity'].strip() not in ('—', '-'):
                props.append({"@type": "PropertyValue", "name": "Capacidad",
                              "value": prod['capacity']})
            if prod.get('lift_height') and prod['lift_height'].strip() not in ('—', '-'):
                props.append({"@type": "PropertyValue", "name": "Altura de elevación",
                              "value": prod['lift_height']})
            if props:
                product_ld["additionalProperty"] = props
            if prod.get('ali'):
                # Certificación ALI verificada en el directorio de ALI (data/catalog.json: "ali").
                a = prod['ali']
                product_ld["hasCertification"] = {
                    "@type": "Certification",
                    "name": "ALI Certified (Gold Label)",
                    "certificationIdentification": a['model'],
                    "issuedBy": {"@type": "Organization", "name": "Automotive Lift Institute (ALI)",
                                 "url": "https://www.autolift.org/"},
                    "url": ("https://www.autolift.org/ali-directory-of-certified-car-lifts/search-certified-car-lifts/"
                            f"?productCat={a['cat']}&manufac={a['manufac']}&ModNum&rateval=%3D&rateload&searchsubmit=Search&lift_id={a['lift_id']}"),
                }
            offer = offers_by_sku.get(prod.get('sku'))
            if offer:
                if offer.get('modelo'):
                    product_ld["mpn"] = offer['modelo']
                product_ld["offers"] = {
                    "@type": "Offer",
                    "url": url,
                    "priceCurrency": "ARS",
                    "price": offer['price'],
                    "priceValidUntil": offer['valid'],
                    "availability": "https://schema.org/InStock",
                    "itemCondition": "https://schema.org/NewCondition",
                    "priceSpecification": {
                        "@type": "UnitPriceSpecification",
                        "price": offer['price'],
                        "priceCurrency": "ARS",
                        "valueAddedTaxIncluded": True,
                    },
                    "seller": {"@type": "Organization", "name": ORG_NAME},
                    # Derecho de revocación de 10 días corridos (art. 34, Ley 24.240); gastos de devolución a cargo del proveedor.
                    "hasMerchantReturnPolicy": {
                        "@type": "MerchantReturnPolicy",
                        "applicableCountry": "AR",
                        "returnPolicyCategory": "https://schema.org/MerchantReturnFiniteReturnWindow",
                        "merchantReturnDays": 10,
                        "returnMethod": "https://schema.org/ReturnByMail",
                        "returnFees": "https://schema.org/FreeReturn",
                        "merchantReturnLink": f"{SITE_URL}/cambios-devoluciones-y-arrepentimiento/",
                    },
                }
            jsonld = [product_ld, breadcrumb_jsonld([
                (n, SITE_URL + '/' + (h or '')) if h is not None else (n, url)
                for n, h in crumbs
            ])]
            # Preguntas frecuentes del producto (mismo texto que la ficha PDF): visibles y en JSON-LD.
            import fichas_datos as _fd
            _spec = _fd.build_spec(prod, catalog, _FICHAS_EXTRA)
            prod_faqs = _fd.faqs(_spec)
            jsonld.append(faq_jsonld(prod_faqs))

            # --- cuerpo prerenderizado ---
            gallery = ''
            if prod.get('image'):
                gallery = (f'<div class="pd-media"><img src="{esc(root2 + prod["image"])}" '
                           f'alt="{esc(prod["name"])}" width="800" height="600">')
                caps = prod.get('image_captions') or {}
                for extra in (prod.get('images') or [])[1:]:
                    cap = caps.get(extra, '')
                    gallery += (f'<figure class="pd-static-fig"><img src="{esc(root2 + extra)}" '
                                f'alt="{esc(prod["name"] + (" — " + cap if cap else ""))}" loading="lazy">'
                                + (f'<figcaption>{esc(cap)}</figcaption>' if cap else '') + '</figure>')
                gallery += '</div>'
            bullets = ''
            if prod.get('bullets'):
                lis = ''.join(f'<li>{esc(b)}</li>' for b in prod['bullets'])
                bullets = f'<ul class="pd-bullets">{lis}</ul>'
            specs = ''
            spec_rows = [(k, prod.get(v)) for k, v in
                         (("Capacidad", 'capacity'), ("Altura de elevación", 'lift_height'),
                          ("SKU", 'sku'))]
            spec_rows = [(k, v) for k, v in spec_rows if hay_dato(v)]
            if spec_rows:
                specs = ('<dl class="pd-specs">' +
                         ''.join(f'<dt>{esc(k)}</dt><dd>{esc(v)}</dd>' for k, v in spec_rows) +
                         '</dl>')
            brand_line = ''
            if brand:
                brand_line = (f'<p class="pd-brand"><a href="{root2}marca/{esc(brand["slug"])}/">'
                              f'{esc(brand["name"])}</a></p>')

            # html_description viene de WooCommerce con rutas relativas
            # ("assets/pdf/..."), que desde /producto/<slug>/ apuntan dos niveles
            # más abajo y dan 404. producto.html las reescribe al hidratar, pero
            # el HTML servido también tiene que salir correcto.
            rich = prod.get("html_description", "")
            rich = rich.replace('href="assets/', f'href="{root2}assets/')
            rich = rich.replace('src="assets/', f'src="{root2}assets/')
            pd_html = (
                f'<article class="pd-static">'
                f'{gallery}'
                f'<div class="pd-info">'
                f'<h1>{esc(prod["name"])}</h1>'
                f'{brand_line}'
                f'<p class="pd-summary">{esc(strip_tags(raw_desc))}</p>'
                f'{price_tag_html(prod.get("sku"), offers_by_sku, True)}'
                f'<p class="pd-fin"><strong>Financiación disponible.</strong> Consultá planes de pago. <a href="{root2}contacto/">Pedí tu cotización</a> para empezar.</p>'
                f'{specs}{ali_cert_html(prod, root2)}{bullets}'
                f'{rich}'
                f'</div></article>'
            )

            related = [p for p in catalog['products']
                       if p.get('category') == prod.get('category') and p['slug'] != slug][:8]
            related_html = ''.join(product_card_html(p, brands_by_slug, root2, offers_by_sku) for p in related)

            create_index_file(
                os.path.join(BASE_DIR, 'producto', slug), prod_template, 2,
                title=prod['name'], og=og,
                seo=make_seo_block(url, desc, jsonld),
                body={
                    'crumbs': breadcrumb_html(crumbs, root2),
                    'pd-wrap': pd_html,
                    'related': related_html,
                    'pd-qa': quick_qa_html(prod, _spec, offers_by_sku.get(prod.get('sku')), root2, 'https://wa.me/5491127015294?text='),
                    'pd-guide': product_guide_html(prod.get('category'), root2, prod_faqs, _notas_producto(prod, catalog, blog_by_slug, root2)),
                },
            )

    update_static_pages(catalog)

    print(f"Done! Generated folders for {len(catalog['products'])} products and {len(catalog['categories'])} categories.")

if __name__ == "__main__":
    main()
