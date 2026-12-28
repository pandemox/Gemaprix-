import os
import shutil

def detect_and_normalize_logo():
    assets_dir = os.path.join("public", "assets")
    os.makedirs(assets_dir, exist_ok=True)
    candidates = []
    for folder in [assets_dir, os.path.join("..", "foto")]:
        if os.path.isdir(folder):
            for fname in os.listdir(folder):
                low = fname.lower()
                if "logo" in low and any(low.endswith(ext) for ext in [".png", ".jpg", ".jpeg", ".webp"]):
                    candidates.append(os.path.join(folder, fname))
    if not candidates:
        return "assets/logo-gemaprix.jpg", "#FAF8F4"

    src = candidates[0]
    with open(src, "rb") as f:
        header = f.read(12)

    if header.startswith(b"\x89PNG"):
        target_name = "logo-gemaprix.png"
    elif header[:4] == b"RIFF" and header[8:12] == b"WEBP":
        target_name = "logo-gemaprix.webp"
    else:
        target_name = "logo-gemaprix.jpg"

    dst = os.path.join(assets_dir, target_name)
    if os.path.abspath(src) != os.path.abspath(dst):
        shutil.copy2(src, dst)

    bg_hex = "#FAF8F4"
    try:
        from PIL import Image
        with Image.open(dst) as im:
            rgb = im.convert("RGB").getpixel((2, 2))
            bg_hex = "#{:02X}{:02X}{:02X}".format(rgb[0], rgb[1], rgb[2])
    except Exception:
        pass

    print(f"Logo listo: {dst} | Color base detectado: {bg_hex}")
    return f"assets/{target_name}", bg_hex

LOGO_PATH, LOGO_BG = detect_and_normalize_logo()

FILES = {
    "src/styles/global.css": r"""@import "tailwindcss";

@theme {
  --font-sans: "Inter", ui-sans-serif, system-ui, sans-serif;
  --font-mono: "JetBrains Mono", ui-monospace, SFMono-Regular, monospace;
}

:root {
  --logo-bg: __LOGO_BG__;
}

html {
  scroll-behavior: smooth;
  font-size: 16px;
}

body {
  background-color: #ffffff;
  color: #072133;
}

.bg-logo-surface {
  background-color: var(--logo-bg);
}
""",
    "src/layouts/BaseLayout.astro": r"""---
import '../styles/global.css';

interface Props {
  title: string;
  description: string;
  image?: string;
  canonicalPath?: string;
  schema?: Record<string, unknown> | Record<string, unknown>[];
}

const {
  title,
  description,
  image = '__LOGO_PATH__',
  canonicalPath = '',
  schema
} = Astro.props;

const base = import.meta.env.BASE_URL.endsWith('/')
  ? import.meta.env.BASE_URL
  : `${import.meta.env.BASE_URL}/`;

const siteOrigin = Astro.site?.toString().replace(/\/$/, '') || 'https://gemaprix.com.bo';
const fullCanonical = `${siteOrigin}${base}${canonicalPath.replace(/^\//, '')}`;
const fullImage = image.startsWith('http')
  ? image
  : `${siteOrigin}${base}${image.replace(/^\//, '')}`;

const organizationSchema = {
  '@context': 'https://schema.org',
  '@type': 'LocalBusiness',
  name: 'Importadora y Distribuidora GEMAPRIX',
  alternateName: ['gemaprix', 'GEMAPRIX', 'Gema Prix', 'GemaPrix Bolivia'],
  url: `${siteOrigin}${base}`,
  logo: `${siteOrigin}${base}__LOGO_PATH__`,
  image: `${siteOrigin}${base}__LOGO_PATH__`,
  description:
    'Importadora y Distribuidora GEMAPRIX: empresa boliviana en La Paz con 1 año de recorrido abasteciendo a empresas nacionales e instituciones públicas como Ministerio de la Presidencia, Órgano Electoral y Órgano Judicial.',
  address: {
    '@type': 'PostalAddress',
    addressLocality: 'La Paz',
    addressCountry: 'BO'
  },
  areaServed: 'BO'
};

const schemas = schema
  ? Array.isArray(schema)
    ? [organizationSchema, ...schema]
    : [organizationSchema, schema]
  : [organizationSchema];
---

<!doctype html>
<html lang="es">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>{title}</title>
    <meta name="description" content={description} />
    <meta name="robots" content="index, follow" />
    <link rel="canonical" href={fullCanonical} />

    <meta property="og:type" content="website" />
    <meta property="og:site_name" content="GEMAPRIX" />
    <meta property="og:title" content={title} />
    <meta property="og:description" content={description} />
    <meta property="og:url" content={fullCanonical} />
    <meta property="og:image" content={fullImage} />
    <meta property="og:locale" content="es_BO" />

    <meta name="twitter:card" content="summary_large_image" />
    <meta name="twitter:title" content={title} />
    <meta name="twitter:description" content={description} />
    <meta name="twitter:image" content={fullImage} />

    <link rel="icon" href={`${base}__LOGO_PATH__`} />
    <link rel="preconnect" href="https://fonts.googleapis.com" />
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
    <link
      href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800;900&family=JetBrains+Mono:wght@500;600&display=swap"
      rel="stylesheet"
    />

    {schemas.map((s) => (
      <script type="application/ld+json" set:html={JSON.stringify(s)} />
    ))}
  </head>
  <body class="bg-white text-[#072133] font-sans antialiased selection:bg-[#00B87C]/20 selection:text-[#072133]">
    <slot />
  </body>
</html>
""",
    "src/lib/store.ts": r"""export interface CatalogProduct {
  id: string;
  slug: string;
  sku: string;
  nombre: string;
  marca: string;
  categoria: string;
  subcategoria: string;
  condicion: string;
  sector: string;
  iva_incluido: boolean;
  descripcion: string;
  especificaciones: { clave: string; valor: string }[];
  tags: string[];
  imagen: string;
  relacionados: string[];
}

export interface QuoteItem {
  slug: string;
  sku: string;
  nombre: string;
  marca: string;
  categoria: string;
  imagen: string;
  cantidad: number;
}

export interface SavedFilters {
  categoria: string;
  subcategoria: string;
  marca: string;
  color: string;
  busqueda: string;
  pagina: number;
}

export interface ProductAccent {
  colorKey: string;
  colorLabel: string;
  borderHex: string;
  dotHex: string;
}

export const LOGO_ASSET = '__LOGO_PATH__';
export const WHATSAPP_NUMBER = '59170000000';

export const SOCIAL_LINKS = [
  { name: 'Facebook', url: '', active: false },
  { name: 'Instagram', url: '', active: false },
  { name: 'TikTok', url: '', active: false },
  { name: 'LinkedIn', url: '', active: false }
];

export const MAIN_CATEGORIES = [
  'Toners y Tintas',
  'Limpieza',
  'Papel',
  'Material de Escritorio',
  'Material de Computacion'
] as const;

export const CATEGORY_LABELS: Record<string, string> = {
  'Toners y Tintas': 'Tóners y Tintas',
  Limpieza: 'Limpieza',
  Papel: 'Papel',
  'Material de Escritorio': 'Material de Escritorio',
  'Material de Computacion': 'Material de Computación'
};

export const CATEGORY_DESCRIPTIONS: Record<string, string> = {
  'Toners y Tintas':
    'Tóners láser, botellas de tinta, drums y cintas originales y compatibles para oficinas e instituciones.',
  Limpieza:
    'Insumos comerciales de desinfección, bioseguridad, higiene institucional y grado hospitalario en Bolivia.',
  Papel:
    'Resmas de papel bond carta, oficio y colores en marcas líderes como Boreal, Chamex, Brio, Millennium y Milcar.',
  'Material de Escritorio':
    'Artículos de archivo, escritura, organización y suministros diarios para oficinas y entidades.',
  'Material de Computacion':
    'Cámaras web, mouses, teclados, mousepads, almacenamiento, protección eléctrica y accesorios para PC.'
};

const QUOTE_KEY = 'gemaprix_quote_v3';
const FILTER_KEY = 'gemaprix_filters_v3';
const QUOTE_EVENT = 'gemaprix:quote-updated';
const FILTER_EVENT = 'gemaprix:filters-updated';

export const DEFAULT_FILTERS: SavedFilters = {
  categoria: 'Toners y Tintas',
  subcategoria: 'Todas',
  marca: 'Todas',
  color: 'Todos',
  busqueda: '',
  pagina: 1
};

export function withBase(base: string, path: string): string {
  const cleanBase = base.endsWith('/') ? base : `${base}/`;
  const cleanPath = path.replace(/^\/+/, '');
  return `${cleanBase}${cleanPath}`;
}

export function normalizeSearchText(value: string): string {
  return String(value || '')
    .normalize('NFD')
    .replace(/[\u0300-\u036f]/g, '')
    .toLowerCase()
    .trim();
}

export function syncLogoBackgroundColor(img: HTMLImageElement): void {
  if (typeof document === 'undefined' || !img.naturalWidth || !img.naturalHeight) return;
  try {
    const canvas = document.createElement('canvas');
    canvas.width = 4;
    canvas.height = 4;
    const ctx = canvas.getContext('2d');
    if (!ctx) return;
    ctx.drawImage(img, 0, 0, 4, 4, 0, 0, 4, 4);
    const data = ctx.getImageData(2, 2, 1, 1).data;
    if (data[3] > 240) {
      const hex = `#${[data[0], data[1], data[2]]
        .map((n) => n.toString(16).padStart(2, '0'))
        .join('')}`;
      document.documentElement.style.setProperty('--logo-bg', hex);
    }
  } catch {
    return;
  }
}

export function getProductAccent(product: CatalogProduct): ProductAccent {
  const text = normalizeSearchText(`${product.nombre} ${product.subcategoria} ${product.tags.join(' ')}`);

  if (/\b(cian|cyan|azul|blue)\b/.test(text) || /t6642|ce311|cb541|ce261|cf361/.test(text)) {
    return { colorKey: 'Cian / Azul', colorLabel: 'Cian / Azul', borderHex: '#00A8C6', dotHex: '#00A8C6' };
  }
  if (/\b(magenta|rojo|roja|rojas|red|rosado)\b/.test(text) || /t6643|ce313|cb543|ce263|cf363/.test(text)) {
    return { colorKey: 'Magenta / Rojo', colorLabel: 'Magenta / Rojo', borderHex: '#E5197A', dotHex: '#E5197A' };
  }
  if (/\b(amarillo|yellow)\b/.test(text) || /t6644|ce312|cb542|ce262|cf362/.test(text)) {
    return { colorKey: 'Amarillo', colorLabel: 'Amarillo', borderHex: '#EAB308', dotHex: '#EAB308' };
  }
  if (/\b(colores|color|tricolor|multicolor)\b/.test(text)) {
    return { colorKey: 'Colores', colorLabel: 'Colores', borderHex: '#00B87C', dotHex: '#00B87C' };
  }
  if (/\b(negro|negra|negras|black)\b/.test(text) || /t6641|ce310|cb540|cf248|t2320|tn-323/.test(text)) {
    return { colorKey: 'Negro', colorLabel: 'Negro', borderHex: '#072133', dotHex: '#072133' };
  }
  if (/\b(blanco|blanca|bond|carta|oficio|a4)\b/.test(text)) {
    return { colorKey: 'Blanco', colorLabel: 'Blanco', borderHex: '#00A8C6', dotHex: '#CBD5E1' };
  }
  if (/\b(verde|green)\b/.test(text)) {
    return { colorKey: 'Verde', colorLabel: 'Verde', borderHex: '#00B87C', dotHex: '#00B87C' };
  }

  const byCategory: Record<string, ProductAccent> = {
    'Toners y Tintas': { colorKey: 'Estandar', colorLabel: 'Consumible', borderHex: '#072133', dotHex: '#072133' },
    Limpieza: { colorKey: 'Estandar', colorLabel: 'Institucional', borderHex: '#00B87C', dotHex: '#00B87C' },
    Papel: { colorKey: 'Blanco', colorLabel: 'Blanco', borderHex: '#00A8C6', dotHex: '#00A8C6' },
    'Material de Escritorio': { colorKey: 'Estandar', colorLabel: 'Oficina', borderHex: '#97D700', dotHex: '#97D700' },
    'Material de Computacion': { colorKey: 'Estandar', colorLabel: 'Tecnología', borderHex: '#00A8C6', dotHex: '#00A8C6' }
  };

  return byCategory[product.categoria] || {
    colorKey: 'Estandar',
    colorLabel: 'General',
    borderHex: '#00B87C',
    dotHex: '#00B87C'
  };
}

export function getShortDescription(product: CatalogProduct): string {
  if (product.categoria === 'Toners y Tintas') {
    return `${product.condicion} marca ${product.marca}. Impresión nítida y alto rendimiento para oficinas.`;
  }
  if (product.categoria === 'Limpieza') {
    return `Insumo de ${product.subcategoria.toLowerCase()} marca ${product.marca} para ${product.sector.toLowerCase()}.`;
  }
  if (product.categoria === 'Papel') {
    return `Presentación ${product.subcategoria.toLowerCase()} marca ${product.marca} para impresión diaria.`;
  }
  if (product.categoria === 'Material de Computacion') {
    return `${product.subcategoria} marca ${product.marca} diseñado para estaciones de trabajo.`;
  }
  return `Artículo de ${product.subcategoria.toLowerCase()} marca ${product.marca} para oficina y organización.`;
}

export function getQuote(): QuoteItem[] {
  if (typeof window === 'undefined') return [];
  try {
    const raw = localStorage.getItem(QUOTE_KEY);
    return raw ? JSON.parse(raw) : [];
  } catch {
    return [];
  }
}

export function saveQuote(items: QuoteItem[]): void {
  if (typeof window === 'undefined') return;
  localStorage.setItem(QUOTE_KEY, JSON.stringify(items));
  window.dispatchEvent(new CustomEvent(QUOTE_EVENT, { detail: items }));
}

export function addToQuote(product: CatalogProduct, cantidad: number): QuoteItem[] {
  const safeQty = Math.max(1, Math.min(9999, Math.floor(cantidad || 1)));
  const items = getQuote();
  const existing = items.find((i) => i.slug === product.slug);
  if (existing) {
    existing.cantidad += safeQty;
  } else {
    items.push({
      slug: product.slug,
      sku: product.sku,
      nombre: product.nombre,
      marca: product.marca,
      categoria: product.categoria,
      imagen: product.imagen,
      cantidad: safeQty
    });
  }
  saveQuote(items);
  return items;
}

export function updateQuoteQty(slug: string, cantidad: number): QuoteItem[] {
  const items = getQuote();
  if (cantidad <= 0) {
    const filtered = items.filter((i) => i.slug !== slug);
    saveQuote(filtered);
    return filtered;
  }
  const updated = items.map((i) =>
    i.slug === slug ? { ...i, cantidad: Math.min(9999, Math.floor(cantidad)) } : i
  );
  saveQuote(updated);
  return updated;
}

export function removeFromQuote(slug: string): QuoteItem[] {
  const filtered = getQuote().filter((i) => i.slug !== slug);
  saveQuote(filtered);
  return filtered;
}

export function clearQuote(): void {
  saveQuote([]);
}

export function subscribeQuote(callback: (items: QuoteItem[]) => void): () => void {
  if (typeof window === 'undefined') return () => {};
  const handler = () => callback(getQuote());
  window.addEventListener(QUOTE_EVENT, handler);
  window.addEventListener('storage', handler);
  return () => {
    window.removeEventListener(QUOTE_EVENT, handler);
    window.removeEventListener('storage', handler);
  };
}

export function getSavedFilters(): SavedFilters {
  if (typeof window === 'undefined') return { ...DEFAULT_FILTERS };
  try {
    const raw = localStorage.getItem(FILTER_KEY);
    if (!raw) return { ...DEFAULT_FILTERS };
    const parsed = { ...DEFAULT_FILTERS, ...JSON.parse(raw) };
    if (!(MAIN_CATEGORIES as readonly string[]).includes(parsed.categoria)) {
      parsed.categoria = DEFAULT_FILTERS.categoria;
    }
    return parsed;
  } catch {
    return { ...DEFAULT_FILTERS };
  }
}

export function saveFilters(filters: SavedFilters, emit = false): void {
  if (typeof window === 'undefined') return;
  localStorage.setItem(FILTER_KEY, JSON.stringify(filters));
  if (emit) {
    window.dispatchEvent(new CustomEvent(FILTER_EVENT, { detail: filters }));
  }
}

export function subscribeFilters(callback: (filters: SavedFilters) => void): () => void {
  if (typeof window === 'undefined') return () => {};
  const handler = () => callback(getSavedFilters());
  window.addEventListener(FILTER_EVENT, handler);
  return () => {
    window.removeEventListener(FILTER_EVENT, handler);
  };
}

function sanitizeText(value: string): string {
  return value.replace(/[<>]/g, '').trim().slice(0, 160);
}

export function buildWhatsAppUrl(
  items: QuoteItem[],
  cliente: { nombre: string; empresa: string; ciudad: string; notas: string }
): string {
  const lines: string[] = [
    'CONSULTA DE COTIZACION - IMPORTADORA Y DISTRIBUIDORA GEMAPRIX',
    '----------------------------------------'
  ];

  const nombre = sanitizeText(cliente.nombre);
  const empresa = sanitizeText(cliente.empresa);
  const ciudad = sanitizeText(cliente.ciudad);
  const notas = sanitizeText(cliente.notas);

  if (nombre) lines.push(`Solicitante: ${nombre}`);
  if (empresa) lines.push(`Empresa / Institucion: ${empresa}`);
  if (ciudad) lines.push(`Ciudad: ${ciudad}`);
  lines.push('');
  lines.push('PRODUCTOS CONSULTADOS:');

  items.forEach((item, idx) => {
    lines.push(
      `${idx + 1}. [${item.sku}] ${item.nombre} (${item.marca}) - Cantidad: ${item.cantidad}`
    );
  });

  const totalUnidades = items.reduce((acc, i) => acc + i.cantidad, 0);
  lines.push('');
  lines.push(`Total de referencias: ${items.length}`);
  lines.push(`Total de unidades: ${totalUnidades}`);

  if (notas) {
    lines.push('');
    lines.push(`Observaciones: ${notas}`);
  }

  return `https://wa.me/${WHATSAPP_NUMBER}?text=${encodeURIComponent(lines.join('\n'))}`;
}

export function buildSingleProductWhatsAppUrl(product: CatalogProduct, cantidad: number): string {
  const safeQty = Math.max(1, Math.floor(cantidad || 1));
  const lines = [
    'CONSULTA DE PRODUCTO - GEMAPRIX',
    '----------------------------------------',
    `Producto: ${product.nombre}`,
    `Codigo / SKU: ${product.sku}`,
    `Marca: ${product.marca}`,
    `Categoria: ${product.categoria}`,
    `Cantidad estimada: ${safeQty}`,
    '',
    'Quisiera recibir informacion y cotizacion de este producto.'
  ];
  return `https://wa.me/${WHATSAPP_NUMBER}?text=${encodeURIComponent(lines.join('\n'))}`;
}

export function buildGeneralWhatsAppUrl(): string {
  const msg = 'Hola GEMAPRIX, quisiera solicitar informacion y cotizacion sobre sus productos.';
  return `https://wa.me/${WHATSAPP_NUMBER}?text=${encodeURIComponent(msg)}`;
}
""",
    "src/components/Navbar.tsx": r"""import { useEffect, useState } from 'react';
import {
  ChevronDown,
  ClipboardList,
  Menu,
  X
} from 'lucide-react';
import {
  CATEGORY_LABELS,
  DEFAULT_FILTERS,
  getQuote,
  LOGO_ASSET,
  MAIN_CATEGORIES,
  saveFilters,
  subscribeQuote,
  syncLogoBackgroundColor,
  withBase
} from '../lib/store';

interface Props {
  base: string;
  activePath?: 'inicio' | 'nosotros' | 'catalogo' | 'contacto' | 'producto' | 'cotizacion';
}

export default function Navbar({ base, activePath = 'inicio' }: Props) {
  const [quoteCount, setQuoteCount] = useState(0);
  const [mobileOpen, setMobileOpen] = useState(false);
  const [catalogMenuOpen, setCatalogMenuOpen] = useState(false);
  const [mobileCatalogOpen, setMobileCatalogOpen] = useState(false);

  useEffect(() => {
    const syncQuote = () => {
      const total = getQuote().reduce((acc, item) => acc + item.cantidad, 0);
      setQuoteCount(total);
    };
    syncQuote();
    return subscribeQuote(() => syncQuote());
  }, []);

  const selectCategoryFromNav = (cat: string) => {
    saveFilters(
      {
        ...DEFAULT_FILTERS,
        categoria: cat,
        pagina: 1
      },
      true
    );
    setCatalogMenuOpen(false);
    setMobileOpen(false);
  };

  const navLinkClass = (active: boolean) =>
    `inline-flex items-center gap-1 text-sm sm:text-[15px] font-bold transition ${
      active ? 'text-[#00B87C]' : 'text-[#072133] hover:text-[#00B87C]'
    }`;

  return (
    <header className="sticky top-0 z-40 w-full bg-logo-surface border-b border-[#072133]/10">
      <div className="max-w-[1400px] mx-auto px-5 sm:px-8 lg:px-12 h-16 sm:h-[76px] flex items-center justify-between gap-5">
        <a
          href={withBase(base, '')}
          className="flex items-center gap-3 shrink-0"
        >
          <img
            src={withBase(base, LOGO_ASSET)}
            alt="Importadora y Distribuidora GEMAPRIX"
            onLoad={(e) => syncLogoBackgroundColor(e.currentTarget)}
            className="h-12 sm:h-14 w-auto object-contain"
          />
          <div className="hidden xl:block pl-3 border-l border-[#072133]/15 leading-tight">
            <span className="block text-sm font-extrabold text-[#072133]">La Paz, Bolivia</span>
            <span className="block text-xs text-slate-600">Importadora y Distribuidora</span>
          </div>
        </a>

        <nav className="hidden lg:flex items-center gap-8">
          <a href={withBase(base, '')} className={navLinkClass(activePath === 'inicio')}>
            Inicio
          </a>
          <a href={withBase(base, 'nosotros/')} className={navLinkClass(activePath === 'nosotros')}>
            Nosotros
          </a>

          <div
            className="relative"
            onMouseEnter={() => setCatalogMenuOpen(true)}
            onMouseLeave={() => setCatalogMenuOpen(false)}
          >
            <a
              href={withBase(base, 'catalogo/')}
              className={navLinkClass(activePath === 'catalogo' || activePath === 'producto')}
            >
              <span>Catálogo</span>
              <ChevronDown className="w-4 h-4" />
            </a>

            {catalogMenuOpen && (
              <div className="absolute left-0 top-full pt-2.5 w-64 z-50">
                <div className="bg-white rounded-2xl border border-slate-200 shadow-xl py-2 overflow-hidden">
                  {MAIN_CATEGORIES.map((cat) => (
                    <a
                      key={cat}
                      href={withBase(base, `catalogo/?cat=${encodeURIComponent(cat)}`)}
                      onClick={() => selectCategoryFromNav(cat)}
                      className="block px-4 py-2.5 text-sm font-bold text-[#072133] hover:bg-logo-surface hover:text-[#00B87C] transition"
                    >
                      {CATEGORY_LABELS[cat]}
                    </a>
                  ))}
                </div>
              </div>
            )}
          </div>

          <a href={withBase(base, 'contacto/')} className={navLinkClass(activePath === 'contacto')}>
            Contacto
          </a>
        </nav>

        <div className="hidden lg:flex items-center gap-3">
          <a
            href={withBase(base, 'cotizacion/')}
            className={`inline-flex items-center gap-2 rounded-full px-5 py-2.5 text-sm font-bold transition ${
              activePath === 'cotizacion'
                ? 'bg-[#072133] text-white'
                : 'bg-[#00B87C] hover:bg-[#009E69] text-white shadow-sm shadow-emerald-600/20'
            }`}
          >
            <ClipboardList className="w-4 h-4" />
            <span>Mi consulta</span>
            <span className="inline-flex items-center justify-center min-w-6 h-6 px-1.5 rounded-full bg-white text-[#072133] text-xs font-extrabold">
              {quoteCount}
            </span>
          </a>
        </div>

        <div className="flex lg:hidden items-center gap-2">
          <a
            href={withBase(base, 'cotizacion/')}
            className="inline-flex items-center gap-1.5 rounded-full bg-[#00B87C] text-white px-3.5 py-2 text-xs sm:text-sm font-bold shadow-xs"
          >
            <ClipboardList className="w-4 h-4" />
            <span>Consulta</span>
            <span className="inline-flex items-center justify-center min-w-5 h-5 px-1 rounded-full bg-white text-[#072133] text-xs font-extrabold">
              {quoteCount}
            </span>
          </a>
          <button
            type="button"
            onClick={() => setMobileOpen(!mobileOpen)}
            aria-label="Abrir menú de navegación"
            className="inline-flex items-center justify-center w-11 h-11 rounded-full border border-[#072133]/20 bg-white/70 text-[#072133] cursor-pointer"
          >
            {mobileOpen ? <X className="w-5 h-5" /> : <Menu className="w-5 h-5" />}
          </button>
        </div>
      </div>

      {mobileOpen && (
        <div className="lg:hidden border-t border-[#072133]/10 bg-logo-surface px-5 py-4 space-y-1.5 shadow-lg">
          <a
            href={withBase(base, '')}
            onClick={() => setMobileOpen(false)}
            className={`block rounded-2xl px-4 py-2.5 text-base font-bold ${
              activePath === 'inicio' ? 'bg-white text-[#00B87C]' : 'text-[#072133] hover:bg-white/70'
            }`}
          >
            Inicio
          </a>
          <a
            href={withBase(base, 'nosotros/')}
            onClick={() => setMobileOpen(false)}
            className={`block rounded-2xl px-4 py-2.5 text-base font-bold ${
              activePath === 'nosotros' ? 'bg-white text-[#00B87C]' : 'text-[#072133] hover:bg-white/70'
            }`}
          >
            Nosotros
          </a>

          <div className="rounded-2xl overflow-hidden">
            <div className="flex items-center justify-between">
              <a
                href={withBase(base, 'catalogo/')}
                onClick={() => setMobileOpen(false)}
                className={`flex-1 px-4 py-2.5 text-base font-bold ${
                  activePath === 'catalogo' ? 'text-[#00B87C]' : 'text-[#072133]'
                }`}
              >
                Catálogo
              </a>
              <button
                type="button"
                onClick={() => setMobileCatalogOpen(!mobileCatalogOpen)}
                aria-label="Ver líneas del catálogo"
                className="p-2.5 text-[#072133] cursor-pointer"
              >
                <ChevronDown className={`w-5 h-5 transition ${mobileCatalogOpen ? 'rotate-180' : ''}`} />
              </button>
            </div>
            {mobileCatalogOpen && (
              <div className="pl-4 pb-2 space-y-1">
                {MAIN_CATEGORIES.map((cat) => (
                  <a
                    key={cat}
                    href={withBase(base, `catalogo/?cat=${encodeURIComponent(cat)}`)}
                    onClick={() => selectCategoryFromNav(cat)}
                    className="block rounded-xl px-4 py-2 text-sm font-semibold text-[#072133]/85 hover:bg-white/80"
                  >
                    {CATEGORY_LABELS[cat]}
                  </a>
                ))}
              </div>
            )}
          </div>

          <a
            href={withBase(base, 'contacto/')}
            onClick={() => setMobileOpen(false)}
            className={`block rounded-2xl px-4 py-2.5 text-base font-bold ${
              activePath === 'contacto' ? 'bg-white text-[#00B87C]' : 'text-[#072133] hover:bg-white/70'
            }`}
          >
            Contacto
          </a>
        </div>
      )}
    </header>
  );
}
""",
    "src/components/HeroCarousel.tsx": r"""import { useEffect, useState } from 'react';
import {
  ArrowRight,
  Award,
  Building2,
  CheckCircle2,
  ChevronLeft,
  ChevronRight,
  Compass,
  Pause,
  Play,
  ShieldCheck,
  Target
} from 'lucide-react';
import {
  LOGO_ASSET,
  syncLogoBackgroundColor,
  withBase
} from '../lib/store';

interface Props {
  base: string;
  totalProducts: number;
}

interface ValueItem {
  label: string;
  detail: string;
}

interface SlideItem {
  id: string;
  eyebrow: string;
  title: string;
  paragraphs: string[];
  highlights?: string[];
  values?: ValueItem[];
  icon: typeof Award;
}

const SLIDES: SlideItem[] = [
  {
    id: 'quienes-somos',
    eyebrow: 'Importadora y Distribuidora GEMAPRIX',
    title: '¿Quiénes Somos?',
    paragraphs: [
      'En IMPORTADORA Y DISTRIBUIDORA GEMAPRIX somos una empresa boliviana dedicada a la comercialización y distribución de productos y suministros para oficinas, empresas e instituciones. Contamos con una amplia variedad de productos en las líneas de papelería, material de escritorio, artículos de oficina, productos de limpieza, material eléctrico y suministros en general.',
      'Trabajamos con una visión orientada a la calidad, la eficiencia y la satisfacción de nuestros clientes, ofreciendo soluciones de abastecimiento con precios competitivos, atención personalizada y cumplimiento oportuno. En GEMAPRIX creemos que un buen servicio comienza con la confianza y se fortalece con cada compromiso cumplido.'
    ],
    highlights: [
      '1 año de recorrido en La Paz',
      'Precios competitivos',
      'Atención personalizada',
      'Cumplimiento oportuno'
    ],
    icon: Building2
  },
  {
    id: 'mision',
    eyebrow: 'Nuestro propósito institucional',
    title: 'Nuestra Misión',
    paragraphs: [
      'Brindar soluciones integrales de abastecimiento mediante la comercialización y distribución de productos de calidad, ofreciendo variedad, precios competitivos y un servicio eficiente que responda a las necesidades de nuestros clientes, contribuyendo al desarrollo y funcionamiento de empresas e instituciones.'
    ],
    highlights: [
      'Soluciones integrales',
      'Variedad de marcas líderes',
      'Servicio eficiente',
      'Respaldo con facturación IVA'
    ],
    icon: Target
  },
  {
    id: 'vision',
    eyebrow: 'Proyección a nivel nacional',
    title: 'Nuestra Visión',
    paragraphs: [
      'Consolidarnos como una empresa referente a nivel nacional en la comercialización y distribución de suministros para oficinas e instituciones, reconocida por nuestra calidad, confiabilidad, capacidad de respuesta e innovación, construyendo relaciones comerciales duraderas basadas en la excelencia y la satisfacción de nuestros clientes.'
    ],
    highlights: [
      'Referente a nivel nacional',
      'Calidad y confiabilidad',
      'Capacidad de respuesta',
      'Relaciones duraderas'
    ],
    icon: Compass
  },
  {
    id: 'experiencia',
    eyebrow: '1 año de recorrido en La Paz',
    title: 'Nuestra Experiencia',
    paragraphs: [
      'Contamos con 1 año de recorrido vendiendo con empresas nacionales en el área de La Paz y experiencia en la comercialización y provisión de bienes para instituciones públicas y empresas privadas, atendiendo diferentes requerimientos de abastecimiento. A través de nuestra participación en procesos de contratación y operaciones comerciales, hemos fortalecido nuestra capacidad de gestión, coordinación con proveedores, organización logística y cumplimiento de especificaciones técnicas y condiciones de entrega.',
      'Nuestra experiencia nos permite ofrecer soluciones oportunas, productos adecuados y un servicio responsable, respaldado por el compromiso de cumplir con las expectativas de nuestros clientes.'
    ],
    highlights: [
      'Ministerio de la Presidencia',
      'Órgano Electoral',
      'Órgano Judicial',
      'Empresas Nacionales en La Paz'
    ],
    icon: Award
  },
  {
    id: 'valores',
    eyebrow: 'Principios que nos representan',
    title: 'Nuestros Valores',
    paragraphs: [],
    values: [
      { label: 'Confianza', detail: 'Construimos relaciones comerciales transparentes y duraderas.' },
      { label: 'Calidad', detail: 'Seleccionamos productos que responden a las necesidades de nuestros clientes.' },
      { label: 'Compromiso', detail: 'Cumplimos con responsabilidad cada compromiso comercial.' },
      { label: 'Eficiencia', detail: 'Ofrecemos soluciones ágiles y oportunas de abastecimiento.' },
      { label: 'Orientación al cliente', detail: 'Trabajamos para satisfacer las expectativas de quienes confían en nosotros.' }
    ],
    icon: ShieldCheck
  }
];

export default function HeroCarousel({ base, totalProducts }: Props) {
  const [activeIndex, setActiveIndex] = useState(0);
  const [paused, setPaused] = useState(false);

  useEffect(() => {
    if (paused) return;
    const timer = window.setInterval(() => {
      setActiveIndex((prev) => (prev + 1) % SLIDES.length);
    }, 2000);
    return () => window.clearInterval(timer);
  }, [paused]);

  const activeSlide = SLIDES[activeIndex];
  const SlideIcon = activeSlide.icon;

  return (
    <section className="bg-logo-surface border-b border-[#072133]/10 lg:min-h-[calc(100svh-76px)] flex items-center">
      <div className="w-full max-w-[1400px] mx-auto px-5 sm:px-8 lg:px-12 py-8 sm:py-10">
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-8 lg:gap-12 items-center lg:min-h-[420px]">
          <div className="lg:col-span-8 flex flex-col justify-center">
            <div className="inline-flex self-start items-center gap-2 rounded-full bg-[#00B87C]/12 border border-[#00B87C]/30 px-4 py-1.5 text-xs sm:text-sm font-bold text-[#072133]">
              <SlideIcon className="w-4 h-4 text-[#00B87C] shrink-0" />
              <span>{activeSlide.eyebrow}</span>
            </div>

            <h1 className="mt-4 text-3xl sm:text-5xl lg:text-[50px] font-extrabold text-[#072133] tracking-tight leading-[1.08]">
              {activeSlide.title}
            </h1>

            {activeSlide.paragraphs.length > 0 && (
              <div className="mt-4 space-y-3 max-w-3xl">
                {activeSlide.paragraphs.map((text, idx) => (
                  <p key={idx} className="text-sm sm:text-base lg:text-[17px] text-[#072133]/85 leading-relaxed">
                    {text}
                  </p>
                ))}
              </div>
            )}

            {activeSlide.values && (
              <div className="mt-4 grid grid-cols-1 sm:grid-cols-2 gap-2.5 max-w-3xl">
                {activeSlide.values.map((val) => (
                  <div
                    key={val.label}
                    className="rounded-2xl bg-white/80 border border-[#072133]/10 px-4 py-3 flex items-start gap-2.5"
                  >
                    <CheckCircle2 className="w-4 h-4 text-[#00B87C] shrink-0 mt-0.5" />
                    <p className="text-xs sm:text-sm text-[#072133]/85 leading-snug">
                      <strong className="text-[#072133] font-extrabold">{val.label}:</strong> {val.detail}
                    </p>
                  </div>
                ))}
              </div>
            )}

            {activeSlide.highlights && (
              <div className="mt-5 flex flex-wrap gap-2">
                {activeSlide.highlights.map((item) => (
                  <span
                    key={item}
                    className="inline-flex items-center gap-1.5 rounded-full bg-white/85 border border-[#072133]/12 px-3.5 py-1.5 text-xs sm:text-sm font-bold text-[#072133]"
                  >
                    <span className="w-2 h-2 rounded-full bg-[#00A8C6] shrink-0" />
                    {item}
                  </span>
                ))}
              </div>
            )}
          </div>

          <div className="lg:col-span-4 flex flex-col items-center justify-center text-center">
            <img
              src={withBase(base, LOGO_ASSET)}
              alt="Importadora y Distribuidora GEMAPRIX"
              onLoad={(e) => syncLogoBackgroundColor(e.currentTarget)}
              className="w-48 sm:w-60 lg:w-68 h-auto object-contain"
            />
            <div className="mt-5 w-full max-w-xs grid grid-cols-3 gap-2 pt-4 border-t border-[#072133]/12">
              <div>
                <span className="block text-xl font-extrabold text-[#00B87C]">1 Año</span>
                <span className="block text-[11px] font-semibold text-slate-600">En La Paz</span>
              </div>
              <div>
                <span className="block text-xl font-extrabold text-[#00A8C6]">{totalProducts}</span>
                <span className="block text-[11px] font-semibold text-slate-600">Productos</span>
              </div>
              <div>
                <span className="block text-xl font-extrabold text-[#072133]">IVA</span>
                <span className="block text-[11px] font-semibold text-slate-600">Facturado</span>
              </div>
            </div>
            <p className="mt-3 text-xs font-semibold text-slate-600 max-w-xs">
              Experiencia con empresas nacionales, Ministerio de la Presidencia, Órgano Electoral y Órgano Judicial.
            </p>
          </div>
        </div>

        <div className="mt-7 pt-5 border-t border-[#072133]/10 flex flex-wrap items-center justify-between gap-4">
          <div className="flex items-center gap-3">
            <div className="flex items-center gap-2">
              {SLIDES.map((s, idx) => (
                <button
                  key={s.id}
                  type="button"
                  onClick={() => setActiveIndex(idx)}
                  aria-label={`Ver ${s.title}`}
                  className={`h-2.5 rounded-full transition-all cursor-pointer ${
                    idx === activeIndex ? 'w-10 bg-[#00B87C]' : 'w-2.5 bg-[#072133]/25 hover:bg-[#072133]/45'
                  }`}
                />
              ))}
            </div>
            <div className="flex items-center gap-1.5 ml-2">
              <button
                type="button"
                onClick={() => setActiveIndex((prev) => (prev - 1 + SLIDES.length) % SLIDES.length)}
                aria-label="Anterior"
                className="w-9 h-9 rounded-full border border-[#072133]/15 bg-white/80 hover:border-[#00A8C6] hover:text-[#00A8C6] inline-flex items-center justify-center text-[#072133] transition cursor-pointer"
              >
                <ChevronLeft className="w-4 h-4" />
              </button>
              <button
                type="button"
                onClick={() => setActiveIndex((prev) => (prev + 1) % SLIDES.length)}
                aria-label="Siguiente"
                className="w-9 h-9 rounded-full border border-[#072133]/15 bg-white/80 hover:border-[#00A8C6] hover:text-[#00A8C6] inline-flex items-center justify-center text-[#072133] transition cursor-pointer"
              >
                <ChevronRight className="w-4 h-4" />
              </button>
              <button
                type="button"
                onClick={() => setPaused((p) => !p)}
                aria-label={paused ? 'Reanudar carrusel' : 'Pausar carrusel'}
                className="w-9 h-9 rounded-full border border-[#072133]/15 bg-white/80 hover:border-[#00B87C] hover:text-[#00B87C] inline-flex items-center justify-center text-[#072133] transition cursor-pointer"
              >
                {paused ? <Play className="w-4 h-4" /> : <Pause className="w-4 h-4" />}
              </button>
            </div>
          </div>

          <div className="flex flex-wrap items-center gap-3">
            <a
              href={withBase(base, 'nosotros/')}
              className="inline-flex items-center justify-center rounded-full border border-[#072133]/20 bg-white/80 hover:border-[#072133] text-[#072133] font-bold text-sm px-5 py-3 transition"
            >
              Conocer más de GEMAPRIX
            </a>
            <a
              href={withBase(base, 'catalogo/')}
              className="inline-flex items-center gap-2 rounded-full bg-[#00B87C] hover:bg-[#009E69] text-white font-bold text-sm px-6 py-3 shadow-md shadow-emerald-600/20 transition"
            >
              <span>Ver Catálogo de Productos</span>
              <ArrowRight className="w-4 h-4" />
            </a>
          </div>
        </div>
      </div>
    </section>
  );
}
""",
    "src/components/CatalogBrowser.tsx": r"""import { type KeyboardEvent, useEffect, useMemo, useRef, useState } from 'react';
import {
  ArrowUpRight,
  ChevronLeft,
  ChevronRight,
  FileText,
  Monitor,
  Package,
  PenTool,
  Printer,
  RotateCcw,
  Search,
  SlidersHorizontal,
  Sparkles,
  Tag,
  X
} from 'lucide-react';
import {
  type CatalogProduct,
  CATEGORY_DESCRIPTIONS,
  CATEGORY_LABELS,
  DEFAULT_FILTERS,
  getProductAccent,
  getSavedFilters,
  getShortDescription,
  MAIN_CATEGORIES,
  normalizeSearchText,
  saveFilters,
  type SavedFilters,
  subscribeFilters,
  withBase
} from '../lib/store';

interface Props {
  products: CatalogProduct[];
  base: string;
}

interface QuickSuggestion {
  kind: 'marca' | 'subcategoria';
  label: string;
  categoria: string;
  count: number;
}

const ITEMS_PER_PAGE = 24;

function CategoryIcon({ category }: { category: string }) {
  const cls = 'w-4 h-4 shrink-0';
  if (category === 'Toners y Tintas') return <Printer className={cls} />;
  if (category === 'Limpieza') return <Sparkles className={cls} />;
  if (category === 'Papel') return <FileText className={cls} />;
  if (category === 'Material de Escritorio') return <PenTool className={cls} />;
  return <Monitor className={cls} />;
}

function ProductImage({ src, alt, brand, sku }: { src: string; alt: string; brand: string; sku: string }) {
  const [failed, setFailed] = useState(false);

  if (!src || failed) {
    return (
      <div className="w-full h-full flex flex-col items-center justify-center bg-logo-surface rounded-2xl p-4 text-center border border-[#072133]/8">
        <Package className="w-9 h-9 text-slate-300 mb-2" />
        <span className="text-xs font-bold text-[#072133] uppercase tracking-wide">{brand}</span>
        <span className="text-xs font-mono text-slate-500 mt-1">{sku}</span>
      </div>
    );
  }

  return (
    <img
      src={src}
      alt={alt}
      loading="lazy"
      decoding="async"
      onError={() => setFailed(true)}
      className="w-full h-full object-contain transition duration-300 group-hover:scale-[1.05]"
    />
  );
}

function getPageNumbers(current: number, total: number): (number | 'ellipsis')[] {
  if (total <= 7) {
    return Array.from({ length: total }, (_, i) => i + 1);
  }
  const pages: (number | 'ellipsis')[] = [1];
  const start = Math.max(2, current - 1);
  const end = Math.min(total - 1, current + 1);
  if (start > 2) pages.push('ellipsis');
  for (let p = start; p <= end; p++) pages.push(p);
  if (end < total - 1) pages.push('ellipsis');
  pages.push(total);
  return pages;
}

function scoreProductMatch(p: CatalogProduct, normalizedQuery: string, tokens: string[]): number {
  if (!normalizedQuery) return 0;
  const nameNorm = normalizeSearchText(p.nombre);
  const skuNorm = normalizeSearchText(p.sku);
  const brandNorm = normalizeSearchText(p.marca);
  const catNorm = normalizeSearchText(p.categoria);
  const subNorm = normalizeSearchText(p.subcategoria);
  const tagsNorm = normalizeSearchText(p.tags.join(' '));
  const combined = `${nameNorm} ${skuNorm} ${brandNorm} ${catNorm} ${subNorm} ${tagsNorm}`;

  if (!tokens.every((t) => combined.includes(t))) return 0;

  let score = 15;
  if (skuNorm === normalizedQuery) score += 120;
  else if (skuNorm.includes(normalizedQuery)) score += 90;
  if (nameNorm.startsWith(normalizedQuery)) score += 70;
  else if (nameNorm.includes(normalizedQuery)) score += 50;
  if (brandNorm === normalizedQuery) score += 45;
  else if (brandNorm.includes(normalizedQuery)) score += 25;
  if (subNorm.includes(normalizedQuery)) score += 20;
  return score;
}

function matchesSearchTokens(p: CatalogProduct, tokens: string[]): boolean {
  if (tokens.length === 0) return true;
  const combined = normalizeSearchText(
    `${p.nombre} ${p.sku} ${p.marca} ${p.categoria} ${p.subcategoria} ${p.tags.join(' ')}`
  );
  return tokens.every((t) => combined.includes(t));
}

function HighlightMatch({ text, query }: { text: string; query: string }) {
  const cleanQ = query.trim();
  if (!cleanQ) return <>{text}</>;
  const escaped = cleanQ.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
  const parts = text.split(new RegExp(`(${escaped})`, 'ig'));
  return (
    <>
      {parts.map((part, idx) =>
        part.toLowerCase() === cleanQ.toLowerCase() ? (
          <mark key={idx} className="bg-emerald-100 text-[#072133] font-extrabold rounded px-0.5">
            {part}
          </mark>
        ) : (
          <span key={idx}>{part}</span>
        )
      )}
    </>
  );
}

export default function CatalogBrowser({ products, base }: Props) {
  const [filters, setFilters] = useState<SavedFilters>(DEFAULT_FILTERS);
  const [hydrated, setHydrated] = useState(false);
  const [mobileFiltersOpen, setMobileFiltersOpen] = useState(false);
  const [dropdownOpen, setDropdownOpen] = useState(false);
  const [activeSuggestionIdx, setActiveSuggestionIdx] = useState(-1);
  const catalogTopRef = useRef<HTMLDivElement | null>(null);
  const searchBoxRef = useRef<HTMLDivElement | null>(null);

  const pickBestCategoryForSearch = (candidate: SavedFilters): SavedFilters => {
    const norm = normalizeSearchText(candidate.busqueda);
    if (!norm) return candidate;
    const tokens = norm.split(/\s+/).filter(Boolean);
    const currentMatches = products.filter(
      (p) => p.categoria === candidate.categoria && matchesSearchTokens(p, tokens)
    ).length;
    if (currentMatches > 0) return candidate;

    let bestCat = candidate.categoria;
    let bestCount = 0;
    for (const cat of MAIN_CATEGORIES) {
      const count = products.filter((p) => p.categoria === cat && matchesSearchTokens(p, tokens)).length;
      if (count > bestCount) {
        bestCount = count;
        bestCat = cat;
      }
    }
    return bestCount > 0
      ? { ...candidate, categoria: bestCat, subcategoria: 'Todas', marca: 'Todas', color: 'Todos', pagina: 1 }
      : candidate;
  };

  useEffect(() => {
    const params = new URLSearchParams(window.location.search);
    const urlCat = params.get('cat');
    let initial = getSavedFilters();

    if (urlCat && (MAIN_CATEGORIES as readonly string[]).includes(urlCat)) {
      initial = {
        ...DEFAULT_FILTERS,
        categoria: urlCat,
        pagina: 1
      };
      saveFilters(initial, false);
    } else {
      initial = pickBestCategoryForSearch(initial);
    }

    setFilters(initial);
    setHydrated(true);

    return subscribeFilters((updated) => {
      const resolved = pickBestCategoryForSearch(updated);
      saveFilters(resolved, false);
      setFilters(resolved);
    });
  }, [products]);

  useEffect(() => {
    const handleOutside = (e: MouseEvent) => {
      if (searchBoxRef.current && !searchBoxRef.current.contains(e.target as Node)) {
        setDropdownOpen(false);
      }
    };
    document.addEventListener('mousedown', handleOutside);
    return () => document.removeEventListener('mousedown', handleOutside);
  }, []);

  const updateFilters = (patch: Partial<SavedFilters>, scrollToCatalog = false) => {
    setFilters((prev) => {
      let next: SavedFilters = { ...prev, ...patch };
      if (patch.busqueda !== undefined) {
        next = pickBestCategoryForSearch(next);
      }
      saveFilters(next, false);
      return next;
    });
    if (scrollToCatalog && catalogTopRef.current) {
      catalogTopRef.current.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }
  };

  const normalizedQuery = normalizeSearchText(filters.busqueda);
  const queryTokens = useMemo(
    () => normalizedQuery.split(/\s+/).filter(Boolean),
    [normalizedQuery]
  );

  const searchRecommendations = useMemo(() => {
    if (!normalizedQuery) {
      return { quick: [] as QuickSuggestion[], items: [] as CatalogProduct[], totalGlobal: 0 };
    }

    const scored: { product: CatalogProduct; score: number }[] = [];
    const brandMap = new Map<string, { categoria: string; count: number }>();
    const subMap = new Map<string, { categoria: string; count: number }>();

    for (const p of products) {
      const score = scoreProductMatch(p, normalizedQuery, queryTokens);
      if (score > 0) {
        scored.push({ product: p, score });
      }

      const brandNorm = normalizeSearchText(p.marca);
      if (brandNorm.includes(normalizedQuery) || queryTokens.some((t) => brandNorm.includes(t))) {
        const key = `${p.marca}__${p.categoria}`;
        const prev = brandMap.get(key);
        brandMap.set(key, { categoria: p.categoria, count: (prev?.count || 0) + 1 });
      }

      const subNorm = normalizeSearchText(p.subcategoria);
      if (subNorm.includes(normalizedQuery) || queryTokens.some((t) => subNorm.includes(t))) {
        const key = `${p.subcategoria}__${p.categoria}`;
        const prev = subMap.get(key);
        subMap.set(key, { categoria: p.categoria, count: (prev?.count || 0) + 1 });
      }
    }

    scored.sort((a, b) => b.score - a.score);

    const quick: QuickSuggestion[] = [];
    for (const [key, val] of Array.from(brandMap.entries()).sort((a, b) => b[1].count - a[1].count).slice(0, 3)) {
      quick.push({
        kind: 'marca',
        label: key.split('__')[0],
        categoria: val.categoria,
        count: val.count
      });
    }
    for (const [key, val] of Array.from(subMap.entries()).sort((a, b) => b[1].count - a[1].count).slice(0, 2)) {
      quick.push({
        kind: 'subcategoria',
        label: key.split('__')[0],
        categoria: val.categoria,
        count: val.count
      });
    }

    return {
      quick,
      items: scored.slice(0, 6).map((s) => s.product),
      totalGlobal: scored.length
    };
  }, [products, normalizedQuery, queryTokens]);

  const categoryCounts = useMemo(() => {
    const map: Record<string, number> = {};
    for (const cat of MAIN_CATEGORIES) {
      map[cat] = 0;
    }
    for (const p of products) {
      if (matchesSearchTokens(p, queryTokens)) {
        map[p.categoria] = (map[p.categoria] || 0) + 1;
      }
    }
    return map;
  }, [products, queryTokens]);

  const scopedByCategory = useMemo(() => {
    return products.filter((p) => p.categoria === filters.categoria);
  }, [products, filters.categoria]);

  const subcategories = useMemo(() => {
    const set = new Set<string>();
    scopedByCategory.forEach((p) => {
      if (p.subcategoria) set.add(p.subcategoria);
    });
    return ['Todas', ...Array.from(set).sort()];
  }, [scopedByCategory]);

  const brands = useMemo(() => {
    const set = new Set<string>();
    scopedByCategory.forEach((p) => {
      if (p.marca) set.add(p.marca);
    });
    return ['Todas', ...Array.from(set).sort()];
  }, [scopedByCategory]);

  const colors = useMemo(() => {
    const set = new Set<string>();
    scopedByCategory.forEach((p) => {
      const acc = getProductAccent(p);
      if (acc.colorKey !== 'Estandar') set.add(acc.colorKey);
    });
    return ['Todos', ...Array.from(set).sort()];
  }, [scopedByCategory]);

  const filteredProducts = useMemo(() => {
    return products.filter((p) => {
      if (p.categoria !== filters.categoria) return false;
      if (filters.subcategoria !== 'Todas' && p.subcategoria !== filters.subcategoria) return false;
      if (filters.marca !== 'Todas' && p.marca !== filters.marca) return false;
      if (filters.color !== 'Todos' && getProductAccent(p).colorKey !== filters.color) return false;
      if (!matchesSearchTokens(p, queryTokens)) return false;
      return true;
    });
  }, [products, filters, queryTokens]);

  const totalPages = Math.max(1, Math.ceil(filteredProducts.length / ITEMS_PER_PAGE));
  const safePage = Math.min(Math.max(1, filters.pagina), totalPages);
  const startIndex = (safePage - 1) * ITEMS_PER_PAGE;
  const endIndex = Math.min(startIndex + ITEMS_PER_PAGE, filteredProducts.length);
  const pageProducts = filteredProducts.slice(startIndex, endIndex);

  const activeSecondaryCount =
    (filters.subcategoria !== 'Todas' ? 1 : 0) +
    (filters.marca !== 'Todas' ? 1 : 0) +
    (filters.color !== 'Todos' ? 1 : 0);

  const hasResettableFilter = activeSecondaryCount > 0 || queryTokens.length > 0;

  const handleResetFilters = () => {
    setDropdownOpen(false);
    updateFilters(
      {
        subcategoria: 'Todas',
        marca: 'Todas',
        color: 'Todos',
        busqueda: '',
        pagina: 1
      },
      true
    );
  };

  const applyQuickSuggestion = (sug: QuickSuggestion) => {
    setDropdownOpen(false);
    setActiveSuggestionIdx(-1);
    if (sug.kind === 'marca') {
      updateFilters(
        {
          categoria: sug.categoria,
          marca: sug.label,
          subcategoria: 'Todas',
          color: 'Todos',
          busqueda: '',
          pagina: 1
        },
        false
      );
    } else {
      updateFilters(
        {
          categoria: sug.categoria,
          subcategoria: sug.label,
          marca: 'Todas',
          color: 'Todos',
          busqueda: '',
          pagina: 1
        },
        false
      );
    }
  };

  const handleSearchKeyDown = (e: KeyboardEvent<HTMLInputElement>) => {
    const totalOptions = searchRecommendations.quick.length + searchRecommendations.items.length;
    if (e.key === 'Escape') {
      setDropdownOpen(false);
      setActiveSuggestionIdx(-1);
      return;
    }
    if (!dropdownOpen || totalOptions === 0) {
      if (e.key === 'Enter') {
        setDropdownOpen(false);
      }
      return;
    }
    if (e.key === 'ArrowDown') {
      e.preventDefault();
      setActiveSuggestionIdx((prev) => (prev + 1) % totalOptions);
    } else if (e.key === 'ArrowUp') {
      e.preventDefault();
      setActiveSuggestionIdx((prev) => (prev <= 0 ? totalOptions - 1 : prev - 1));
    } else if (e.key === 'Enter') {
      e.preventDefault();
      if (activeSuggestionIdx >= 0 && activeSuggestionIdx < searchRecommendations.quick.length) {
        applyQuickSuggestion(searchRecommendations.quick[activeSuggestionIdx]);
      } else if (activeSuggestionIdx >= searchRecommendations.quick.length) {
        const productIdx = activeSuggestionIdx - searchRecommendations.quick.length;
        const chosen = searchRecommendations.items[productIdx];
        if (chosen) {
          saveFilters({ ...filters, pagina: safePage }, false);
          window.location.href = withBase(base, `producto/${chosen.slug}/`);
        }
      } else {
        setDropdownOpen(false);
      }
    }
  };

  const currentHeading = (CATEGORY_LABELS[filters.categoria] || filters.categoria).toUpperCase();
  const currentDescription = CATEGORY_DESCRIPTIONS[filters.categoria] || '';

  const renderPagination = (position: 'top' | 'bottom') => {
    if (filteredProducts.length === 0) return null;
    const pages = getPageNumbers(safePage, totalPages);

    return (
      <div
        className={`flex flex-col sm:flex-row items-center justify-between gap-3 ${
          position === 'top'
            ? 'pb-4 mb-5 border-b border-slate-200'
            : 'pt-7 mt-8 border-t border-slate-200'
        }`}
      >
        <p className="text-sm text-slate-600">
          Mostrando{' '}
          <span className="font-bold text-[#072133]">
            {startIndex + 1}-{endIndex}
          </span>{' '}
          de <span className="font-bold text-[#072133]">{filteredProducts.length}</span> productos en{' '}
          <span className="font-bold text-[#072133]">{CATEGORY_LABELS[filters.categoria]}</span>
        </p>

        {totalPages > 1 && (
          <nav aria-label="Paginación del catálogo" className="flex flex-wrap items-center justify-center gap-1.5">
            <button
              type="button"
              disabled={safePage <= 1}
              onClick={() => updateFilters({ pagina: safePage - 1 }, true)}
              className="inline-flex items-center gap-1 rounded-full border border-slate-200 bg-white px-3.5 py-2 text-sm font-semibold text-[#072133] hover:border-[#00A8C6] hover:text-[#0089A3] disabled:opacity-40 disabled:pointer-events-none transition cursor-pointer"
            >
              <ChevronLeft className="w-4 h-4" />
              <span>Anterior</span>
            </button>

            {pages.map((entry, idx) =>
              entry === 'ellipsis' ? (
                <span key={`e-${idx}`} className="px-1.5 text-slate-400 text-sm select-none">
                  ...
                </span>
              ) : (
                <button
                  key={entry}
                  type="button"
                  onClick={() => updateFilters({ pagina: entry }, true)}
                  aria-current={entry === safePage ? 'page' : undefined}
                  className={`min-w-10 h-10 px-3 rounded-full text-sm font-bold transition cursor-pointer ${
                    entry === safePage
                      ? 'bg-[#072133] text-white shadow-sm'
                      : 'bg-white border border-slate-200 text-[#072133] hover:border-[#00B87C] hover:text-[#00B87C]'
                  }`}
                >
                  {entry}
                </button>
              )
            )}

            <button
              type="button"
              disabled={safePage >= totalPages}
              onClick={() => updateFilters({ pagina: safePage + 1 }, true)}
              className="inline-flex items-center gap-1 rounded-full border border-slate-200 bg-white px-3.5 py-2 text-sm font-semibold text-[#072133] hover:border-[#00A8C6] hover:text-[#0089A3] disabled:opacity-40 disabled:pointer-events-none transition cursor-pointer"
            >
              <span>Siguiente</span>
              <ChevronRight className="w-4 h-4" />
            </button>
          </nav>
        )}
      </div>
    );
  };

  return (
    <section id="catalogo" ref={catalogTopRef} className="scroll-mt-[76px] py-7 sm:py-10 bg-white">
      <div className="max-w-[1400px] mx-auto px-5 sm:px-8 lg:px-12">
        <div className="flex flex-col md:flex-row md:items-end justify-between gap-3 mb-5">
          <div>
            <h1 className="text-2xl sm:text-3xl lg:text-4xl font-extrabold text-[#072133] tracking-tight leading-tight">
              {currentHeading}
            </h1>
            <p className="mt-1 text-sm sm:text-base text-slate-600">
              {currentDescription}
            </p>
          </div>

          {hasResettableFilter && (
            <button
              type="button"
              onClick={handleResetFilters}
              className="self-start md:self-end inline-flex items-center gap-2 rounded-full border border-slate-300 bg-white hover:border-[#072133] hover:bg-[#072133] hover:text-white px-4 py-2 text-sm font-bold text-[#072133] transition cursor-pointer shrink-0"
            >
              <RotateCcw className="w-4 h-4" />
              Quitar filtros
            </button>
          )}
        </div>

        <div className="flex flex-wrap items-center gap-2.5 mb-4">
          <div className="flex flex-wrap items-center gap-2" role="tablist" aria-label="Categorías principales">
            {MAIN_CATEGORIES.map((cat) => {
              const isActive = filters.categoria === cat;
              return (
                <button
                  key={cat}
                  type="button"
                  role="tab"
                  aria-selected={isActive}
                  onClick={() =>
                    updateFilters({
                      categoria: cat,
                      subcategoria: 'Todas',
                      marca: 'Todas',
                      color: 'Todos',
                      pagina: 1
                    })
                  }
                  className={`inline-flex items-center gap-1.5 rounded-full px-3.5 sm:px-4 py-2.5 text-xs sm:text-sm font-bold border transition cursor-pointer ${
                    isActive
                      ? 'bg-[#00B87C] text-white border-[#00B87C] shadow-md shadow-emerald-600/20'
                      : 'bg-logo-surface text-[#072133] border-[#072133]/12 hover:border-[#00A8C6] hover:bg-cyan-50/70 hover:text-[#0089A3]'
                  }`}
                >
                  <CategoryIcon category={cat} />
                  <span>{CATEGORY_LABELS[cat]}</span>
                  <span
                    className={`inline-flex items-center justify-center rounded-full px-2 py-0.5 text-[11px] font-extrabold ${
                      isActive ? 'bg-white/25 text-white' : 'bg-white text-slate-600 border border-slate-200/80'
                    }`}
                  >
                    {categoryCounts[cat] || 0}
                  </span>
                </button>
              );
            })}
          </div>

          <div ref={searchBoxRef} className="relative flex-1 min-w-[260px]">
            <Search className="w-4 h-4 text-[#00A8C6] absolute left-4 top-1/2 -translate-y-1/2 pointer-events-none" />
            <input
              type="text"
              value={filters.busqueda}
              onFocus={() => setDropdownOpen(true)}
              onChange={(e) => {
                setDropdownOpen(true);
                setActiveSuggestionIdx(-1);
                updateFilters({ busqueda: e.target.value, pagina: 1 });
              }}
              onKeyDown={handleSearchKeyDown}
              placeholder="Buscar ej. 85A, tijera, Boreal, HP..."
              aria-label="Buscador inteligente de productos"
              aria-expanded={dropdownOpen && normalizedQuery.length > 0}
              className="w-full rounded-full border-2 border-[#072133]/15 bg-white pl-10 pr-10 py-2.5 text-sm font-medium text-[#072133] placeholder:text-slate-400 focus:border-[#00B87C] focus:outline-none focus:ring-4 focus:ring-[#00B87C]/15 transition"
            />
            {filters.busqueda && (
              <button
                type="button"
                onClick={() => {
                  setDropdownOpen(false);
                  setActiveSuggestionIdx(-1);
                  updateFilters({ busqueda: '', pagina: 1 });
                }}
                aria-label="Limpiar búsqueda"
                className="absolute right-3 top-1/2 -translate-y-1/2 p-1 rounded-full text-slate-400 hover:text-[#072133] hover:bg-slate-100 cursor-pointer"
              >
                <X className="w-4 h-4" />
              </button>
            )}

            {dropdownOpen && normalizedQuery.length > 0 && (
              <div className="absolute right-0 left-0 top-full mt-2 z-50 bg-white rounded-3xl border border-slate-200 shadow-2xl shadow-[#072133]/15 overflow-hidden">
                {searchRecommendations.quick.length === 0 && searchRecommendations.items.length === 0 ? (
                  <div className="p-5 text-center text-sm text-slate-500">
                    No hay sugerencias para <strong className="text-[#072133]">"{filters.busqueda}"</strong>. Prueba con un código SKU o marca.
                  </div>
                ) : (
                  <div className="max-h-[440px] overflow-y-auto divide-y divide-slate-100">
                    {searchRecommendations.quick.length > 0 && (
                      <div className="p-2.5 bg-logo-surface/70">
                        <p className="px-3 py-1 text-[11px] font-extrabold uppercase tracking-wider text-slate-500">
                          Sugerencias rápidas
                        </p>
                        {searchRecommendations.quick.map((sug, idx) => {
                          const isHighlighted = idx === activeSuggestionIdx;
                          return (
                            <button
                              key={`${sug.kind}-${sug.label}-${sug.categoria}`}
                              type="button"
                              onClick={() => applyQuickSuggestion(sug)}
                              className={`w-full flex items-center justify-between gap-2 rounded-2xl px-3 py-2 text-left text-sm transition cursor-pointer ${
                                isHighlighted ? 'bg-emerald-50 text-[#072133]' : 'hover:bg-white text-[#072133]'
                              }`}
                            >
                              <span className="flex items-center gap-2.5 min-w-0">
                                <Tag className="w-4 h-4 text-[#00A8C6] shrink-0" />
                                <span className="truncate font-bold">
                                  <HighlightMatch text={sug.label} query={filters.busqueda} />
                                </span>
                                <span className="text-xs text-slate-500 shrink-0">
                                  en {CATEGORY_LABELS[sug.categoria] || sug.categoria}
                                </span>
                              </span>
                              <span className="text-xs font-bold text-[#00B87C] shrink-0">
                                {sug.count}
                              </span>
                            </button>
                          );
                        })}
                      </div>
                    )}

                    {searchRecommendations.items.length > 0 && (
                      <div className="p-2.5">
                        <p className="px-3 py-1 text-[11px] font-extrabold uppercase tracking-wider text-slate-500">
                          Productos recomendados ({searchRecommendations.totalGlobal})
                        </p>
                        {searchRecommendations.items.map((prod, idx) => {
                          const optionIdx = searchRecommendations.quick.length + idx;
                          const isHighlighted = optionIdx === activeSuggestionIdx;
                          const thumb = prod.imagen ? withBase(base, prod.imagen) : '';
                          return (
                            <a
                              key={prod.slug}
                              href={withBase(base, `producto/${prod.slug}/`)}
                              onClick={() => {
                                saveFilters({ ...filters, pagina: safePage }, false);
                                setDropdownOpen(false);
                              }}
                              className={`flex items-center gap-3 rounded-2xl px-3 py-2.5 transition ${
                                isHighlighted ? 'bg-emerald-50' : 'hover:bg-logo-surface'
                              }`}
                            >
                              <div className="w-11 h-11 rounded-xl bg-white border border-slate-200 p-1 shrink-0 flex items-center justify-center">
                                {thumb ? (
                                  <img src={thumb} alt={prod.nombre} className="w-full h-full object-contain" />
                                ) : (
                                  <Package className="w-5 h-5 text-slate-300" />
                                )}
                              </div>
                              <div className="flex-1 min-w-0">
                                <p className="text-sm font-bold text-[#072133] truncate">
                                  <HighlightMatch text={prod.nombre} query={filters.busqueda} />
                                </p>
                                <div className="flex flex-wrap items-center gap-1.5 mt-0.5 text-[11px] text-slate-500">
                                  <span className="font-mono font-bold text-[#072133] bg-slate-100 rounded px-1.5 py-0.5">
                                    <HighlightMatch text={prod.sku} query={filters.busqueda} />
                                  </span>
                                  <span>{prod.marca}</span>
                                  <span>-</span>
                                  <span className="text-[#0089A3] font-semibold">
                                    {CATEGORY_LABELS[prod.categoria] || prod.categoria}
                                  </span>
                                </div>
                              </div>
                              <ArrowUpRight className="w-4 h-4 text-slate-400 shrink-0" />
                            </a>
                          );
                        })}
                      </div>
                    )}

                    <button
                      type="button"
                      onClick={() => setDropdownOpen(false)}
                      className="w-full py-3 px-4 text-center text-xs sm:text-sm font-bold text-[#0089A3] hover:bg-cyan-50/60 transition cursor-pointer"
                    >
                      Ver los {searchRecommendations.totalGlobal} resultados en el catálogo
                    </button>
                  </div>
                )}
              </div>
            )}
          </div>
        </div>

        <div className="bg-logo-surface rounded-2xl border border-[#072133]/10 p-3 mb-5">
          <div className="flex flex-col sm:flex-row items-stretch sm:items-center justify-between gap-2.5">
            <button
              type="button"
              onClick={() => setMobileFiltersOpen(!mobileFiltersOpen)}
              className="sm:hidden inline-flex items-center justify-center gap-2 rounded-full border border-[#072133]/15 bg-white px-4 py-2.5 text-sm font-bold text-[#072133] cursor-pointer"
            >
              <SlidersHorizontal className="w-4 h-4 text-[#00A8C6]" />
              <span>Filtros por tipo, marca y color</span>
              {activeSecondaryCount > 0 && (
                <span className="inline-flex items-center justify-center w-5 h-5 rounded-full bg-[#00B87C] text-white text-xs font-bold">
                  {activeSecondaryCount}
                </span>
              )}
            </button>

            <div className={`${mobileFiltersOpen ? 'grid' : 'hidden'} sm:grid grid-cols-1 sm:grid-cols-3 gap-2.5 flex-1 max-w-3xl`}>
              <select
                value={filters.subcategoria}
                onChange={(e) => updateFilters({ subcategoria: e.target.value, pagina: 1 })}
                aria-label="Filtrar por tipo o línea"
                className="rounded-full border border-[#072133]/15 bg-white px-4 py-2.5 text-sm font-semibold text-[#072133] focus:border-[#00A8C6] focus:outline-none cursor-pointer"
              >
                {subcategories.map((sub) => (
                  <option key={sub} value={sub}>
                    {sub === 'Todas' ? 'Tipo: Todos' : sub}
                  </option>
                ))}
              </select>

              <select
                value={filters.marca}
                onChange={(e) => updateFilters({ marca: e.target.value, pagina: 1 })}
                aria-label="Filtrar por marca"
                className="rounded-full border border-[#072133]/15 bg-white px-4 py-2.5 text-sm font-semibold text-[#072133] focus:border-[#00A8C6] focus:outline-none cursor-pointer"
              >
                {brands.map((brand) => (
                  <option key={brand} value={brand}>
                    {brand === 'Todas' ? 'Marca: Todas' : brand}
                  </option>
                ))}
              </select>

              <select
                value={filters.color}
                onChange={(e) => updateFilters({ color: e.target.value, pagina: 1 })}
                aria-label="Filtrar por color"
                className="rounded-full border border-[#072133]/15 bg-white px-4 py-2.5 text-sm font-semibold text-[#072133] focus:border-[#00A8C6] focus:outline-none cursor-pointer"
              >
                {colors.map((c) => (
                  <option key={c} value={c}>
                    {c === 'Todos' ? 'Color: Todos' : c}
                  </option>
                ))}
              </select>
            </div>

            <span className="hidden lg:inline-block text-xs font-semibold text-slate-600 pr-2">
              24 productos por página
            </span>
          </div>
        </div>

        {renderPagination('top')}

        {!hydrated ? (
          <div className="grid grid-cols-1 min-[420px]:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-5">
            {Array.from({ length: 8 }).map((_, i) => (
              <div key={i} className="bg-white rounded-3xl border border-slate-200 p-4 animate-pulse">
                <div className="aspect-[4/3] rounded-2xl bg-slate-100 mb-4" />
                <div className="h-5 bg-slate-100 rounded w-3/4 mb-2" />
                <div className="h-4 bg-slate-100 rounded w-full mb-4" />
                <div className="h-11 bg-slate-100 rounded-full w-full" />
              </div>
            ))}
          </div>
        ) : pageProducts.length === 0 ? (
          <div className="bg-logo-surface rounded-3xl border border-[#072133]/10 p-10 text-center max-w-xl mx-auto my-8">
            <Package className="w-12 h-12 text-slate-300 mx-auto mb-3" />
            <h2 className="text-lg font-extrabold text-[#072133]">No encontramos coincidencias</h2>
            <p className="mt-1.5 text-sm text-slate-600">
              Prueba con otro término, selecciona otra línea arriba o limpia los filtros activos.
            </p>
            <button
              type="button"
              onClick={handleResetFilters}
              className="mt-5 inline-flex items-center gap-2 rounded-full bg-[#00B87C] hover:bg-[#009E69] text-white font-bold px-6 py-3 text-sm transition cursor-pointer"
            >
              <RotateCcw className="w-4 h-4" />
              Limpiar filtros
            </button>
          </div>
        ) : (
          <div className="grid grid-cols-1 min-[420px]:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-4 sm:gap-5">
            {pageProducts.map((product) => {
              const accent = getProductAccent(product);
              const imgSrc = product.imagen ? withBase(base, product.imagen) : '';
              const detailHref = withBase(base, `producto/${product.slug}/`);

              return (
                <article
                  key={product.slug}
                  style={{ borderTopWidth: '4px', borderTopColor: accent.borderHex }}
                  className="group bg-white rounded-3xl border border-slate-200/90 shadow-xs hover:shadow-xl hover:shadow-[#072133]/[0.06] hover:border-slate-300 transition flex flex-col overflow-hidden"
                >
                  <a
                    href={detailHref}
                    onClick={() => saveFilters({ ...filters, pagina: safePage }, false)}
                    className="block aspect-[4/3] w-full bg-white p-4 sm:p-5 border-b border-slate-100"
                  >
                    <ProductImage
                      src={imgSrc}
                      alt={`${product.nombre} ${product.marca}`}
                      brand={product.marca}
                      sku={product.sku}
                    />
                  </a>

                  <div className="p-4 sm:p-5 flex flex-col flex-1">
                    <a
                      href={detailHref}
                      onClick={() => saveFilters({ ...filters, pagina: safePage }, false)}
                      className="text-sm sm:text-base font-extrabold text-[#072133] hover:text-[#0089A3] leading-snug line-clamp-2 transition"
                    >
                      {product.nombre}
                    </a>

                    <p className="mt-1.5 text-xs sm:text-sm text-slate-600 leading-relaxed line-clamp-2">
                      {getShortDescription(product)}
                    </p>

                    <div className="mt-3 pt-3 border-t border-slate-100 flex flex-wrap items-center gap-1.5 text-[11px] sm:text-xs">
                      <span className="inline-flex items-center gap-1.5 rounded-full bg-slate-100 px-2.5 py-1 font-semibold text-[#072133]">
                        <span
                          className="w-2.5 h-2.5 rounded-full border border-slate-300/70 shrink-0"
                          style={{ backgroundColor: accent.dotHex }}
                        />
                        {accent.colorLabel}
                      </span>
                      <span className="rounded-full bg-slate-100 px-2.5 py-1 font-semibold text-slate-700">
                        {product.marca}
                      </span>
                      <span className="rounded-full bg-cyan-50 px-2.5 py-1 font-semibold text-[#0089A3]">
                        {product.subcategoria}
                      </span>
                    </div>

                    <div className="mt-auto pt-4">
                      <a
                        href={detailHref}
                        onClick={() => saveFilters({ ...filters, pagina: safePage }, false)}
                        className="w-full min-h-11 inline-flex items-center justify-center rounded-full bg-[#072133] hover:bg-[#00B87C] text-white text-xs sm:text-sm font-bold px-4 py-2.5 transition"
                      >
                        Consultar este producto
                      </a>
                    </div>
                  </div>
                </article>
              );
            })}
          </div>
        )}

        {renderPagination('bottom')}
      </div>
    </section>
  );
}
""",
    "src/components/ProductDetailClient.tsx": r"""import { useState } from 'react';
import {
  ArrowLeft,
  CheckCircle2,
  ChevronLeft,
  ChevronRight,
  ClipboardPlus,
  LayoutGrid,
  Maximize2,
  MessageCircle,
  Minus,
  Package,
  Plus,
  X
} from 'lucide-react';
import {
  addToQuote,
  buildSingleProductWhatsAppUrl,
  type CatalogProduct,
  CATEGORY_LABELS,
  DEFAULT_FILTERS,
  getProductAccent,
  getShortDescription,
  saveFilters,
  withBase
} from '../lib/store';

interface Props {
  product: CatalogProduct;
  prevProduct: CatalogProduct | null;
  nextProduct: CatalogProduct | null;
  relatedProducts: CatalogProduct[];
  base: string;
}

export default function ProductDetailClient({
  product,
  prevProduct,
  nextProduct,
  relatedProducts,
  base
}: Props) {
  const [qty, setQty] = useState(1);
  const [added, setAdded] = useState(false);
  const [imgFailed, setImgFailed] = useState(false);
  const [lightboxOpen, setLightboxOpen] = useState(false);

  const accent = getProductAccent(product);
  const imgSrc = product.imagen ? withBase(base, product.imagen) : '';
  const catLabel = CATEGORY_LABELS[product.categoria] || product.categoria;

  const handleAdd = () => {
    addToQuote(product, qty);
    setAdded(true);
  };

  const handleCategoryClick = (categoria: string, subcategoria = 'Todas') => {
    saveFilters(
      {
        ...DEFAULT_FILTERS,
        categoria,
        subcategoria,
        pagina: 1
      },
      true
    );
  };

  return (
    <div className="max-w-[1400px] mx-auto px-5 sm:px-8 lg:px-12 py-10 sm:py-14">
      <div className="flex flex-wrap items-center justify-between gap-4 pb-6 mb-10 border-b border-slate-200">
        <nav aria-label="Ruta de navegación" className="flex flex-wrap items-center gap-2 text-sm text-slate-500">
          <a href={withBase(base, '')} className="hover:text-[#072133] font-medium">
            Inicio
          </a>
          <span>/</span>
          <a
            href={withBase(base, 'catalogo/')}
            onClick={() => handleCategoryClick(product.categoria)}
            className="hover:text-[#072133] font-medium"
          >
            {catLabel}
          </a>
          <span>/</span>
          <a
            href={withBase(base, 'catalogo/')}
            onClick={() => handleCategoryClick(product.categoria, product.subcategoria)}
            className="hover:text-[#072133] font-medium"
          >
            {product.subcategoria}
          </a>
          <span>/</span>
          <span className="text-[#072133] font-bold line-clamp-1">{product.nombre}</span>
        </nav>

        <div className="flex items-center gap-2.5">
          {prevProduct && (
            <a
              href={withBase(base, `producto/${prevProduct.slug}/`)}
              title={prevProduct.nombre}
              className="inline-flex items-center justify-center w-11 h-11 rounded-full border border-slate-200 text-[#072133] hover:border-[#00A8C6] hover:text-[#00A8C6] transition"
            >
              <ChevronLeft className="w-5 h-5" />
            </a>
          )}
          <a
            href={withBase(base, 'catalogo/')}
            title="Volver al catálogo con tus filtros guardados"
            className="inline-flex items-center justify-center w-11 h-11 rounded-full border border-slate-200 text-[#072133] hover:border-[#00B87C] hover:text-[#00B87C] transition"
          >
            <LayoutGrid className="w-5 h-5" />
          </a>
          {nextProduct && (
            <a
              href={withBase(base, `producto/${nextProduct.slug}/`)}
              title={nextProduct.nombre}
              className="inline-flex items-center justify-center w-11 h-11 rounded-full border border-slate-200 text-[#072133] hover:border-[#00A8C6] hover:text-[#00A8C6] transition"
            >
              <ChevronRight className="w-5 h-5" />
            </a>
          )}
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-10 lg:gap-14 items-start">
        <div className="lg:col-span-6">
          <div
            style={{ borderTopWidth: '5px', borderTopColor: accent.borderHex }}
            className="relative aspect-square w-full bg-logo-surface rounded-[2rem] border border-slate-200 p-8 sm:p-12 flex items-center justify-center shadow-xs"
          >
            {!imgSrc || imgFailed ? (
              <div className="flex flex-col items-center justify-center text-center p-6">
                <Package className="w-16 h-16 text-slate-300 mb-3" />
                <span className="text-lg font-bold text-[#072133] uppercase">{product.marca}</span>
                <span className="text-sm font-mono text-slate-500 mt-1">{product.sku}</span>
              </div>
            ) : (
              <>
                <img
                  src={imgSrc}
                  alt={`${product.nombre} ${product.marca}`}
                  onError={() => setImgFailed(true)}
                  className="w-full h-full object-contain"
                />
                <button
                  type="button"
                  onClick={() => setLightboxOpen(true)}
                  aria-label="Ampliar imagen del producto"
                  className="absolute bottom-5 left-5 inline-flex items-center justify-center w-12 h-12 rounded-full bg-white border border-slate-200 text-[#072133] hover:border-[#00A8C6] hover:text-[#00A8C6] shadow-md transition cursor-pointer"
                >
                  <Maximize2 className="w-5 h-5" />
                </button>
              </>
            )}
          </div>
        </div>

        <div className="lg:col-span-6">
          <div className="flex flex-wrap items-center gap-2.5 mb-5">
            <span className="rounded-full bg-[#072133] text-white px-4 py-1.5 text-xs font-bold uppercase tracking-wide">
              {product.marca}
            </span>
            <span className="rounded-full bg-emerald-50 border border-emerald-200 text-emerald-800 px-4 py-1.5 text-xs font-bold">
              {product.condicion}
            </span>
            <span className="inline-flex items-center gap-2 rounded-full bg-slate-100 text-[#072133] px-4 py-1.5 text-xs font-bold">
              <span
                className="w-2.5 h-2.5 rounded-full border border-slate-300"
                style={{ backgroundColor: accent.dotHex }}
              />
              {accent.colorLabel}
            </span>
          </div>

          <h1 className="text-3xl sm:text-4xl lg:text-[42px] font-extrabold text-[#072133] tracking-tight leading-[1.14]">
            {product.nombre}
          </h1>

          <p className="mt-5 text-base sm:text-lg text-slate-600 leading-relaxed">
            {product.descripcion}
          </p>

          <div className="mt-7 space-y-3 text-sm sm:text-base text-slate-700">
            <div className="flex items-center gap-3">
              <CheckCircle2 className="w-5 h-5 text-[#00B87C] shrink-0" />
              <span>Disponible para cotización corporativa, hospitalaria e institucional</span>
            </div>
            <div className="flex items-center gap-3">
              <CheckCircle2 className="w-5 h-5 text-[#00B87C] shrink-0" />
              <span>Todos los productos incluyen facturación legal con IVA</span>
            </div>
            <div className="flex items-center gap-3">
              <CheckCircle2 className="w-5 h-5 text-[#00B87C] shrink-0" />
              <span>Entregas en La Paz y envíos coordinados a toda Bolivia</span>
            </div>
          </div>

          <div className="mt-8 p-6 sm:p-7 bg-logo-surface rounded-3xl border border-[#072133]/10">
            <label htmlFor="cantidad-producto" className="block text-xs font-bold uppercase tracking-wider text-slate-500 mb-3.5">
              Cantidad estimada para cotizar
            </label>

            <div className="flex flex-wrap items-center gap-3.5">
              <div className="inline-flex items-center rounded-full bg-white border border-slate-300 p-1">
                <button
                  type="button"
                  onClick={() => setQty((q) => Math.max(1, q - 1))}
                  aria-label="Disminuir cantidad"
                  className="w-11 h-11 rounded-full inline-flex items-center justify-center text-[#072133] hover:bg-slate-100 transition cursor-pointer"
                >
                  <Minus className="w-4 h-4" />
                </button>
                <input
                  id="cantidad-producto"
                  type="number"
                  min={1}
                  max={9999}
                  value={qty}
                  onChange={(e) => setQty(Math.max(1, Math.min(9999, parseInt(e.target.value, 10) || 1)))}
                  className="w-16 text-center text-lg font-extrabold text-[#072133] focus:outline-none"
                />
                <button
                  type="button"
                  onClick={() => setQty((q) => Math.min(9999, q + 1))}
                  aria-label="Aumentar cantidad"
                  className="w-11 h-11 rounded-full inline-flex items-center justify-center text-[#072133] hover:bg-slate-100 transition cursor-pointer"
                >
                  <Plus className="w-4 h-4" />
                </button>
              </div>

              <div className="flex items-center gap-2">
                {[5, 10, 25].map((inc) => (
                  <button
                    key={inc}
                    type="button"
                    onClick={() => setQty((q) => Math.min(9999, q + inc))}
                    className="rounded-full bg-white border border-slate-200 hover:border-[#00A8C6] hover:text-[#0089A3] px-4 py-2.5 text-sm font-bold text-[#072133] transition cursor-pointer"
                  >
                    +{inc}
                  </button>
                ))}
              </div>
            </div>

            <div className="mt-6 flex flex-col sm:flex-row gap-3.5">
              <button
                type="button"
                onClick={handleAdd}
                className="flex-1 min-h-13 inline-flex items-center justify-center gap-2.5 rounded-full bg-[#00B87C] hover:bg-[#009E69] text-white font-bold text-base px-7 py-3.5 shadow-md shadow-emerald-600/20 transition cursor-pointer"
              >
                <ClipboardPlus className="w-5 h-5" />
                <span>Agregar a mi consulta</span>
              </button>

              <a
                href={buildSingleProductWhatsAppUrl(product, qty)}
                target="_blank"
                rel="noopener noreferrer"
                className="min-h-13 inline-flex items-center justify-center gap-2.5 rounded-full border-2 border-[#072133] bg-white hover:bg-[#072133] text-[#072133] hover:text-white font-bold text-base px-7 py-3.5 transition"
              >
                <MessageCircle className="w-5 h-5" />
                <span>Pedir información</span>
              </a>
            </div>

            {added && (
              <div className="mt-5 p-5 rounded-2xl bg-emerald-50 border border-emerald-200">
                <p className="text-sm sm:text-base font-bold text-emerald-950">
                  Agregado a tu lista de consulta ({qty} {qty === 1 ? 'unidad' : 'unidades'}).
                </p>
                <p className="text-sm text-emerald-800 mt-1">
                  Puedes seguir agregando productos conservando tu búsqueda anterior o enviar tu solicitud ahora.
                </p>
                <div className="mt-4 flex flex-wrap gap-3">
                  <a
                    href={withBase(base, 'catalogo/')}
                    className="inline-flex items-center gap-2 rounded-full bg-white border border-emerald-300 hover:border-[#072133] text-[#072133] font-bold text-sm px-5 py-2.5 transition"
                  >
                    <ArrowLeft className="w-4 h-4" />
                    Seguir consultando productos
                  </a>
                  <a
                    href={withBase(base, 'cotizacion/')}
                    className="inline-flex items-center gap-2 rounded-full bg-[#072133] hover:bg-[#00B87C] text-white font-bold text-sm px-5 py-2.5 transition"
                  >
                    Finalizar y enviar por WhatsApp
                  </a>
                </div>
              </div>
            )}
          </div>

          <div className="mt-7 pt-6 border-t border-slate-200 flex flex-wrap gap-x-8 gap-y-2.5 text-sm sm:text-base text-slate-600">
            <div>
              <span className="font-bold text-[#072133]">SKU:</span>{' '}
              <span className="font-mono text-slate-700">{product.sku}</span>
            </div>
            <div>
              <span className="font-bold text-[#072133]">Categoría:</span> {catLabel}
            </div>
            <div>
              <span className="font-bold text-[#072133]">Línea:</span> {product.subcategoria}
            </div>
          </div>

          <div className="mt-6">
            <a
              href={withBase(base, 'catalogo/')}
              className="inline-flex items-center gap-2 text-sm sm:text-base font-bold text-[#0089A3] hover:text-[#072133] transition"
            >
              <ArrowLeft className="w-4 h-4" />
              Volver al catálogo conservando mi búsqueda
            </a>
          </div>
        </div>
      </div>

      <section className="mt-16 pt-12 border-t border-slate-200">
        <h2 className="text-2xl sm:text-3xl font-extrabold text-[#072133] mb-6">
          Especificaciones y detalles del producto
        </h2>
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4 sm:gap-5">
          {product.especificaciones.map((spec) => (
            <div
              key={spec.clave}
              className="rounded-2xl bg-logo-surface border border-[#072133]/10 p-5"
            >
              <span className="block text-xs font-bold uppercase tracking-wider text-slate-500">
                {spec.clave}
              </span>
              <span className="mt-1.5 block text-base font-bold text-[#072133]">
                {spec.valor}
              </span>
            </div>
          ))}
        </div>
      </section>

      {relatedProducts.length > 0 && (
        <section className="mt-16 pt-12 border-t border-slate-200">
          <div className="flex items-center justify-between gap-4 mb-7">
            <h2 className="text-2xl sm:text-3xl font-extrabold text-[#072133]">
              Productos relacionados
            </h2>
            <a
              href={withBase(base, 'catalogo/')}
              onClick={() => handleCategoryClick(product.categoria)}
              className="text-sm sm:text-base font-bold text-[#0089A3] hover:text-[#072133]"
            >
              Ver toda la categoría
            </a>
          </div>

          <div className="grid grid-cols-1 min-[420px]:grid-cols-2 lg:grid-cols-4 gap-5 sm:gap-6">
            {relatedProducts.map((rel) => {
              const relAccent = getProductAccent(rel);
              const relImg = rel.imagen ? withBase(base, rel.imagen) : '';
              const relHref = withBase(base, `producto/${rel.slug}/`);
              return (
                <article
                  key={rel.slug}
                  style={{ borderTopWidth: '4px', borderTopColor: relAccent.borderHex }}
                  className="bg-white rounded-3xl border border-slate-200 shadow-xs hover:shadow-lg transition flex flex-col overflow-hidden"
                >
                  <a
                    href={relHref}
                    className="aspect-[4/3] bg-white p-5 flex items-center justify-center border-b border-slate-100"
                  >
                    {relImg ? (
                      <img
                        src={relImg}
                        alt={rel.nombre}
                        loading="lazy"
                        className="w-full h-full object-contain"
                      />
                    ) : (
                      <div className="text-center">
                        <Package className="w-9 h-9 text-slate-300 mx-auto mb-1" />
                        <span className="text-xs font-mono text-slate-500">{rel.sku}</span>
                      </div>
                    )}
                  </a>
                  <div className="p-5 flex flex-col flex-1">
                    <a
                      href={relHref}
                      className="text-base font-extrabold text-[#072133] hover:text-[#0089A3] line-clamp-2"
                    >
                      {rel.nombre}
                    </a>
                    <p className="mt-2 text-sm text-slate-600 line-clamp-2">
                      {getShortDescription(rel)}
                    </p>
                    <div className="mt-auto pt-5">
                      <a
                        href={relHref}
                        className="w-full min-h-11 inline-flex items-center justify-center rounded-full bg-[#072133] hover:bg-[#00B87C] text-white text-sm font-bold px-4 py-2.5 transition"
                      >
                        Consultar este producto
                      </a>
                    </div>
                  </div>
                </article>
              );
            })}
          </div>
        </section>
      )}

      {lightboxOpen && imgSrc && !imgFailed && (
        <div
          onClick={() => setLightboxOpen(false)}
          className="fixed inset-0 z-50 bg-[#072133]/85 backdrop-blur-xs flex items-center justify-center p-5"
        >
          <button
            type="button"
            onClick={() => setLightboxOpen(false)}
            aria-label="Cerrar vista ampliada"
            className="absolute top-6 right-6 w-12 h-12 rounded-full bg-white text-[#072133] inline-flex items-center justify-center shadow-lg cursor-pointer"
          >
            <X className="w-6 h-6" />
          </button>
          <div
            onClick={(e) => e.stopPropagation()}
            className="max-w-3xl w-full bg-white rounded-3xl p-6 sm:p-10 shadow-2xl"
          >
            <img src={imgSrc} alt={product.nombre} className="w-full max-h-[75vh] object-contain mx-auto" />
          </div>
        </div>
      )}
    </div>
  );
}
""",
    "src/components/QuotePageClient.tsx": r"""import { useEffect, useState } from 'react';
import {
  ArrowLeft,
  Check,
  ClipboardList,
  Copy,
  MessageCircle,
  Minus,
  Package,
  Plus,
  Trash2
} from 'lucide-react';
import {
  buildWhatsAppUrl,
  CATEGORY_LABELS,
  clearQuote,
  getQuote,
  type QuoteItem,
  removeFromQuote,
  subscribeQuote,
  updateQuoteQty,
  withBase
} from '../lib/store';

interface Props {
  base: string;
}

const CIUDADES = [
  'La Paz',
  'El Alto',
  'Santa Cruz',
  'Cochabamba',
  'Oruro',
  'Sucre',
  'Potosí',
  'Tarija',
  'Trinidad',
  'Cobija'
];

export default function QuotePageClient({ base }: Props) {
  const [items, setItems] = useState<QuoteItem[]>([]);
  const [nombre, setNombre] = useState('');
  const [empresa, setEmpresa] = useState('');
  const [ciudad, setCiudad] = useState('La Paz');
  const [notas, setNotas] = useState('');
  const [copied, setCopied] = useState(false);

  useEffect(() => {
    setItems(getQuote());
    return subscribeQuote((updated) => setItems(updated));
  }, []);

  const totalUnidades = items.reduce((acc, i) => acc + i.cantidad, 0);

  const handleCopy = async () => {
    const lines = [
      'CONSULTA DE COTIZACION - IMPORTADORA Y DISTRIBUIDORA GEMAPRIX',
      nombre ? `Solicitante: ${nombre}` : '',
      empresa ? `Empresa / Institucion: ${empresa}` : '',
      ciudad ? `Ciudad: ${ciudad}` : '',
      '',
      ...items.map((item, idx) => `${idx + 1}. [${item.sku}] ${item.nombre} (${item.marca}) - Cantidad: ${item.cantidad}`),
      '',
      `Total de referencias: ${items.length} | Total de unidades: ${totalUnidades}`,
      notas ? `Observaciones: ${notas}` : ''
    ].filter((line, i, arr) => line !== '' || (i > 0 && arr[i - 1] !== ''));

    try {
      await navigator.clipboard.writeText(lines.join('\n'));
      setCopied(true);
      setTimeout(() => setCopied(false), 2500);
    } catch {
      setCopied(false);
    }
  };

  if (items.length === 0) {
    return (
      <div className="max-w-3xl mx-auto px-5 sm:px-8 py-20 text-center">
        <div className="bg-logo-surface rounded-[2rem] border border-[#072133]/10 p-12">
          <ClipboardList className="w-14 h-14 text-slate-300 mx-auto mb-5" />
          <h1 className="text-2xl sm:text-3xl font-extrabold text-[#072133]">Tu lista de consulta está vacía</h1>
          <p className="mt-3 text-base text-slate-600">
            Explora nuestro catálogo de tóners, tintas, limpieza, papel, escritorio y computación para armar tu solicitud de cotización.
          </p>
          <a
            href={withBase(base, 'catalogo/')}
            className="mt-7 inline-flex items-center gap-2 rounded-full bg-[#00B87C] hover:bg-[#009E69] text-white font-bold text-base px-8 py-4 transition"
          >
            <ArrowLeft className="w-4 h-4" />
            Explorar el catálogo
          </a>
        </div>
      </div>
    );
  }

  const whatsappUrl = buildWhatsAppUrl(items, { nombre, empresa, ciudad, notas });

  return (
    <div className="max-w-[1400px] mx-auto px-5 sm:px-8 lg:px-12 py-12 sm:py-16">
      <div className="flex flex-wrap items-center justify-between gap-4 mb-10">
        <div>
          <span className="inline-block rounded-full bg-emerald-50 border border-emerald-200 px-4 py-1.5 text-xs font-bold uppercase tracking-wider text-emerald-800">
            Resumen de cotización
          </span>
          <h1 className="mt-2.5 text-3xl sm:text-4xl font-extrabold text-[#072133]">
            Tu lista de consulta ({items.length} {items.length === 1 ? 'producto' : 'productos'})
          </h1>
        </div>
        <div className="flex flex-wrap items-center gap-3">
          <a
            href={withBase(base, 'catalogo/')}
            className="inline-flex items-center gap-2 rounded-full border border-slate-300 bg-white hover:border-[#072133] px-5 py-3 text-sm font-bold text-[#072133] transition"
          >
            <ArrowLeft className="w-4 h-4" />
            Seguir consultando productos
          </a>
          <button
            type="button"
            onClick={() => clearQuote()}
            className="inline-flex items-center gap-2 rounded-full border border-rose-200 bg-rose-50 hover:bg-rose-100 px-5 py-3 text-sm font-bold text-rose-700 transition cursor-pointer"
          >
            <Trash2 className="w-4 h-4" />
            Vaciar lista
          </button>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-8 lg:gap-10 items-start">
        <div className="lg:col-span-7 space-y-4">
          {items.map((item) => {
            const imgSrc = item.imagen ? withBase(base, item.imagen) : '';
            return (
              <div
                key={item.slug}
                className="bg-white rounded-3xl border border-slate-200 p-5 flex flex-col sm:flex-row sm:items-center gap-5 shadow-xs"
              >
                <a
                  href={withBase(base, `producto/${item.slug}/`)}
                  className="w-24 h-24 rounded-2xl bg-logo-surface border border-[#072133]/8 p-2.5 shrink-0 flex items-center justify-center"
                >
                  {imgSrc ? (
                    <img src={imgSrc} alt={item.nombre} className="w-full h-full object-contain" />
                  ) : (
                    <Package className="w-8 h-8 text-slate-300" />
                  )}
                </a>

                <div className="flex-1 min-w-0">
                  <a
                    href={withBase(base, `producto/${item.slug}/`)}
                    className="text-base font-extrabold text-[#072133] hover:text-[#0089A3] line-clamp-2"
                  >
                    {item.nombre}
                  </a>
                  <div className="mt-1.5 flex flex-wrap items-center gap-2 text-xs sm:text-sm text-slate-500">
                    <span className="font-mono font-bold text-slate-700">{item.sku}</span>
                    <span>-</span>
                    <span>{item.marca}</span>
                    <span>-</span>
                    <span>{CATEGORY_LABELS[item.categoria] || item.categoria}</span>
                  </div>
                </div>

                <div className="flex items-center justify-between sm:justify-end gap-3 shrink-0">
                  <div className="inline-flex items-center rounded-full border border-slate-300 bg-logo-surface p-1">
                    <button
                      type="button"
                      onClick={() => updateQuoteQty(item.slug, item.cantidad - 1)}
                      aria-label="Restar unidad"
                      className="w-9 h-9 rounded-full inline-flex items-center justify-center text-[#072133] hover:bg-white cursor-pointer"
                    >
                      <Minus className="w-4 h-4" />
                    </button>
                    <input
                      type="number"
                      min={1}
                      max={9999}
                      value={item.cantidad}
                      onChange={(e) => updateQuoteQty(item.slug, parseInt(e.target.value, 10) || 1)}
                      className="w-14 text-center text-base font-extrabold text-[#072133] bg-transparent focus:outline-none"
                    />
                    <button
                      type="button"
                      onClick={() => updateQuoteQty(item.slug, item.cantidad + 1)}
                      aria-label="Sumar unidad"
                      className="w-9 h-9 rounded-full inline-flex items-center justify-center text-[#072133] hover:bg-white cursor-pointer"
                    >
                      <Plus className="w-4 h-4" />
                    </button>
                  </div>

                  <button
                    type="button"
                    onClick={() => removeFromQuote(item.slug)}
                    aria-label="Quitar producto"
                    className="w-10 h-10 rounded-full inline-flex items-center justify-center text-slate-400 hover:text-rose-600 hover:bg-rose-50 transition cursor-pointer"
                  >
                    <Trash2 className="w-5 h-5" />
                  </button>
                </div>
              </div>
            );
          })}
        </div>

        <aside className="lg:col-span-5 bg-logo-surface rounded-[2rem] border border-[#072133]/10 p-7 sm:p-8">
          <h2 className="text-xl font-extrabold text-[#072133]">Datos para enviar tu cotización</h2>
          <p className="mt-1.5 text-sm text-slate-600">
            Completa tus datos opcionales y enviaremos el detalle ordenado directamente a nuestro WhatsApp de atención.
          </p>

          <div className="mt-6 space-y-4">
            <div>
              <label htmlFor="q-nombre" className="block text-xs font-bold uppercase tracking-wider text-slate-500 mb-1.5">
                Nombre de contacto
              </label>
              <input
                id="q-nombre"
                type="text"
                value={nombre}
                onChange={(e) => setNombre(e.target.value)}
                placeholder="Ej. Lic. Carlos Mendoza"
                className="w-full rounded-2xl border border-slate-200 bg-white px-4 py-3.5 text-sm sm:text-base text-[#072133] focus:border-[#00A8C6] focus:outline-none"
              />
            </div>

            <div>
              <label htmlFor="q-empresa" className="block text-xs font-bold uppercase tracking-wider text-slate-500 mb-1.5">
                Empresa, hospital o institución
              </label>
              <input
                id="q-empresa"
                type="text"
                value={empresa}
                onChange={(e) => setEmpresa(e.target.value)}
                placeholder="Ej. Ministerio / Clínica / Empresa"
                className="w-full rounded-2xl border border-slate-200 bg-white px-4 py-3.5 text-sm sm:text-base text-[#072133] focus:border-[#00A8C6] focus:outline-none"
              />
            </div>

            <div>
              <label htmlFor="q-ciudad" className="block text-xs font-bold uppercase tracking-wider text-slate-500 mb-1.5">
                Ciudad de entrega
              </label>
              <select
                id="q-ciudad"
                value={ciudad}
                onChange={(e) => setCiudad(e.target.value)}
                className="w-full rounded-2xl border border-slate-200 bg-white px-4 py-3.5 text-sm sm:text-base text-[#072133] focus:border-[#00A8C6] focus:outline-none"
              >
                {CIUDADES.map((c) => (
                  <option key={c} value={c}>
                    {c}
                  </option>
                ))}
              </select>
            </div>

            <div>
              <label htmlFor="q-notas" className="block text-xs font-bold uppercase tracking-wider text-slate-500 mb-1.5">
                Observaciones adicionales
              </label>
              <textarea
                id="q-notas"
                rows={3}
                value={notas}
                onChange={(e) => setNotas(e.target.value)}
                placeholder="Ej. Requerimos proforma con NIT o entrega urgente"
                className="w-full rounded-2xl border border-slate-200 bg-white px-4 py-3.5 text-sm sm:text-base text-[#072133] focus:border-[#00A8C6] focus:outline-none"
              />
            </div>
          </div>

          <div className="mt-6 pt-5 border-t border-slate-200 flex items-center justify-between text-base">
            <span className="text-slate-600">Total acumulado</span>
            <span className="font-extrabold text-[#072133]">
              {items.length} refs / {totalUnidades} unidades
            </span>
          </div>

          <div className="mt-6 space-y-3">
            <a
              href={whatsappUrl}
              target="_blank"
              rel="noopener noreferrer"
              className="w-full min-h-13 inline-flex items-center justify-center gap-2.5 rounded-full bg-[#00B87C] hover:bg-[#009E69] text-white font-bold text-base px-6 py-4 shadow-md shadow-emerald-600/20 transition"
            >
              <MessageCircle className="w-5 h-5" />
              <span>Enviar consulta por WhatsApp</span>
            </a>

            <button
              type="button"
              onClick={handleCopy}
              className="w-full min-h-12 inline-flex items-center justify-center gap-2 rounded-full border border-slate-300 bg-white hover:border-[#072133] text-[#072133] font-bold text-sm px-5 py-3 transition cursor-pointer"
            >
              {copied ? <Check className="w-4 h-4 text-[#00B87C]" /> : <Copy className="w-4 h-4" />}
              <span>{copied ? 'Detalle copiado al portapapeles' : 'Copiar resumen de consulta'}</span>
            </button>
          </div>
        </aside>
      </div>
    </div>
  );
}
""",
    "src/components/Footer.astro": r"""---
import { buildGeneralWhatsAppUrl, CATEGORY_LABELS, LOGO_ASSET, MAIN_CATEGORIES, SOCIAL_LINKS, withBase } from '../lib/store';

interface Props {
  base: string;
}

const { base } = Astro.props;
const whatsappDirect = buildGeneralWhatsAppUrl();
---

<footer class="bg-[#072133] text-slate-200">
  <div class="max-w-[1400px] mx-auto px-5 sm:px-8 lg:px-12 py-14 grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-10">
    <div>
      <div class="inline-flex items-center justify-center rounded-2xl bg-logo-surface px-4 py-3">
        <img
          src={withBase(base, LOGO_ASSET)}
          alt="Importadora y Distribuidora GEMAPRIX"
          class="h-16 w-auto object-contain"
        />
      </div>
      <p class="mt-4 text-sm text-slate-300 leading-relaxed">
        Importadora y Distribuidora GEMAPRIX: 1 año de trayectoria en La Paz abasteciendo a empresas nacionales e instituciones públicas como el Ministerio de la Presidencia, Órgano Electoral y Órgano Judicial.
      </p>
    </div>

    <div>
      <h2 class="text-sm font-extrabold uppercase tracking-wider text-white">Líneas del catálogo</h2>
      <ul class="mt-4 space-y-2.5 text-sm text-slate-300">
        {MAIN_CATEGORIES.map((cat) => (
          <li>
            <a
              href={withBase(base, `catalogo/?cat=${encodeURIComponent(cat)}`)}
              class="hover:text-[#00B87C] transition"
            >
              {CATEGORY_LABELS[cat]}
            </a>
          </li>
        ))}
      </ul>
    </div>

    <div>
      <h2 class="text-sm font-extrabold uppercase tracking-wider text-white">Navegación y contacto</h2>
      <ul class="mt-4 space-y-2.5 text-sm text-slate-300">
        <li><a href={withBase(base, 'nosotros/')} class="hover:text-[#00B87C] transition">Sobre GEMAPRIX</a></li>
        <li><a href={withBase(base, 'catalogo/')} class="hover:text-[#00B87C] transition">Catálogo completo</a></li>
        <li><a href={withBase(base, 'contacto/')} class="hover:text-[#00B87C] transition">Atención en La Paz y Bolivia</a></li>
        <li>Horario: Lun a Vie 8:30 - 18:30 | Sáb 9:00 - 13:00</li>
      </ul>
      <div class="mt-5 flex flex-wrap gap-2.5">
        <a
          href={whatsappDirect}
          target="_blank"
          rel="noopener noreferrer"
          class="inline-flex items-center justify-center rounded-full bg-[#00B87C] hover:bg-[#009E69] text-white text-sm font-bold px-5 py-2.5 transition"
        >
          Pedir información
        </a>
        <a
          href={withBase(base, 'cotizacion/')}
          class="inline-flex items-center justify-center rounded-full border border-slate-500 hover:border-white text-white text-sm font-bold px-5 py-2.5 transition"
        >
          Ver mi consulta
        </a>
      </div>
    </div>

    <div>
      <h2 class="text-sm font-extrabold uppercase tracking-wider text-white">Redes oficiales</h2>
      <p class="mt-4 text-sm text-slate-300 leading-relaxed">
        Canales oficiales de GEMAPRIX para novedades, promociones y atención corporativa.
      </p>
      <div class="mt-4 flex flex-wrap gap-2">
        {SOCIAL_LINKS.map((net) =>
          net.active && net.url ? (
            <a
              href={net.url}
              target="_blank"
              rel="noopener noreferrer"
              class="rounded-full border border-slate-500 hover:border-[#00B87C] hover:bg-[#00B87C] text-white text-xs font-bold px-4 py-2 transition"
            >
              {net.name}
            </a>
          ) : (
            <span class="rounded-full border border-white/15 bg-white/5 text-slate-300 text-xs font-semibold px-3.5 py-2">
              {net.name} (próximamente)
            </span>
          )
        )}
      </div>
    </div>
  </div>

  <div class="border-t border-white/10">
    <div class="max-w-[1400px] mx-auto px-5 sm:px-8 lg:px-12 py-5 flex flex-col sm:flex-row items-center justify-between gap-2 text-xs text-slate-400">
      <p>Importadora y Distribuidora GEMAPRIX (gemaprix) - Bolivia.</p>
      <p>Todos los productos cuentan con respaldo y facturación con IVA.</p>
    </div>
  </div>
</footer>
""",
    "src/pages/index.astro": r"""---
import BaseLayout from '../layouts/BaseLayout.astro';
import Navbar from '../components/Navbar';
import HeroCarousel from '../components/HeroCarousel';
import Footer from '../components/Footer.astro';
import FloatingWhatsApp from '../components/FloatingWhatsApp';
import catalogoData from '../data/catalogo.json';
import { type CatalogProduct } from '../lib/store';

const base = import.meta.env.BASE_URL;
const products = catalogoData as CatalogProduct[];
---

<BaseLayout
  title="Importadora y Distribuidora GEMAPRIX (gemaprix) | Suministros en La Paz, Bolivia"
  description="Importadora y Distribuidora GEMAPRIX (gemaprix): 1 año de trayectoria en La Paz proveyendo tóners, tintas, limpieza, papel, escritorio y computación a empresas nacionales e instituciones públicas."
  canonicalPath=""
>
  <Navbar client:load base={base} activePath="inicio" />

  <main>
    <HeroCarousel client:load base={base} totalProducts={products.length} />
  </main>

  <Footer base={base} />
  <FloatingWhatsApp client:load base={base} />
</BaseLayout>
""",
    "src/pages/nosotros.astro": r"""---
import BaseLayout from '../layouts/BaseLayout.astro';
import Navbar from '../components/Navbar';
import Footer from '../components/Footer.astro';
import FloatingWhatsApp from '../components/FloatingWhatsApp';
import { LOGO_ASSET, withBase } from '../lib/store';

const base = import.meta.env.BASE_URL;

const valores = [
  { titulo: 'Confianza', texto: 'Construimos relaciones comerciales transparentes y duraderas.' },
  { titulo: 'Calidad', texto: 'Seleccionamos productos que responden a las necesidades de nuestros clientes.' },
  { titulo: 'Compromiso', texto: 'Cumplimos con responsabilidad cada compromiso comercial.' },
  { titulo: 'Eficiencia', texto: 'Ofrecemos soluciones ágiles y oportunas de abastecimiento.' },
  { titulo: 'Orientación al cliente', texto: 'Trabajamos para satisfacer las expectativas de quienes confían en nosotros.' }
];

const entidades = [
  'Ministerio de la Presidencia',
  'Órgano Electoral',
  'Órgano Judicial',
  'Empresas Nacionales en La Paz',
  'Instituciones Públicas y Privadas'
];
---

<BaseLayout
  title="Nosotros | Importadora y Distribuidora GEMAPRIX Bolivia"
  description="Conoce quiénes somos en Importadora y Distribuidora GEMAPRIX: misión, visión, valores y 1 año de experiencia trabajando con empresas nacionales e instituciones públicas en La Paz."
  canonicalPath="nosotros/"
>
  <Navbar client:load base={base} activePath="nosotros" />

  <main class="bg-white">
    <section class="bg-logo-surface border-b border-[#072133]/10 py-12 sm:py-16">
      <div class="max-w-[1400px] mx-auto px-5 sm:px-8 lg:px-12 grid grid-cols-1 lg:grid-cols-12 gap-10 items-center">
        <div class="lg:col-span-8">
          <div class="flex items-center gap-3">
            <span class="w-8 h-1 rounded-full bg-[#00B87C]"></span>
            <span class="text-xs sm:text-sm font-extrabold uppercase tracking-wider text-[#0089A3]">
              Sobre GEMAPRIX
            </span>
          </div>
          <h1 class="mt-3 text-3xl sm:text-5xl font-extrabold text-[#072133] tracking-tight">
            ¿Quiénes Somos?
          </h1>
          <div class="mt-5 space-y-4 text-base sm:text-lg text-[#072133]/85 leading-relaxed">
            <p>
              En <strong>IMPORTADORA Y DISTRIBUIDORA GEMAPRIX</strong> somos una empresa boliviana dedicada a la comercialización y distribución de productos y suministros para oficinas, empresas e instituciones. Contamos con una amplia variedad de productos en las líneas de papelería, material de escritorio, artículos de oficina, productos de limpieza, material eléctrico y suministros en general.
            </p>
            <p>
              Trabajamos con una visión orientada a la calidad, la eficiencia y la satisfacción de nuestros clientes, ofreciendo soluciones de abastecimiento con precios competitivos, atención personalizada y cumplimiento oportuno. En GEMAPRIX creemos que un buen servicio comienza con la confianza y se fortalece con cada compromiso cumplido.
            </p>
          </div>
        </div>

        <div class="lg:col-span-4 flex flex-col items-center text-center">
          <img
            src={withBase(base, LOGO_ASSET)}
            alt="Importadora y Distribuidora GEMAPRIX"
            class="w-56 sm:w-64 h-auto object-contain"
          />
        </div>
      </div>
    </section>

    <section class="py-12 sm:py-16">
      <div class="max-w-[1400px] mx-auto px-5 sm:px-8 lg:px-12 space-y-12">
        <div class="grid grid-cols-1 md:grid-cols-2 gap-6 sm:gap-8">
          <article class="rounded-3xl bg-white border border-slate-200 border-t-4 border-t-[#00B87C] p-7 sm:p-9 shadow-xs">
            <h2 class="text-2xl font-extrabold text-[#072133]">Nuestra Misión</h2>
            <p class="mt-4 text-base text-slate-600 leading-relaxed">
              Brindar soluciones integrales de abastecimiento mediante la comercialización y distribución de productos de calidad, ofreciendo variedad, precios competitivos y un servicio eficiente que responda a las necesidades de nuestros clientes, contribuyendo al desarrollo y funcionamiento de empresas e instituciones.
            </p>
          </article>

          <article class="rounded-3xl bg-white border border-slate-200 border-t-4 border-t-[#00A8C6] p-7 sm:p-9 shadow-xs">
            <h2 class="text-2xl font-extrabold text-[#072133]">Nuestra Visión</h2>
            <p class="mt-4 text-base text-slate-600 leading-relaxed">
              Consolidarnos como una empresa referente a nivel nacional en la comercialización y distribución de suministros para oficinas e instituciones, reconocida por nuestra calidad, confiabilidad, capacidad de respuesta e innovación, construyendo relaciones comerciales duraderas basadas en la excelencia y la satisfacción de nuestros clientes.
            </p>
          </article>
        </div>

        <article class="rounded-3xl bg-logo-surface border border-[#072133]/10 p-7 sm:p-10">
          <span class="inline-block rounded-full bg-white border border-[#072133]/12 px-4 py-1 text-xs font-extrabold uppercase tracking-wider text-[#0089A3]">
            1 año de recorrido en La Paz
          </span>
          <h2 class="mt-3 text-2xl sm:text-3xl font-extrabold text-[#072133]">Nuestra Experiencia</h2>
          <div class="mt-4 space-y-4 text-base text-[#072133]/85 leading-relaxed max-w-4xl">
            <p>
              Contamos con 1 año de recorrido vendiendo con empresas nacionales en el área de La Paz y experiencia en la comercialización y provisión de bienes para instituciones públicas y empresas privadas, atendiendo diferentes requerimientos de abastecimiento. A través de nuestra participación en procesos de contratación y operaciones comerciales, hemos fortalecido nuestra capacidad de gestión, coordinación con proveedores, organización logística y cumplimiento de especificaciones técnicas y condiciones de entrega.
            </p>
            <p>
              Nuestra experiencia nos permite ofrecer soluciones oportunas, productos adecuados y un servicio responsable, respaldado por el compromiso de cumplir con las expectativas de nuestros clientes.
            </p>
          </div>

          <div class="mt-6 flex flex-wrap gap-2.5">
            {entidades.map((entidad) => (
              <span class="rounded-full bg-white border border-[#072133]/12 px-4 py-2 text-sm font-bold text-[#072133]">
                {entidad}
              </span>
            ))}
          </div>
        </article>

        <div>
          <h2 class="text-2xl sm:text-3xl font-extrabold text-[#072133] mb-6">Nuestros Valores</h2>
          <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-5">
            {valores.map((v) => (
              <div class="rounded-3xl bg-white border border-slate-200 p-6 shadow-xs">
                <h3 class="text-lg font-extrabold text-[#072133]">{v.titulo}</h3>
                <p class="mt-2 text-sm sm:text-base text-slate-600 leading-relaxed">{v.texto}</p>
              </div>
            ))}
          </div>
        </div>

        <div class="pt-4 flex flex-wrap gap-3">
          <a
            href={withBase(base, 'catalogo/')}
            class="inline-flex items-center justify-center rounded-full bg-[#00B87C] hover:bg-[#009E69] text-white font-bold text-sm sm:text-base px-7 py-3.5 transition"
          >
            Ver Catálogo de Productos
          </a>
          <a
            href={withBase(base, 'contacto/')}
            class="inline-flex items-center justify-center rounded-full border-2 border-[#072133] text-[#072133] hover:bg-[#072133] hover:text-white font-bold text-sm sm:text-base px-7 py-3.5 transition"
          >
            Contactar a GEMAPRIX
          </a>
        </div>
      </div>
    </section>
  </main>

  <Footer base={base} />
  <FloatingWhatsApp client:load base={base} />
</BaseLayout>
""",
    "src/pages/catalogo.astro": r"""---
import BaseLayout from '../layouts/BaseLayout.astro';
import Navbar from '../components/Navbar';
import CatalogBrowser from '../components/CatalogBrowser';
import Footer from '../components/Footer.astro';
import FloatingWhatsApp from '../components/FloatingWhatsApp';
import catalogoData from '../data/catalogo.json';
import { type CatalogProduct } from '../lib/store';

const base = import.meta.env.BASE_URL;
const products = catalogoData as CatalogProduct[];
---

<BaseLayout
  title="Catálogo de Productos | GEMAPRIX Bolivia"
  description="Explora el catálogo corporativo de GEMAPRIX: tóners, tintas, limpieza institucional, papel bond, material de escritorio y computación para cotizaciones en La Paz y toda Bolivia."
  canonicalPath="catalogo/"
>
  <Navbar client:load base={base} activePath="catalogo" />

  <main class="min-h-[70vh] bg-white">
    <CatalogBrowser client:load products={products} base={base} />
  </main>

  <Footer base={base} />
  <FloatingWhatsApp client:load base={base} />
</BaseLayout>
""",
    "src/pages/contacto.astro": r"""---
import BaseLayout from '../layouts/BaseLayout.astro';
import Navbar from '../components/Navbar';
import Footer from '../components/Footer.astro';
import FloatingWhatsApp from '../components/FloatingWhatsApp';
import { buildGeneralWhatsAppUrl, SOCIAL_LINKS, withBase } from '../lib/store';

const base = import.meta.env.BASE_URL;
const whatsappDirect = buildGeneralWhatsAppUrl();
---

<BaseLayout
  title="Contacto | Importadora y Distribuidora GEMAPRIX Bolivia"
  description="Contáctanos en La Paz para cotizaciones de tóners, tintas, limpieza institucional, papel, escritorio y material de computación con facturación e IVA incluido."
  canonicalPath="contacto/"
>
  <Navbar client:load base={base} activePath="contacto" />

  <main class="bg-white min-h-[70vh]">
    <section class="bg-logo-surface border-b border-[#072133]/10 py-12 sm:py-16">
      <div class="max-w-[1400px] mx-auto px-5 sm:px-8 lg:px-12">
        <div class="flex items-center gap-3">
          <span class="w-8 h-1 rounded-full bg-[#00B87C]"></span>
          <span class="text-xs sm:text-sm font-extrabold uppercase tracking-wider text-[#0089A3]">
            Atención directa
          </span>
        </div>
        <h1 class="mt-3 text-3xl sm:text-5xl font-extrabold text-[#072133] tracking-tight">
          Contacto y Cotizaciones
        </h1>
        <p class="mt-4 text-base sm:text-lg text-[#072133]/80 max-w-2xl">
          Atendemos pedidos corporativos, procesos de contratación e instituciones en La Paz y con envíos coordinados a toda Bolivia.
        </p>
      </div>
    </section>

    <section class="py-12 sm:py-16">
      <div class="max-w-[1400px] mx-auto px-5 sm:px-8 lg:px-12 grid grid-cols-1 lg:grid-cols-12 gap-8">
        <div class="lg:col-span-7 grid grid-cols-1 sm:grid-cols-2 gap-5">
          <div class="rounded-3xl bg-white border border-slate-200 p-6 sm:p-7 shadow-xs">
            <span class="text-xs font-extrabold uppercase tracking-wider text-[#0089A3]">Ubicación</span>
            <h2 class="mt-2 text-xl font-extrabold text-[#072133]">La Paz, Bolivia</h2>
            <p class="mt-2 text-sm sm:text-base text-slate-600">
              Cobertura directa en La Paz y El Alto, con despachos coordinados a todos los departamentos del país.
            </p>
          </div>

          <div class="rounded-3xl bg-white border border-slate-200 p-6 sm:p-7 shadow-xs">
            <span class="text-xs font-extrabold uppercase tracking-wider text-[#0089A3]">Horario de atención</span>
            <h2 class="mt-2 text-xl font-extrabold text-[#072133]">Lunes a Sábado</h2>
            <p class="mt-2 text-sm sm:text-base text-slate-600">
              Lunes a Viernes de 8:30 a 18:30.<br />Sábados de 9:00 a 13:00.
            </p>
          </div>

          <div class="rounded-3xl bg-white border border-slate-200 p-6 sm:p-7 shadow-xs">
            <span class="text-xs font-extrabold uppercase tracking-wider text-[#0089A3]">Facturación</span>
            <h2 class="mt-2 text-xl font-extrabold text-[#072133]">Todos los productos incluyen IVA</h2>
            <p class="mt-2 text-sm sm:text-base text-slate-600">
              Respaldo documental completo para empresas privadas, clínicas, hospitales e instituciones públicas.
            </p>
          </div>

          <div class="rounded-3xl bg-white border border-slate-200 p-6 sm:p-7 shadow-xs">
            <span class="text-xs font-extrabold uppercase tracking-wider text-[#0089A3]">Redes oficiales</span>
            <h2 class="mt-2 text-xl font-extrabold text-[#072133]">Canales digitales</h2>
            <div class="mt-3 flex flex-wrap gap-2">
              {SOCIAL_LINKS.map((net) =>
                net.active && net.url ? (
                  <a
                    href={net.url}
                    target="_blank"
                    rel="noopener noreferrer"
                    class="rounded-full bg-[#072133] hover:bg-[#00B87C] text-white text-xs font-bold px-3.5 py-1.5 transition"
                  >
                    {net.name}
                  </a>
                ) : (
                  <span class="rounded-full bg-slate-100 text-slate-600 text-xs font-semibold px-3.5 py-1.5">
                    {net.name} (próximamente)
                  </span>
                )
              )}
            </div>
          </div>
        </div>

        <aside class="lg:col-span-5 rounded-[2rem] bg-logo-surface border border-[#072133]/10 p-7 sm:p-9 flex flex-col justify-between">
          <div>
            <h2 class="text-2xl font-extrabold text-[#072133]">¿Necesitas una cotización rápida?</h2>
            <p class="mt-3 text-base text-[#072133]/80 leading-relaxed">
              Puedes escribirnos directamente por WhatsApp o armar tu lista con cantidades exactas desde nuestro catálogo y enviárnosla en un clic.
            </p>
          </div>

          <div class="mt-8 space-y-3">
            <a
              href={whatsappDirect}
              target="_blank"
              rel="noopener noreferrer"
              class="w-full inline-flex items-center justify-center rounded-full bg-[#00B87C] hover:bg-[#009E69] text-white font-bold text-base px-6 py-4 shadow-md shadow-emerald-600/20 transition"
            >
              Consultar por WhatsApp
            </a>
            <a
              href={withBase(base, 'catalogo/')}
              class="w-full inline-flex items-center justify-center rounded-full border-2 border-[#072133] bg-white hover:bg-[#072133] text-[#072133] hover:text-white font-bold text-base px-6 py-3.5 transition"
            >
              Ir al Catálogo de Productos
            </a>
          </div>
        </aside>
      </div>
    </section>
  </main>

  <Footer base={base} />
  <FloatingWhatsApp client:load base={base} />
</BaseLayout>
""",
    "src/pages/cotizacion.astro": r"""---
import BaseLayout from '../layouts/BaseLayout.astro';
import Navbar from '../components/Navbar';
import QuotePageClient from '../components/QuotePageClient';
import Footer from '../components/Footer.astro';

const base = import.meta.env.BASE_URL;
---

<BaseLayout
  title="Mi Consulta y Cotización | GEMAPRIX Bolivia"
  description="Revisa los productos seleccionados en GEMAPRIX, ajusta cantidades y envía tu solicitud de cotización directamente por WhatsApp."
  canonicalPath="cotizacion/"
>
  <Navbar client:load base={base} activePath="cotizacion" />

  <main class="bg-white min-h-[70vh]">
    <QuotePageClient client:load base={base} />
  </main>

  <Footer base={base} />
</BaseLayout>
""",
    "src/pages/producto/[slug].astro": r"""---
import BaseLayout from '../../layouts/BaseLayout.astro';
import Navbar from '../../components/Navbar';
import ProductDetailClient from '../../components/ProductDetailClient';
import Footer from '../../components/Footer.astro';
import FloatingWhatsApp from '../../components/FloatingWhatsApp';
import catalogoData from '../../data/catalogo.json';
import { type CatalogProduct, LOGO_ASSET, withBase } from '../../lib/store';

export function getStaticPaths() {
  const products = catalogoData as CatalogProduct[];
  return products.map((product, index) => {
    const prevProduct = index > 0 ? products[index - 1] : null;
    const nextProduct = index < products.length - 1 ? products[index + 1] : null;
    const relatedProducts = product.relacionados
      .map((slug) => products.find((p) => p.slug === slug))
      .filter((p): p is CatalogProduct => Boolean(p));

    return {
      params: { slug: product.slug },
      props: {
        product,
        prevProduct,
        nextProduct,
        relatedProducts
      }
    };
  });
}

interface Props {
  product: CatalogProduct;
  prevProduct: CatalogProduct | null;
  nextProduct: CatalogProduct | null;
  relatedProducts: CatalogProduct[];
}

const { product, prevProduct, nextProduct, relatedProducts } = Astro.props;
const base = import.meta.env.BASE_URL;
const siteOrigin = Astro.site?.toString().replace(/\/$/, '') || 'https://gemaprix.com.bo';
const fullImage = product.imagen
  ? `${siteOrigin}${withBase(base, product.imagen)}`
  : `${siteOrigin}${withBase(base, LOGO_ASSET)}`;

const productSchema = [
  {
    '@context': 'https://schema.org',
    '@type': 'Product',
    name: product.nombre,
    sku: product.sku,
    brand: {
      '@type': 'Brand',
      name: product.marca
    },
    category: `${product.categoria} > ${product.subcategoria}`,
    description: product.descripcion,
    image: fullImage,
    offers: {
      '@type': 'Offer',
      availability: 'https://schema.org/InStock',
      priceCurrency: 'BOB',
      seller: {
        '@type': 'Organization',
        name: 'Importadora y Distribuidora GEMAPRIX'
      }
    }
  },
  {
    '@context': 'https://schema.org',
    '@type': 'BreadcrumbList',
    itemListElement: [
      {
        '@type': 'ListItem',
        position: 1,
        name: 'Inicio',
        item: `${siteOrigin}${withBase(base, '')}`
      },
      {
        '@type': 'ListItem',
        position: 2,
        name: 'Catálogo',
        item: `${siteOrigin}${withBase(base, 'catalogo/')}`
      },
      {
        '@type': 'ListItem',
        position: 3,
        name: product.nombre,
        item: `${siteOrigin}${withBase(base, `producto/${product.slug}/`)}`
      }
    ]
  }
];
---

<BaseLayout
  title={`${product.nombre} (${product.sku}) | GEMAPRIX Bolivia`}
  description={`Consulta ${product.nombre} marca ${product.marca} (SKU ${product.sku}) en Importadora y Distribuidora GEMAPRIX (gemaprix). Facturación con IVA incluido en La Paz y Bolivia.`}
  image={product.imagen || LOGO_ASSET}
  canonicalPath={`producto/${product.slug}/`}
  schema={productSchema}
>
  <Navbar client:load base={base} activePath="producto" />

  <main class="bg-white">
    <ProductDetailClient
      client:load
      product={product}
      prevProduct={prevProduct}
      nextProduct={nextProduct}
      relatedProducts={relatedProducts}
      base={base}
    />
  </main>

  <Footer base={base} />
  <FloatingWhatsApp client:load base={base} />
</BaseLayout>
"""
}

for rel_path, template in FILES.items():
    content = template.replace("__LOGO_PATH__", LOGO_PATH).replace("__LOGO_BG__", LOGO_BG)
    os.makedirs(os.path.dirname(rel_path), exist_ok=True)
    with open(rel_path, "w", encoding="utf-8", newline="\n") as f:
        f.write(content)
    print(f"Actualizado: {rel_path}")

print("Listo. Ejecuta npm run dev para previsualizar.")