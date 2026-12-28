import os
import shutil

def detect_logo():
    assets_dir = os.path.join("public", "assets")
    os.makedirs(assets_dir, exist_ok=True)
    for name in ["logo-gemaprix.png", "logo-gemaprix.jpg", "logo-gemaprix.webp", "logo-gemaprix.jpeg"]:
        full = os.path.join(assets_dir, name)
        if os.path.exists(full):
            bg_hex = "#FAF8F4"
            try:
                from PIL import Image
                with Image.open(full) as im:
                    rgb = im.convert("RGB").getpixel((2, 2))
                    bg_hex = "#{:02X}{:02X}{:02X}".format(rgb[0], rgb[1], rgb[2])
            except Exception:
                pass
            return f"assets/{name}", bg_hex
    return "assets/logo-gemaprix.jpg", "#FAF8F4"

LOGO_PATH, LOGO_BG = detect_logo()

FILES = {
    "src/styles/global.css": r"""@import "tailwindcss";

@theme {
  --font-sans: "Inter", ui-sans-serif, system-ui, sans-serif;
  --font-mono: "JetBrains Mono", ui-monospace, SFMono-Regular, monospace;
}

:root {
  --logo-bg: __LOGO_BG__;
  --brand-navy: #072133;
  --brand-cyan: #00A8C6;
  --brand-yellow: #FACC15;
  --brand-emerald: #00B87C;
  --brand-lime: #97D700;
  --brand-magenta: #E5197A;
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

.no-scrollbar::-webkit-scrollbar {
  display: none;
}

.no-scrollbar {
  -ms-overflow-style: none;
  scrollbar-width: none;
}

.brand-accent-bar {
  background: linear-gradient(90deg, #00A8C6 0%, #FACC15 35%, #97D700 68%, #E5197A 100%);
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

const siteOrigin = Astro.site?.toString().replace(/\/$/, '') || 'https://pandemox.github.io';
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
    'Importadora y Distribuidora GEMAPRIX: empresa boliviana con experiencia a nivel nacional y envíos a todo el país, abasteciendo a empresas privadas e instituciones públicas con tóners, tintas, limpieza, papel, material de escritorio y computación.',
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
    <meta name="google-site-verification" content="jvfhiag-Yj1n-5p4P99lwmaWLhLOtWN0WDubjZP2uyA" />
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
  <body class="bg-white text-[#072133] font-sans antialiased selection:bg-[#00A8C6]/20 selection:text-[#072133]">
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
  orden: 'seleccion' | 'nombre' | 'marca' | 'linea';
  destacado: string;
  pagina: number;
}

export interface ProductAccent {
  colorKey: string;
  colorLabel: string;
  borderHex: string;
  dotHex: string;
}

export interface ClientEntity {
  nombre: string;
  sector: string;
  acento: string;
}

export const LOGO_ASSET = '__LOGO_PATH__';
export const WHATSAPP_NUMBER = '59174463195';

export const SOCIAL_LINKS = [
  { name: 'Facebook', url: '', active: false },
  { name: 'Instagram', url: '', active: false },
  { name: 'TikTok', url: '', active: false },
  { name: 'LinkedIn', url: '', active: false }
];

// Agrega o edita aqui las empresas e instituciones con las que trabaja GEMAPRIX
export const CLIENT_COMPANIES: ClientEntity[] = [
  { nombre: 'Ministerio de la Presidencia', sector: 'Institución Pública', acento: '#00A8C6' },
  { nombre: 'Órgano Electoral Plurinacional', sector: 'Institución Pública', acento: '#FACC15' },
  { nombre: 'Órgano Judicial', sector: 'Institución Pública', acento: '#E5197A' },
  { nombre: 'Ministerios y Entidades del Estado', sector: 'Sector Gubernamental', acento: '#00B87C' },
  { nombre: 'Empresas Privadas Nacionales', sector: 'Sector Corporativo', acento: '#00A8C6' },
  { nombre: 'Clínicas y Centros de Salud', sector: 'Sector Hospitalario', acento: '#97D700' },
  { nombre: 'Instituciones Educativas y Fundaciones', sector: 'Educación y Servicios', acento: '#FACC15' },
  { nombre: 'Envíos a los 9 Departamentos', sector: 'Cobertura Nacional', acento: '#072133' }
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

export const CATEGORY_THEME: Record<
  string,
  { activeBg: string; activeText: string; badgeBg: string; badgeText: string; hex: string }
> = {
  'Toners y Tintas': {
    activeBg: 'bg-[#E5197A] border-[#E5197A] shadow-lg shadow-[#E5197A]/30',
    activeText: 'text-white',
    badgeBg: 'bg-white/25',
    badgeText: 'text-white',
    hex: '#E5197A'
  },
  Limpieza: {
    activeBg: 'bg-[#00B87C] border-[#00B87C] shadow-lg shadow-[#00B87C]/30',
    activeText: 'text-white',
    badgeBg: 'bg-white/25',
    badgeText: 'text-white',
    hex: '#00B87C'
  },
  Papel: {
    activeBg: 'bg-[#FACC15] border-[#FACC15] shadow-lg shadow-[#FACC15]/30',
    activeText: 'text-[#072133]',
    badgeBg: 'bg-[#072133]/15',
    badgeText: 'text-[#072133]',
    hex: '#FACC15'
  },
  'Material de Escritorio': {
    activeBg: 'bg-[#97D700] border-[#97D700] shadow-lg shadow-[#97D700]/30',
    activeText: 'text-[#072133]',
    badgeBg: 'bg-[#072133]/15',
    badgeText: 'text-[#072133]',
    hex: '#97D700'
  },
  'Material de Computacion': {
    activeBg: 'bg-[#00A8C6] border-[#00A8C6] shadow-lg shadow-[#00A8C6]/30',
    activeText: 'text-white',
    badgeBg: 'bg-white/25',
    badgeText: 'text-white',
    hex: '#00A8C6'
  }
};

export const CATEGORY_DESCRIPTIONS: Record<string, string> = {
  'Toners y Tintas':
    'Tóners láser, botellas de tinta, drums y cintas originales y compatibles para oficinas e instituciones.',
  Limpieza:
    'Insumos comerciales de desinfección, bioseguridad, higiene institucional y grado hospitalario en Bolivia.',
  Papel:
    'Resmas de papel bond carta, oficio y colores en marcas líderes como Boreal, Chamex, Brio, Millennium y Milcar.',
  'Material de Escritorio':
    'Artículos de archivo, engrapadoras, escritura, organización y suministros diarios para oficinas y entidades.',
  'Material de Computacion':
    'Cámaras web, mouses, teclados, mousepads, almacenamiento, protección eléctrica y accesorios para PC.'
};

const QUOTE_KEY = 'gemaprix_quote_v3';
const FILTER_KEY = 'gemaprix_filters_v4';
const QUOTE_EVENT = 'gemaprix:quote-updated';
const FILTER_EVENT = 'gemaprix:filters-updated';

export const DEFAULT_FILTERS: SavedFilters = {
  categoria: 'Toners y Tintas',
  subcategoria: 'Todas',
  marca: 'Todas',
  color: 'Todos',
  busqueda: '',
  orden: 'seleccion',
  destacado: '',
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
    return { colorKey: 'Amarillo', colorLabel: 'Amarillo', borderHex: '#FACC15', dotHex: '#FACC15' };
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
    'Toners y Tintas': { colorKey: 'Estandar', colorLabel: 'Consumible', borderHex: '#E5197A', dotHex: '#E5197A' },
    Limpieza: { colorKey: 'Estandar', colorLabel: 'Institucional', borderHex: '#00B87C', dotHex: '#00B87C' },
    Papel: { colorKey: 'Blanco', colorLabel: 'Blanco', borderHex: '#FACC15', dotHex: '#FACC15' },
    'Material de Escritorio': { colorKey: 'Estandar', colorLabel: 'Oficina', borderHex: '#97D700', dotHex: '#97D700' },
    'Material de Computacion': { colorKey: 'Estandar', colorLabel: 'Tecnología', borderHex: '#00A8C6', dotHex: '#00A8C6' }
  };

  return byCategory[product.categoria] || {
    colorKey: 'Estandar',
    colorLabel: 'General',
    borderHex: '#00A8C6',
    dotHex: '#00A8C6'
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
        destacado: '',
        pagina: 1
      },
      true
    );
    setCatalogMenuOpen(false);
    setMobileOpen(false);
  };

  const navLinkClass = (active: boolean) =>
    `inline-flex items-center gap-1 rounded-full px-3.5 py-2 text-sm sm:text-[15px] font-bold transition ${
      active
        ? 'bg-[#072133] text-white shadow-xs'
        : 'text-[#072133] hover:bg-[#00A8C6]/12 hover:text-[#0089A3]'
    }`;

  return (
    <header className="sticky top-0 z-40 w-full bg-logo-surface border-b border-[#072133]/12">
      <div className="h-1 w-full brand-accent-bar" />
      <div className="max-w-[1400px] mx-auto px-5 sm:px-8 lg:px-12 h-16 sm:h-[74px] flex items-center justify-between gap-5">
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
            <span className="block text-sm font-extrabold text-[#072133]">Envíos a toda Bolivia</span>
            <span className="block text-xs text-slate-600">Importadora y Distribuidora</span>
          </div>
        </a>

        <nav className="hidden lg:flex items-center gap-2">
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
                      className="block px-4 py-2.5 text-sm font-bold text-[#072133] hover:bg-[#00A8C6]/10 hover:text-[#0089A3] transition"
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
            className={`inline-flex items-center gap-2 rounded-full px-5 py-2.5 text-sm font-bold border transition ${
              activePath === 'cotizacion'
                ? 'bg-[#00A8C6] border-[#00A8C6] text-white'
                : 'bg-[#072133] hover:bg-[#00A8C6] border-[#072133] hover:border-[#00A8C6] text-white shadow-sm'
            }`}
          >
            <ClipboardList className="w-4 h-4 text-[#FACC15]" />
            <span>Mi consulta</span>
            <span className="inline-flex items-center justify-center min-w-6 h-6 px-1.5 rounded-full bg-[#FACC15] text-[#072133] text-xs font-extrabold">
              {quoteCount}
            </span>
          </a>
        </div>

        <div className="flex lg:hidden items-center gap-2">
          <a
            href={withBase(base, 'cotizacion/')}
            className="inline-flex items-center gap-1.5 rounded-full bg-[#072133] text-white px-3.5 py-2 text-xs sm:text-sm font-bold shadow-xs"
          >
            <ClipboardList className="w-4 h-4 text-[#FACC15]" />
            <span>Consulta</span>
            <span className="inline-flex items-center justify-center min-w-5 h-5 px-1 rounded-full bg-[#FACC15] text-[#072133] text-xs font-extrabold">
              {quoteCount}
            </span>
          </a>
          <button
            type="button"
            onClick={() => setMobileOpen(!mobileOpen)}
            aria-label="Abrir menú de navegación"
            className="inline-flex items-center justify-center w-11 h-11 rounded-full border border-[#072133]/20 bg-white/80 text-[#072133] cursor-pointer"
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
              activePath === 'inicio' ? 'bg-[#072133] text-white' : 'text-[#072133] hover:bg-white/70'
            }`}
          >
            Inicio
          </a>
          <a
            href={withBase(base, 'nosotros/')}
            onClick={() => setMobileOpen(false)}
            className={`block rounded-2xl px-4 py-2.5 text-base font-bold ${
              activePath === 'nosotros' ? 'bg-[#072133] text-white' : 'text-[#072133] hover:bg-white/70'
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
                  activePath === 'catalogo' ? 'text-[#0089A3]' : 'text-[#072133]'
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
              activePath === 'contacto' ? 'bg-[#072133] text-white' : 'text-[#072133] hover:bg-white/70'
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
    "src/components/FloatingWhatsApp.tsx": r"""import { useEffect, useState } from 'react';
import { MessageCircle } from 'lucide-react';
import {
  buildGeneralWhatsAppUrl,
  getQuote,
  subscribeQuote,
  withBase
} from '../lib/store';

interface Props {
  base: string;
}

export default function FloatingWhatsApp({ base }: Props) {
  const [count, setCount] = useState(0);

  useEffect(() => {
    const sync = () => {
      setCount(getQuote().reduce((acc, item) => acc + item.cantidad, 0));
    };
    sync();
    return subscribeQuote(() => sync());
  }, []);

  const href = count > 0 ? withBase(base, 'cotizacion/') : buildGeneralWhatsAppUrl();
  const isExternal = count === 0;

  return (
    <a
      href={href}
      target={isExternal ? '_blank' : undefined}
      rel={isExternal ? 'noopener noreferrer' : undefined}
      aria-label={count > 0 ? 'Ver lista de consulta para WhatsApp' : 'Contactar por WhatsApp'}
      className="fixed bottom-5 right-5 z-40 inline-flex items-center gap-2.5 rounded-full bg-[#072133] hover:bg-[#00A8C6] border-2 border-[#00A8C6] hover:border-[#FACC15] text-white pl-2.5 pr-4 py-2 shadow-xl shadow-[#072133]/35 transition hover:scale-[1.03]"
    >
      <span className="inline-flex items-center justify-center w-9 h-9 rounded-full bg-[#FACC15] text-[#072133] shrink-0">
        <MessageCircle className="w-5 h-5" />
      </span>
      <span className="hidden sm:inline text-sm font-extrabold tracking-tight">
        {count > 0 ? `Enviar consulta (${count})` : 'Contacto WhatsApp'}
      </span>
      {count > 0 && (
        <span className="sm:hidden inline-flex items-center justify-center min-w-6 h-6 px-1.5 rounded-full bg-[#00A8C6] text-white text-xs font-extrabold">
          {count}
        </span>
      )}
    </a>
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
  <div class="h-1 w-full brand-accent-bar"></div>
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
        Importadora y Distribuidora GEMAPRIX: experiencia a nivel nacional con envíos a todo el país, abasteciendo a empresas privadas e instituciones públicas con respaldo y facturación legal.
      </p>
    </div>

    <div>
      <h2 class="text-sm font-extrabold uppercase tracking-wider text-[#FACC15]">Líneas del catálogo</h2>
      <ul class="mt-4 space-y-2.5 text-sm text-slate-300">
        {MAIN_CATEGORIES.map((cat) => (
          <li>
            <a
              href={withBase(base, `catalogo/?cat=${encodeURIComponent(cat)}`)}
              class="hover:text-[#00A8C6] transition"
            >
              {CATEGORY_LABELS[cat]}
            </a>
          </li>
        ))}
      </ul>
    </div>

    <div>
      <h2 class="text-sm font-extrabold uppercase tracking-wider text-[#FACC15]">Navegación y contacto</h2>
      <ul class="mt-4 space-y-2.5 text-sm text-slate-300">
        <li><a href={withBase(base, 'nosotros/')} class="hover:text-[#00A8C6] transition">Sobre GEMAPRIX</a></li>
        <li><a href={withBase(base, 'catalogo/')} class="hover:text-[#00A8C6] transition">Catálogo completo</a></li>
        <li><a href={withBase(base, 'contacto/')} class="hover:text-[#00A8C6] transition">Envíos a toda Bolivia</a></li>
        <li>WhatsApp: +591 74463195</li>
        <li>Horario: Lun a Vie 8:30 - 18:30 | Sáb 9:00 - 13:00</li>
      </ul>
      <div class="mt-5 flex flex-wrap gap-2.5">
        <a
          href={whatsappDirect}
          target="_blank"
          rel="noopener noreferrer"
          class="inline-flex items-center justify-center rounded-full bg-[#00A8C6] hover:bg-[#FACC15] hover:text-[#072133] text-white text-sm font-bold px-5 py-2.5 transition"
        >
          Pedir información
        </a>
        <a
          href={withBase(base, 'cotizacion/')}
          class="inline-flex items-center justify-center rounded-full border border-slate-500 hover:border-[#FACC15] hover:text-[#FACC15] text-white text-sm font-bold px-5 py-2.5 transition"
        >
          Ver mi consulta
        </a>
      </div>
    </div>

    <div>
      <h2 class="text-sm font-extrabold uppercase tracking-wider text-[#FACC15]">Redes oficiales</h2>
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
              class="rounded-full border border-slate-500 hover:border-[#00A8C6] hover:bg-[#00A8C6] text-white text-xs font-bold px-4 py-2 transition"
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
      <p>Importadora y Distribuidora GEMAPRIX (gemaprix) - Experiencia nacional con envíos a toda Bolivia.</p>
      <p>Todos los productos cuentan con respaldo y facturación con IVA.</p>
    </div>
  </div>
</footer>
""",
    "src/components/panels/InicioPanel.tsx": r"""import { type MouseEvent, useMemo, useRef, useState } from 'react';
import {
  ArrowRight,
  ChevronLeft,
  ChevronRight,
  FileText,
  Globe2,
  Monitor,
  Package,
  PenTool,
  Printer,
  ShieldCheck,
  Sparkles,
  Truck
} from 'lucide-react';
import {
  type CatalogProduct,
  CATEGORY_LABELS,
  CATEGORY_THEME,
  DEFAULT_FILTERS,
  getProductAccent,
  getShortDescription,
  LOGO_ASSET,
  MAIN_CATEGORIES,
  normalizeSearchText,
  saveFilters,
  syncLogoBackgroundColor,
  withBase
} from '../../lib/store';

interface Props {
  products: CatalogProduct[];
  base: string;
}

const FEATURED_KEYWORDS: Record<string, string[]> = {
  'Material de Computacion': ['webcam', 'c920', 'proyector', 'laptop', 'combo', 'mouse'],
  'Toners y Tintas': ['85a', 'ce285', 'magenta', 'cyan', 't664', 'toshiba', 'canon'],
  'Material de Escritorio': ['archivador', 'engrapadora', 'perforadora', 'calculadora', 'cuaderno', 'tijera'],
  Papel: ['boreal', 'chamex', 'colores', 'millennium'],
  Limpieza: ['lysol', 'clorox', 'alcohol', 'scott', 'lavandina', 'dispensador']
};

function CategoryIcon({ category }: { category: string }) {
  const cls = 'w-4 h-4 shrink-0';
  if (category === 'Toners y Tintas') return <Printer className={cls} />;
  if (category === 'Limpieza') return <Sparkles className={cls} />;
  if (category === 'Papel') return <FileText className={cls} />;
  if (category === 'Material de Escritorio') return <PenTool className={cls} />;
  return <Monitor className={cls} />;
}

function pickFeaturedProducts(products: CatalogProduct[]): CatalogProduct[] {
  const perCategory: Record<string, CatalogProduct[]> = {};

  for (const cat of MAIN_CATEGORIES) {
    const pool = products.filter((p) => p.categoria === cat);
    const withImage = pool.filter((p) => Boolean(p.imagen));
    const source = withImage.length > 0 ? withImage : pool;
    const keywords = FEATURED_KEYWORDS[cat] || [];
    const chosen: CatalogProduct[] = [];
    const used = new Set<string>();

    for (const kw of keywords) {
      if (chosen.length >= 3) break;
      const found = source.find(
        (p) => !used.has(p.slug) && normalizeSearchText(`${p.nombre} ${p.sku} ${p.marca}`).includes(kw)
      );
      if (found) {
        chosen.push(found);
        used.add(found.slug);
      }
    }

    for (const p of source) {
      if (chosen.length >= 3) break;
      if (!used.has(p.slug)) {
        chosen.push(p);
        used.add(p.slug);
      }
    }

    perCategory[cat] = chosen;
  }

  // Intercalar para que el usuario vea variedad inmediata: webcam, toner, engrapadora, papel, limpieza...
  const order: (typeof MAIN_CATEGORIES)[number][] = [
    'Material de Computacion',
    'Toners y Tintas',
    'Material de Escritorio',
    'Papel',
    'Limpieza'
  ];

  const interleaved: CatalogProduct[] = [];
  for (let round = 0; round < 3; round++) {
    for (const cat of order) {
      const item = perCategory[cat]?.[round];
      if (item) interleaved.push(item);
    }
  }
  return interleaved;
}

export default function InicioPanel({ products, base }: Props) {
  const featured = useMemo(() => pickFeaturedProducts(products), [products]);
  const trackRef = useRef<HTMLDivElement | null>(null);
  const dragState = useRef({ active: false, startX: 0, scrollLeft: 0, moved: false });
  const [isDragging, setIsDragging] = useState(false);

  const categoryCounts = useMemo(() => {
    const map: Record<string, number> = {};
    for (const p of products) {
      map[p.categoria] = (map[p.categoria] || 0) + 1;
    }
    return map;
  }, [products]);

  const scrollTrack = (direction: 'left' | 'right') => {
    const el = trackRef.current;
    if (!el) return;
    const step = Math.max(300, Math.round(el.clientWidth * 0.72));
    el.scrollBy({ left: direction === 'left' ? -step : step, behavior: 'smooth' });
  };

  const handleMouseDown = (e: MouseEvent<HTMLDivElement>) => {
    const el = trackRef.current;
    if (!el) return;
    dragState.current = {
      active: true,
      startX: e.pageX - el.offsetLeft,
      scrollLeft: el.scrollLeft,
      moved: false
    };
    setIsDragging(true);
  };

  const handleMouseMove = (e: MouseEvent<HTMLDivElement>) => {
    if (!dragState.current.active || !trackRef.current) return;
    e.preventDefault();
    const x = e.pageX - trackRef.current.offsetLeft;
    const walk = x - dragState.current.startX;
    if (Math.abs(walk) > 6) {
      dragState.current.moved = true;
    }
    trackRef.current.scrollLeft = dragState.current.scrollLeft - walk * 1.25;
  };

  const endDrag = () => {
    dragState.current.active = false;
    setIsDragging(false);
    window.setTimeout(() => {
      dragState.current.moved = false;
    }, 80);
  };

  const handleSelectProduct = (e: MouseEvent<HTMLAnchorElement>, product: CatalogProduct) => {
    if (dragState.current.moved) {
      e.preventDefault();
      return;
    }
    saveFilters(
      {
        ...DEFAULT_FILTERS,
        categoria: product.categoria,
        destacado: product.slug,
        orden: 'seleccion',
        pagina: 1
      },
      true
    );
  };

  return (
    <div className="bg-[#072133] text-white">
      <section className="relative overflow-hidden border-b border-white/10">
        <div
          aria-hidden="true"
          className="absolute inset-0 pointer-events-none"
          style={{
            background:
              'radial-gradient(circle at 12% 18%, rgba(0, 168, 198, 0.28) 0%, transparent 45%), radial-gradient(circle at 86% 14%, rgba(250, 204, 21, 0.16) 0%, transparent 40%), radial-gradient(circle at 75% 88%, rgba(229, 25, 122, 0.14) 0%, transparent 42%)'
          }}
        />

        <div className="relative z-10 max-w-[1400px] mx-auto px-5 sm:px-8 lg:px-12 pt-7 pb-10 sm:pt-9 sm:pb-12">
          <div className="flex flex-col lg:flex-row lg:items-center justify-between gap-6 mb-7">
            <div className="max-w-3xl">
              <div className="inline-flex flex-wrap items-center gap-2 rounded-full bg-white/10 border border-[#00A8C6]/45 px-4 py-1.5 text-xs sm:text-sm font-bold text-[#FACC15]">
                <Globe2 className="w-4 h-4 text-[#00A8C6] shrink-0" />
                <span>Experiencia a nivel nacional • Envíos a todo el país</span>
              </div>

              <h1 className="mt-3.5 text-3xl sm:text-4xl lg:text-[46px] font-extrabold tracking-tight leading-[1.08] text-white">
                Suministros corporativos para empresas e instituciones en toda Bolivia
              </h1>

              <p className="mt-3 text-sm sm:text-base lg:text-lg text-slate-200/90 leading-relaxed max-w-2xl">
                Desliza nuestros artículos destacados por sección y haz clic en el que necesites para abrir su categoría en primera plana.
              </p>
            </div>

            <div className="flex items-center gap-4 rounded-3xl bg-logo-surface text-[#072133] px-5 py-4 border border-white/40 shadow-xl shrink-0 self-start lg:self-auto">
              <img
                src={withBase(base, LOGO_ASSET)}
                alt="Importadora y Distribuidora GEMAPRIX"
                onLoad={(e) => syncLogoBackgroundColor(e.currentTarget)}
                className="h-16 sm:h-20 w-auto object-contain"
              />
              <div className="space-y-1 text-xs sm:text-sm">
                <p className="font-extrabold text-[#072133] flex items-center gap-1.5">
                  <Truck className="w-4 h-4 text-[#00A8C6]" />
                  Cobertura Nacional
                </p>
                <p className="font-semibold text-slate-700 flex items-center gap-1.5">
                  <ShieldCheck className="w-4 h-4 text-[#E5197A]" />
                  Facturación con IVA
                </p>
                <p className="text-xs font-bold text-[#0089A3]">
                  {products.length} productos disponibles
                </p>
              </div>
            </div>
          </div>

          <div className="flex flex-wrap items-center justify-between gap-3 mb-4">
            <div className="flex items-center gap-2.5">
              <span className="inline-block w-3 h-3 rounded-full bg-[#FACC15]" />
              <h2 className="text-base sm:text-lg font-extrabold tracking-tight text-white">
                Artículos destacados por sección
              </h2>
              <span className="hidden sm:inline text-xs font-medium text-slate-300">
                (Arrastra con el mouse, desliza en móvil o usa las flechas)
              </span>
            </div>

            <div className="flex items-center gap-2">
              <button
                type="button"
                onClick={() => scrollTrack('left')}
                aria-label="Deslizar artículos hacia la izquierda"
                className="w-11 h-11 rounded-full bg-white/10 hover:bg-[#00A8C6] border border-white/25 hover:border-[#00A8C6] text-white inline-flex items-center justify-center transition cursor-pointer"
              >
                <ChevronLeft className="w-5 h-5" />
              </button>
              <button
                type="button"
                onClick={() => scrollTrack('right')}
                aria-label="Deslizar artículos hacia la derecha"
                className="w-11 h-11 rounded-full bg-[#FACC15] hover:bg-[#00A8C6] border border-[#FACC15] hover:border-[#00A8C6] text-[#072133] hover:text-white inline-flex items-center justify-center transition cursor-pointer"
              >
                <ChevronRight className="w-5 h-5" />
              </button>
            </div>
          </div>

          <div className="relative">
            <div
              ref={trackRef}
              onMouseDown={handleMouseDown}
              onMouseMove={handleMouseMove}
              onMouseUp={endDrag}
              onMouseLeave={endDrag}
              className={`flex gap-4 sm:gap-5 overflow-x-auto no-scrollbar pb-3 pt-1 select-none touch-pan-x ${
                isDragging ? 'cursor-grabbing' : 'cursor-grab'
              }`}
            >
              {featured.map((product) => {
                const accent = getProductAccent(product);
                const catTheme = CATEGORY_THEME[product.categoria];
                const imgSrc = product.imagen ? withBase(base, product.imagen) : '';
                const targetUrl = withBase(
                  base,
                  `catalogo/?cat=${encodeURIComponent(product.categoria)}&destacado=${encodeURIComponent(product.slug)}`
                );

                return (
                  <a
                    key={product.slug}
                    href={targetUrl}
                    draggable={false}
                    onClick={(e) => handleSelectProduct(e, product)}
                    style={{ borderTopWidth: '5px', borderTopColor: catTheme?.hex || accent.borderHex }}
                    className="group shrink-0 w-[265px] sm:w-[290px] lg:w-[305px] bg-white text-[#072133] rounded-3xl border border-white/20 shadow-xl shadow-black/25 hover:-translate-y-1 hover:shadow-2xl transition flex flex-col overflow-hidden"
                  >
                    <div className="relative aspect-[4/3] w-full bg-white p-5 border-b border-slate-100 flex items-center justify-center">
                      <span
                        style={{ backgroundColor: catTheme?.hex || '#00A8C6' }}
                        className={`absolute top-3 left-3 inline-flex items-center gap-1.5 rounded-full px-3 py-1 text-[11px] font-extrabold shadow-xs ${
                          product.categoria === 'Papel' || product.categoria === 'Material de Escritorio'
                            ? 'text-[#072133]'
                            : 'text-white'
                        }`}
                      >
                        <CategoryIcon category={product.categoria} />
                        {CATEGORY_LABELS[product.categoria]}
                      </span>

                      {imgSrc ? (
                        <img
                          src={imgSrc}
                          alt={`${product.nombre} ${product.marca}`}
                          draggable={false}
                          loading="eager"
                          className="w-full h-full object-contain transition duration-300 group-hover:scale-[1.06] pointer-events-none"
                        />
                      ) : (
                        <div className="flex flex-col items-center justify-center text-center">
                          <Package className="w-10 h-10 text-slate-300 mb-1" />
                          <span className="text-xs font-mono text-slate-500">{product.sku}</span>
                        </div>
                      )}
                    </div>

                    <div className="p-4 sm:p-5 flex flex-col flex-1">
                      <div className="flex items-center justify-between gap-2 text-[11px] font-bold text-slate-500 mb-1.5">
                        <span className="uppercase tracking-wide text-[#0089A3]">{product.marca}</span>
                        <span className="font-mono bg-slate-100 text-[#072133] px-2 py-0.5 rounded-full">
                          {product.sku}
                        </span>
                      </div>

                      <h3 className="text-sm sm:text-base font-extrabold text-[#072133] group-hover:text-[#0089A3] leading-snug line-clamp-2 transition">
                        {product.nombre}
                      </h3>

                      <p className="mt-1.5 text-xs sm:text-sm text-slate-600 line-clamp-2">
                        {getShortDescription(product)}
                      </p>

                      <div className="mt-auto pt-4 flex items-center justify-between text-xs sm:text-sm font-extrabold text-[#072133] group-hover:text-[#00A8C6] transition">
                        <span>Ver en primera plana</span>
                        <span className="w-8 h-8 rounded-full bg-[#072133] group-hover:bg-[#00A8C6] text-white inline-flex items-center justify-center transition">
                          <ArrowRight className="w-4 h-4" />
                        </span>
                      </div>
                    </div>
                  </a>
                );
              })}
            </div>
          </div>

          <div className="mt-7 pt-6 border-t border-white/15 flex flex-col lg:flex-row items-start lg:items-center justify-between gap-4">
            <div className="flex flex-wrap gap-2">
              {MAIN_CATEGORIES.map((cat) => {
                const theme = CATEGORY_THEME[cat];
                return (
                  <a
                    key={cat}
                    href={withBase(base, `catalogo/?cat=${encodeURIComponent(cat)}`)}
                    onClick={() =>
                      saveFilters(
                        {
                          ...DEFAULT_FILTERS,
                          categoria: cat,
                          destacado: '',
                          pagina: 1
                        },
                        true
                      )
                    }
                    className="inline-flex items-center gap-2 rounded-full bg-white/10 hover:bg-white text-white hover:text-[#072133] border border-white/20 px-4 py-2 text-xs sm:text-sm font-bold transition"
                  >
                    <span
                      className="w-2.5 h-2.5 rounded-full shrink-0"
                      style={{ backgroundColor: theme?.hex || '#00A8C6' }}
                    />
                    <span>{CATEGORY_LABELS[cat]}</span>
                    <span className="text-[11px] opacity-80">({categoryCounts[cat] || 0})</span>
                  </a>
                );
              })}
            </div>

            <div className="flex flex-wrap items-center gap-3 shrink-0">
              <a
                href={withBase(base, 'nosotros/')}
                className="inline-flex items-center justify-center rounded-full border border-white/30 bg-white/10 hover:bg-white hover:text-[#072133] text-white font-bold text-sm px-5 py-2.5 transition"
              >
                Sobre Nosotros
              </a>
              <a
                href={withBase(base, 'catalogo/')}
                className="inline-flex items-center gap-2 rounded-full bg-[#FACC15] hover:bg-[#00A8C6] text-[#072133] hover:text-white font-extrabold text-sm px-6 py-2.5 shadow-lg transition"
              >
                <span>Ir al Catálogo Completo</span>
                <ArrowRight className="w-4 h-4" />
              </a>
            </div>
          </div>
        </div>
      </section>
    </div>
  );
}
""",
    "src/components/panels/NosotrosPanel.astro": r"""---
import { CLIENT_COMPANIES, LOGO_ASSET, withBase } from '../../lib/store';

interface Props {
  base: string;
}

const { base } = Astro.props;

const valores = [
  { titulo: 'Confianza', texto: 'Construimos relaciones comerciales transparentes y duraderas.', color: '#00A8C6' },
  { titulo: 'Calidad', texto: 'Seleccionamos productos que responden a las necesidades de nuestros clientes.', color: '#FACC15' },
  { titulo: 'Compromiso', texto: 'Cumplimos con responsabilidad cada compromiso comercial.', color: '#E5197A' },
  { titulo: 'Eficiencia', texto: 'Ofrecemos soluciones ágiles y oportunas de abastecimiento.', color: '#00B87C' },
  { titulo: 'Orientación al cliente', texto: 'Trabajamos para satisfacer las expectativas de quienes confían en nosotros.', color: '#97D700' }
];
---

<div class="bg-white">
  <section class="bg-logo-surface border-b border-[#072133]/10 py-12 sm:py-16">
    <div class="max-w-[1400px] mx-auto px-5 sm:px-8 lg:px-12 grid grid-cols-1 lg:grid-cols-12 gap-10 items-center">
      <div class="lg:col-span-8">
        <div class="flex items-center gap-3">
          <span class="w-8 h-1.5 rounded-full bg-[#00A8C6]"></span>
          <span class="text-xs sm:text-sm font-extrabold uppercase tracking-wider text-[#0089A3]">
            Sobre GEMAPRIX • Cobertura Nacional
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
        <span class="mt-4 inline-flex items-center rounded-full bg-[#072133] text-[#FACC15] px-4 py-1.5 text-xs font-extrabold uppercase tracking-wide">
          Envíos a todo el país
        </span>
      </div>
    </div>
  </section>

  <section class="py-12 sm:py-16">
    <div class="max-w-[1400px] mx-auto px-5 sm:px-8 lg:px-12 space-y-12">
      <div class="grid grid-cols-1 md:grid-cols-2 gap-6 sm:gap-8">
        <article class="rounded-3xl bg-white border border-slate-200 border-t-4 border-t-[#00A8C6] p-7 sm:p-9 shadow-xs">
          <h2 class="text-2xl font-extrabold text-[#072133]">Nuestra Misión</h2>
          <p class="mt-4 text-base text-slate-600 leading-relaxed">
            Brindar soluciones integrales de abastecimiento mediante la comercialización y distribución de productos de calidad, ofreciendo variedad, precios competitivos y un servicio eficiente que responda a las necesidades de nuestros clientes, contribuyendo al desarrollo y funcionamiento de empresas e instituciones.
          </p>
        </article>

        <article class="rounded-3xl bg-white border border-slate-200 border-t-4 border-t-[#FACC15] p-7 sm:p-9 shadow-xs">
          <h2 class="text-2xl font-extrabold text-[#072133]">Nuestra Visión</h2>
          <p class="mt-4 text-base text-slate-600 leading-relaxed">
            Consolidarnos como una empresa referente a nivel nacional en la comercialización y distribución de suministros para oficinas e instituciones, reconocida por nuestra calidad, confiabilidad, capacidad de respuesta e innovación, construyendo relaciones comerciales duraderas basadas en la excelencia y la satisfacción de nuestros clientes.
          </p>
        </article>
      </div>

      <article class="rounded-[2rem] bg-[#072133] text-white p-7 sm:p-10 shadow-xl relative overflow-hidden">
        <div class="h-1.5 w-full brand-accent-bar absolute top-0 left-0 right-0"></div>
        <span class="inline-block rounded-full bg-[#00A8C6]/20 border border-[#00A8C6]/45 px-4 py-1 text-xs font-extrabold uppercase tracking-wider text-[#FACC15]">
          Experiencia a nivel nacional • Envíos a todo el país
        </span>
        <h2 class="mt-3 text-2xl sm:text-3xl font-extrabold text-white">Nuestra Experiencia</h2>
        <div class="mt-4 space-y-4 text-base text-slate-200 leading-relaxed max-w-4xl">
          <p>
            Contamos con experiencia a nivel nacional en la comercialización y provisión de bienes para instituciones públicas y empresas privadas, atendiendo diferentes requerimientos de abastecimiento con envíos coordinados a todo el país. A través de nuestra participación en procesos de contratación y operaciones comerciales, hemos fortalecido nuestra capacidad de gestión, coordinación con proveedores, organización logística y cumplimiento de especificaciones técnicas y condiciones de entrega.
          </p>
          <p>
            Nuestra experiencia nos permite ofrecer soluciones oportunas, productos adecuados y un servicio responsable, respaldado por el compromiso de cumplir con las expectativas de nuestros clientes.
          </p>
        </div>

        <div class="mt-8 pt-7 border-t border-white/15">
          <h3 class="text-sm font-extrabold uppercase tracking-wider text-[#FACC15] mb-4">
            Instituciones y empresas con las que trabajamos
          </h3>
          <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3.5">
            {CLIENT_COMPANIES.map((entity) => (
              <div
                style={`border-left: 4px solid ${entity.acento};`}
                class="rounded-2xl bg-white/10 border border-white/15 px-4 py-3.5"
              >
                <p class="text-sm font-extrabold text-white leading-snug">{entity.nombre}</p>
                <p class="mt-1 text-xs text-slate-300 font-medium">{entity.sector}</p>
              </div>
            ))}
          </div>
        </div>
      </article>

      <div>
        <h2 class="text-2xl sm:text-3xl font-extrabold text-[#072133] mb-6">Nuestros Valores</h2>
        <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-5">
          {valores.map((v) => (
            <div
              style={`border-top: 4px solid ${v.color};`}
              class="rounded-3xl bg-white border border-slate-200 p-6 shadow-xs"
            >
              <h3 class="text-lg font-extrabold text-[#072133]">{v.titulo}</h3>
              <p class="mt-2 text-sm sm:text-base text-slate-600 leading-relaxed">{v.texto}</p>
            </div>
          ))}
        </div>
      </div>

      <div class="pt-4 flex flex-wrap gap-3">
        <a
          href={withBase(base, 'catalogo/')}
          class="inline-flex items-center justify-center rounded-full bg-[#072133] hover:bg-[#00A8C6] text-white font-bold text-sm sm:text-base px-7 py-3.5 transition"
        >
          Ver Catálogo de Productos
        </a>
        <a
          href={withBase(base, 'contacto/')}
          class="inline-flex items-center justify-center rounded-full border-2 border-[#072133] text-[#072133] hover:bg-[#FACC15] hover:border-[#FACC15] font-bold text-sm sm:text-base px-7 py-3.5 transition"
        >
          Contactar a GEMAPRIX
        </a>
      </div>
    </div>
  </section>
</div>
""",
    "src/components/panels/CatalogoPanel.tsx": r"""import { type KeyboardEvent, useEffect, useMemo, useRef, useState } from 'react';
import {
  ArrowUpRight,
  ChevronLeft,
  ChevronRight,
  FileText,
  MessageCircle,
  Monitor,
  Package,
  PenTool,
  Printer,
  RotateCcw,
  Search,
  SlidersHorizontal,
  Sparkles,
  Star,
  Tag,
  X
} from 'lucide-react';
import {
  buildSingleProductWhatsAppUrl,
  type CatalogProduct,
  CATEGORY_DESCRIPTIONS,
  CATEGORY_LABELS,
  CATEGORY_THEME,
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
} from '../../lib/store';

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

const SEARCH_PLACEHOLDERS = [
  'Aquí buscas lo que desees...',
  'Tenemos lo que necesitas.....',
  'Prueba buscando algo....'
];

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
          <mark key={idx} className="bg-[#FACC15]/50 text-[#072133] font-extrabold rounded px-0.5">
            {part}
          </mark>
        ) : (
          <span key={idx}>{part}</span>
        )
      )}
    </>
  );
}

export default function CatalogoPanel({ products, base }: Props) {
  const [filters, setFilters] = useState<SavedFilters>(DEFAULT_FILTERS);
  const [hydrated, setHydrated] = useState(false);
  const [mobileFiltersOpen, setMobileFiltersOpen] = useState(false);
  const [dropdownOpen, setDropdownOpen] = useState(false);
  const [activeSuggestionIdx, setActiveSuggestionIdx] = useState(-1);
  const [animatedPlaceholder, setAnimatedPlaceholder] = useState(SEARCH_PLACEHOLDERS[0]);
  const catalogTopRef = useRef<HTMLDivElement | null>(null);
  const searchBoxRef = useRef<HTMLDivElement | null>(null);

  // Efecto lento de aparicion y cambio para los 3 mensajes del buscador
  useEffect(() => {
    let phraseIndex = 0;
    let charIndex = 0;
    let deleting = false;
    let timer: number;

    const tick = () => {
      const currentPhrase = SEARCH_PLACEHOLDERS[phraseIndex];

      if (!deleting) {
        charIndex += 1;
        setAnimatedPlaceholder(currentPhrase.slice(0, charIndex));
        if (charIndex >= currentPhrase.length) {
          deleting = true;
          timer = window.setTimeout(tick, 2400);
          return;
        }
        timer = window.setTimeout(tick, 95);
      } else {
        charIndex -= 1;
        setAnimatedPlaceholder(currentPhrase.slice(0, Math.max(0, charIndex)));
        if (charIndex <= 0) {
          deleting = false;
          phraseIndex = (phraseIndex + 1) % SEARCH_PLACEHOLDERS.length;
          timer = window.setTimeout(tick, 450);
          return;
        }
        timer = window.setTimeout(tick, 42);
      }
    };

    timer = window.setTimeout(tick, 500);
    return () => window.clearTimeout(timer);
  }, []);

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
    const urlDestacado = params.get('destacado');
    let initial = getSavedFilters();

    if (urlDestacado) {
      const targetProd = products.find((p) => p.slug === urlDestacado);
      initial = {
        ...DEFAULT_FILTERS,
        categoria:
          urlCat && (MAIN_CATEGORIES as readonly string[]).includes(urlCat)
            ? urlCat
            : targetProd?.categoria || initial.categoria,
        destacado: urlDestacado,
        orden: 'seleccion',
        pagina: 1
      };
      saveFilters(initial, false);
    } else if (urlCat && (MAIN_CATEGORIES as readonly string[]).includes(urlCat)) {
      initial = {
        ...DEFAULT_FILTERS,
        categoria: urlCat,
        destacado: '',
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

  const selectedSpotlight = useMemo(() => {
    if (!filters.destacado) return null;
    const found = products.find((p) => p.slug === filters.destacado && p.categoria === filters.categoria);
    return found || null;
  }, [products, filters.destacado, filters.categoria]);

  // Ordenamiento dinamico por seleccion: el elegido va en 1er puesto, seguido por su misma linea/marca
  const filteredProducts = useMemo(() => {
    const baseList = products.filter((p) => {
      if (p.categoria !== filters.categoria) return false;
      if (filters.subcategoria !== 'Todas' && p.subcategoria !== filters.subcategoria) return false;
      if (filters.marca !== 'Todas' && p.marca !== filters.marca) return false;
      if (filters.color !== 'Todos' && getProductAccent(p).colorKey !== filters.color) return false;
      if (!matchesSearchTokens(p, queryTokens)) return false;
      return true;
    });

    const sorted = [...baseList];

    if (filters.orden === 'nombre') {
      sorted.sort((a, b) => a.nombre.localeCompare(b.nombre, 'es'));
    } else if (filters.orden === 'marca') {
      sorted.sort((a, b) => a.marca.localeCompare(b.marca, 'es') || a.nombre.localeCompare(b.nombre, 'es'));
    } else if (filters.orden === 'linea') {
      sorted.sort(
        (a, b) => a.subcategoria.localeCompare(b.subcategoria, 'es') || a.nombre.localeCompare(b.nombre, 'es')
      );
    } else if (selectedSpotlight) {
      const scoreBySelection = (item: CatalogProduct) => {
        if (item.slug === selectedSpotlight.slug) return 1000;
        let pts = 0;
        if (item.subcategoria === selectedSpotlight.subcategoria) pts += 60;
        if (item.marca === selectedSpotlight.marca) pts += 35;
        if (selectedSpotlight.relacionados.includes(item.slug)) pts += 45;
        return pts;
      };
      sorted.sort((a, b) => scoreBySelection(b) - scoreBySelection(a));
    }

    return sorted;
  }, [products, filters, queryTokens, selectedSpotlight]);

  const totalPages = Math.max(1, Math.ceil(filteredProducts.length / ITEMS_PER_PAGE));
  const safePage = Math.min(Math.max(1, filters.pagina), totalPages);
  const startIndex = (safePage - 1) * ITEMS_PER_PAGE;
  const endIndex = Math.min(startIndex + ITEMS_PER_PAGE, filteredProducts.length);
  const pageProducts = filteredProducts.slice(startIndex, endIndex);

  const activeSecondaryCount =
    (filters.subcategoria !== 'Todas' ? 1 : 0) +
    (filters.marca !== 'Todas' ? 1 : 0) +
    (filters.color !== 'Todos' ? 1 : 0);

  const hasResettableFilter =
    activeSecondaryCount > 0 || queryTokens.length > 0 || Boolean(filters.destacado);

  const handleResetFilters = () => {
    setDropdownOpen(false);
    updateFilters(
      {
        subcategoria: 'Todas',
        marca: 'Todas',
        color: 'Todos',
        busqueda: '',
        destacado: '',
        orden: 'seleccion',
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
          destacado: '',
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
          destacado: '',
          pagina: 1
        },
        false
      );
    }
  };

  const promoteProductToFirst = (product: CatalogProduct) => {
    setDropdownOpen(false);
    updateFilters(
      {
        categoria: product.categoria,
        subcategoria: 'Todas',
        marca: 'Todas',
        color: 'Todos',
        busqueda: '',
        destacado: product.slug,
        orden: 'seleccion',
        pagina: 1
      },
      true
    );
  };

  const handleSearchKeyDown = (e: KeyboardEvent<HTMLInputElement>) => {
    const totalOptions = searchRecommendations.quick.length + searchRecommendations.items.length;
    if (e.key === 'Escape') {
      setDropdownOpen(false);
      setActiveSuggestionIdx(-1);
      return;
    }
    if (!dropdownOpen || totalOptions === 0) {
      if (e.key === 'Enter') setDropdownOpen(false);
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
        if (chosen) promoteProductToFirst(chosen);
      } else {
        setDropdownOpen(false);
      }
    }
  };

  const currentHeading = (CATEGORY_LABELS[filters.categoria] || filters.categoria).toUpperCase();
  const currentDescription = CATEGORY_DESCRIPTIONS[filters.categoria] || '';
  const activeCatTheme = CATEGORY_THEME[filters.categoria];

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
              className="inline-flex items-center gap-1 rounded-full border border-slate-300 bg-white px-3.5 py-2 text-sm font-semibold text-[#072133] hover:border-[#00A8C6] hover:text-[#0089A3] disabled:opacity-40 disabled:pointer-events-none transition cursor-pointer"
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
                      ? 'bg-[#072133] text-[#FACC15] shadow-sm'
                      : 'bg-white border border-slate-300 text-[#072133] hover:border-[#00A8C6] hover:text-[#0089A3]'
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
              className="inline-flex items-center gap-1 rounded-full border border-slate-300 bg-white px-3.5 py-2 text-sm font-semibold text-[#072133] hover:border-[#00A8C6] hover:text-[#0089A3] disabled:opacity-40 disabled:pointer-events-none transition cursor-pointer"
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
    <section id="catalogo" ref={catalogTopRef} className="scroll-mt-[78px] py-6 sm:py-9 bg-[#F7FBFD]">
      <div className="max-w-[1400px] mx-auto px-5 sm:px-8 lg:px-12">
        <div className="relative rounded-[2rem] bg-[#072133] text-white p-5 sm:p-7 shadow-xl shadow-[#072133]/15 mb-6 overflow-visible">
          <div
            aria-hidden="true"
            className="absolute inset-0 rounded-[2rem] pointer-events-none overflow-hidden"
            style={{
              background:
                'radial-gradient(circle at 8% 12%, rgba(0, 168, 198, 0.25) 0%, transparent 44%), radial-gradient(circle at 92% 18%, rgba(250, 204, 21, 0.16) 0%, transparent 38%)'
            }}
          />

          <div className="relative z-20">
            <div className="flex flex-col md:flex-row md:items-end justify-between gap-3 mb-5">
              <div>
                <div className="inline-flex items-center gap-2 rounded-full bg-white/10 border border-white/20 px-3.5 py-1 text-xs font-extrabold uppercase tracking-wider text-[#FACC15]">
                  <span
                    className="w-2.5 h-2.5 rounded-full"
                    style={{ backgroundColor: activeCatTheme?.hex || '#00A8C6' }}
                  />
                  <span>Catálogo GEMAPRIX</span>
                </div>
                <h1 className="mt-2 text-2xl sm:text-3xl lg:text-4xl font-extrabold text-white tracking-tight leading-tight">
                  {currentHeading}
                </h1>
                <p className="mt-1 text-sm sm:text-base text-slate-200/90">
                  {currentDescription}
                </p>
              </div>

              {hasResettableFilter && (
                <button
                  type="button"
                  onClick={handleResetFilters}
                  className="self-start md:self-end inline-flex items-center gap-2 rounded-full border border-[#FACC15]/60 bg-[#FACC15]/15 hover:bg-[#FACC15] text-[#FACC15] hover:text-[#072133] px-4 py-2 text-sm font-bold transition cursor-pointer shrink-0"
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
                  const theme = CATEGORY_THEME[cat];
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
                          destacado: '',
                          pagina: 1
                        })
                      }
                      className={`inline-flex items-center gap-1.5 rounded-full px-4 py-2.5 text-xs sm:text-sm font-extrabold border-2 transition cursor-pointer ${
                        isActive
                          ? `${theme.activeBg} ${theme.activeText}`
                          : 'bg-white/10 text-white border-white/20 hover:border-[#00A8C6] hover:bg-[#00A8C6]/20'
                      }`}
                    >
                      <CategoryIcon category={cat} />
                      <span>{CATEGORY_LABELS[cat]}</span>
                      <span
                        className={`inline-flex items-center justify-center rounded-full px-2 py-0.5 text-[11px] font-extrabold ${
                          isActive ? `${theme.badgeBg} ${theme.badgeText}` : 'bg-[#072133]/60 text-[#FACC15]'
                        }`}
                      >
                        {categoryCounts[cat] || 0}
                      </span>
                    </button>
                  );
                })}
              </div>

              <div ref={searchBoxRef} className="relative flex-1 min-w-[260px]">
                <Search className="w-4 h-4 text-[#072133] absolute left-4 top-1/2 -translate-y-1/2 pointer-events-none" />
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
                  placeholder={animatedPlaceholder}
                  aria-label="Buscador inteligente de productos"
                  aria-expanded={dropdownOpen && normalizedQuery.length > 0}
                  className="w-full rounded-full border-2 border-[#FACC15] bg-[#FFFDF2] pl-10 pr-10 py-2.5 text-sm font-bold text-[#072133] placeholder:text-[#072133]/60 placeholder:font-semibold shadow-md shadow-black/20 focus:bg-white focus:border-[#00A8C6] focus:outline-none focus:ring-4 focus:ring-[#00A8C6]/35 transition"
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
                    className="absolute right-3 top-1/2 -translate-y-1/2 p-1 rounded-full text-slate-500 hover:text-[#072133] hover:bg-slate-200/70 cursor-pointer"
                  >
                    <X className="w-4 h-4" />
                  </button>
                )}

                {dropdownOpen && normalizedQuery.length > 0 && (
                  <div className="absolute right-0 left-0 top-full mt-2 z-50 bg-white text-[#072133] rounded-3xl border-2 border-[#00A8C6]/40 shadow-2xl shadow-[#072133]/30 overflow-hidden">
                    {searchRecommendations.quick.length === 0 && searchRecommendations.items.length === 0 ? (
                      <div className="p-5 text-center text-sm text-slate-500">
                        No hay sugerencias para <strong className="text-[#072133]">"{filters.busqueda}"</strong>. Prueba con un código SKU o marca.
                      </div>
                    ) : (
                      <div className="max-h-[440px] overflow-y-auto divide-y divide-slate-100">
                        {searchRecommendations.quick.length > 0 && (
                          <div className="p-2.5 bg-[#EFF9FC]">
                            <p className="px-3 py-1 text-[11px] font-extrabold uppercase tracking-wider text-[#0089A3]">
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
                                    isHighlighted ? 'bg-[#FACC15]/30 text-[#072133]' : 'hover:bg-white text-[#072133]'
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
                                  <span className="text-xs font-extrabold text-[#0089A3] shrink-0">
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
                                <button
                                  key={prod.slug}
                                  type="button"
                                  onClick={() => promoteProductToFirst(prod)}
                                  className={`w-full text-left flex items-center gap-3 rounded-2xl px-3 py-2.5 transition cursor-pointer ${
                                    isHighlighted ? 'bg-[#EFF9FC]' : 'hover:bg-logo-surface'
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
                                  <ArrowUpRight className="w-4 h-4 text-[#00A8C6] shrink-0" />
                                </button>
                              );
                            })}
                          </div>
                        )}

                        <button
                          type="button"
                          onClick={() => setDropdownOpen(false)}
                          className="w-full py-3 px-4 text-center text-xs sm:text-sm font-extrabold text-[#072133] bg-[#FACC15]/25 hover:bg-[#FACC15]/45 transition cursor-pointer"
                        >
                          Ver los {searchRecommendations.totalGlobal} resultados en el catálogo
                        </button>
                      </div>
                    )}
                  </div>
                )}
              </div>
            </div>

            <div className="rounded-2xl bg-white/10 border border-white/15 p-3">
              <div className="flex flex-col sm:flex-row items-stretch sm:items-center justify-between gap-2.5">
                <button
                  type="button"
                  onClick={() => setMobileFiltersOpen(!mobileFiltersOpen)}
                  className="sm:hidden inline-flex items-center justify-center gap-2 rounded-full border border-[#00A8C6]/60 bg-white/15 px-4 py-2.5 text-sm font-bold text-white cursor-pointer"
                >
                  <SlidersHorizontal className="w-4 h-4 text-[#FACC15]" />
                  <span>Filtros y ordenamiento</span>
                  {activeSecondaryCount > 0 && (
                    <span className="inline-flex items-center justify-center w-5 h-5 rounded-full bg-[#FACC15] text-[#072133] text-xs font-extrabold">
                      {activeSecondaryCount}
                    </span>
                  )}
                </button>

                <div className={`${mobileFiltersOpen ? 'grid' : 'hidden'} sm:grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-2.5 flex-1`}>
                  <select
                    value={filters.subcategoria}
                    onChange={(e) => updateFilters({ subcategoria: e.target.value, pagina: 1 })}
                    aria-label="Filtrar por tipo o línea"
                    className="rounded-full border-2 border-[#00A8C6]/50 bg-white px-4 py-2.5 text-sm font-bold text-[#072133] focus:border-[#FACC15] focus:outline-none cursor-pointer"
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
                    className="rounded-full border-2 border-[#00A8C6]/50 bg-white px-4 py-2.5 text-sm font-bold text-[#072133] focus:border-[#FACC15] focus:outline-none cursor-pointer"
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
                    className="rounded-full border-2 border-[#00A8C6]/50 bg-white px-4 py-2.5 text-sm font-bold text-[#072133] focus:border-[#FACC15] focus:outline-none cursor-pointer"
                  >
                    {colors.map((c) => (
                      <option key={c} value={c}>
                        {c === 'Todos' ? 'Color: Todos' : c}
                      </option>
                    ))}
                  </select>

                  <select
                    value={filters.orden}
                    onChange={(e) =>
                      updateFilters({
                        orden: e.target.value as SavedFilters['orden'],
                        pagina: 1
                      })
                    }
                    aria-label="Ordenar resultados"
                    className="rounded-full border-2 border-[#FACC15] bg-[#FFFDF2] px-4 py-2.5 text-sm font-extrabold text-[#072133] focus:border-[#00A8C6] focus:outline-none cursor-pointer"
                  >
                    <option value="seleccion">Orden: Por selección</option>
                    <option value="nombre">Orden: Nombre A - Z</option>
                    <option value="marca">Orden: Por Marca</option>
                    <option value="linea">Orden: Por Línea</option>
                  </select>
                </div>
              </div>
            </div>
          </div>
        </div>

        {selectedSpotlight && safePage === 1 && (
          <div className="mb-7 rounded-3xl bg-white border-2 border-[#00A8C6] shadow-lg shadow-[#00A8C6]/10 overflow-hidden">
            <div className="bg-[#072133] text-white px-5 py-2.5 flex flex-wrap items-center justify-between gap-2">
              <span className="inline-flex items-center gap-2 text-xs sm:text-sm font-extrabold text-[#FACC15]">
                <Star className="w-4 h-4 fill-[#FACC15] text-[#FACC15]" />
                EN PRIMERA PLANA • ARTÍCULO SELECCIONADO (POSICIÓN #1)
              </span>
              <button
                type="button"
                onClick={() => updateFilters({ destacado: '' })}
                className="text-xs font-bold text-slate-300 hover:text-white inline-flex items-center gap-1 cursor-pointer"
              >
                <X className="w-3.5 h-3.5" />
                Quitar selección
              </button>
            </div>

            <div className="p-5 sm:p-6 grid grid-cols-1 md:grid-cols-12 gap-6 items-center">
              <a
                href={withBase(base, `producto/${selectedSpotlight.slug}/`)}
                className="md:col-span-4 aspect-[4/3] bg-logo-surface rounded-2xl p-5 flex items-center justify-center border border-[#072133]/10"
              >
                <ProductImage
                  src={selectedSpotlight.imagen ? withBase(base, selectedSpotlight.imagen) : ''}
                  alt={selectedSpotlight.nombre}
                  brand={selectedSpotlight.marca}
                  sku={selectedSpotlight.sku}
                />
              </a>

              <div className="md:col-span-8">
                <div className="flex flex-wrap items-center gap-2 mb-2.5">
                  <span className="rounded-full bg-[#072133] text-[#FACC15] px-3 py-1 text-xs font-extrabold">
                    {selectedSpotlight.marca}
                  </span>
                  <span className="rounded-full bg-[#00A8C6]/12 text-[#0089A3] px-3 py-1 text-xs font-bold">
                    {selectedSpotlight.subcategoria}
                  </span>
                  <span className="font-mono text-xs font-bold bg-slate-100 text-[#072133] px-3 py-1 rounded-full">
                    SKU: {selectedSpotlight.sku}
                  </span>
                </div>

                <h2 className="text-xl sm:text-2xl lg:text-3xl font-extrabold text-[#072133] leading-tight">
                  {selectedSpotlight.nombre}
                </h2>
                <p className="mt-2.5 text-sm sm:text-base text-slate-600 leading-relaxed">
                  {selectedSpotlight.descripcion}
                </p>

                <div className="mt-5 flex flex-wrap gap-3">
                  <a
                    href={withBase(base, `producto/${selectedSpotlight.slug}/`)}
                    className="inline-flex items-center justify-center rounded-full bg-[#072133] hover:bg-[#00A8C6] text-white font-bold text-sm px-6 py-3 transition"
                  >
                    Ver ficha y agregar a consulta
                  </a>
                  <a
                    href={buildSingleProductWhatsAppUrl(selectedSpotlight, 1)}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="inline-flex items-center justify-center gap-2 rounded-full bg-[#FACC15] hover:bg-[#072133] text-[#072133] hover:text-white font-extrabold text-sm px-6 py-3 transition"
                  >
                    <MessageCircle className="w-4 h-4" />
                    Pedir información directa
                  </a>
                </div>
              </div>
            </div>
          </div>
        )}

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
          <div className="bg-white rounded-3xl border border-slate-200 p-10 text-center max-w-xl mx-auto my-8">
            <Package className="w-12 h-12 text-slate-300 mx-auto mb-3" />
            <h2 className="text-lg font-extrabold text-[#072133]">No encontramos coincidencias</h2>
            <p className="mt-1.5 text-sm text-slate-600">
              Prueba con otro término, selecciona otra línea arriba o limpia los filtros activos.
            </p>
            <button
              type="button"
              onClick={handleResetFilters}
              className="mt-5 inline-flex items-center gap-2 rounded-full bg-[#00A8C6] hover:bg-[#072133] text-white font-bold px-6 py-3 text-sm transition cursor-pointer"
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
              const isSelected = selectedSpotlight?.slug === product.slug;

              return (
                <article
                  key={product.slug}
                  style={{ borderTopWidth: '4px', borderTopColor: accent.borderHex }}
                  className={`group bg-white rounded-3xl border shadow-xs hover:shadow-xl hover:shadow-[#072133]/[0.08] transition flex flex-col overflow-hidden ${
                    isSelected ? 'border-[#00A8C6] ring-2 ring-[#00A8C6]/35' : 'border-slate-200/90 hover:border-[#00A8C6]/50'
                  }`}
                >
                  <a
                    href={detailHref}
                    onClick={() =>
                      saveFilters({ ...filters, destacado: product.slug, pagina: safePage }, false)
                    }
                    className="relative block aspect-[4/3] w-full bg-white p-4 sm:p-5 border-b border-slate-100"
                  >
                    {isSelected && (
                      <span className="absolute top-3 right-3 z-10 inline-flex items-center gap-1 rounded-full bg-[#FACC15] text-[#072133] px-2.5 py-1 text-[11px] font-extrabold shadow-xs">
                        <Star className="w-3 h-3 fill-[#072133]" />
                        #1
                      </span>
                    )}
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
                      onClick={() =>
                        saveFilters({ ...filters, destacado: product.slug, pagina: safePage }, false)
                      }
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

                    <div className="mt-auto pt-4 flex items-center gap-2">
                      <a
                        href={detailHref}
                        onClick={() =>
                          saveFilters({ ...filters, destacado: product.slug, pagina: safePage }, false)
                        }
                        className="flex-1 min-h-11 inline-flex items-center justify-center rounded-full bg-[#072133] hover:bg-[#00A8C6] text-white text-xs sm:text-sm font-bold px-4 py-2.5 transition"
                      >
                        Consultar este producto
                      </a>
                      <button
                        type="button"
                        title="Poner en primera plana"
                        onClick={() => promoteProductToFirst(product)}
                        className={`w-11 h-11 shrink-0 rounded-full border inline-flex items-center justify-center transition cursor-pointer ${
                          isSelected
                            ? 'bg-[#FACC15] border-[#FACC15] text-[#072133]'
                            : 'bg-slate-50 border-slate-200 text-slate-500 hover:border-[#FACC15] hover:bg-[#FACC15]/20 hover:text-[#072133]'
                        }`}
                      >
                        <Star className={`w-4 h-4 ${isSelected ? 'fill-[#072133]' : ''}`} />
                      </button>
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
    "src/components/panels/ContactoPanel.astro": r"""---
import { buildGeneralWhatsAppUrl, SOCIAL_LINKS, withBase } from '../../lib/store';

interface Props {
  base: string;
}

const { base } = Astro.props;
const whatsappDirect = buildGeneralWhatsAppUrl();
---

<div class="bg-white min-h-[70vh]">
  <section class="bg-[#072133] text-white border-b border-white/10 py-12 sm:py-16 relative overflow-hidden">
    <div
      aria-hidden="true"
      class="absolute inset-0 pointer-events-none"
      style="background: radial-gradient(circle at 15% 20%, rgba(0, 168, 198, 0.28) 0%, transparent 45%), radial-gradient(circle at 85% 25%, rgba(250, 204, 21, 0.16) 0%, transparent 40%);"
    ></div>
    <div class="relative z-10 max-w-[1400px] mx-auto px-5 sm:px-8 lg:px-12">
      <div class="flex items-center gap-3">
        <span class="w-8 h-1.5 rounded-full bg-[#FACC15]"></span>
        <span class="text-xs sm:text-sm font-extrabold uppercase tracking-wider text-[#00A8C6]">
          Atención directa en toda Bolivia
        </span>
      </div>
      <h1 class="mt-3 text-3xl sm:text-5xl font-extrabold text-white tracking-tight">
        Contacto y Cotizaciones
      </h1>
      <p class="mt-4 text-base sm:text-lg text-slate-200 max-w-2xl">
        Atendemos pedidos corporativos, licitaciones y procesos de contratación con experiencia a nivel nacional y envíos coordinados a todo el país.
      </p>
    </div>
  </section>

  <section class="py-12 sm:py-16">
    <div class="max-w-[1400px] mx-auto px-5 sm:px-8 lg:px-12 grid grid-cols-1 lg:grid-cols-12 gap-8">
      <div class="lg:col-span-7 grid grid-cols-1 sm:grid-cols-2 gap-5">
        <div class="rounded-3xl bg-white border border-slate-200 border-t-4 border-t-[#00A8C6] p-6 sm:p-7 shadow-xs">
          <span class="text-xs font-extrabold uppercase tracking-wider text-[#0089A3]">Cobertura</span>
          <h2 class="mt-2 text-xl font-extrabold text-[#072133]">Envíos a todo el país</h2>
          <p class="mt-2 text-sm sm:text-base text-slate-600">
            Atención directa en La Paz y El Alto, con envíos seguros y coordinados a los 9 departamentos de Bolivia.
          </p>
        </div>

        <div class="rounded-3xl bg-white border border-slate-200 border-t-4 border-t-[#FACC15] p-6 sm:p-7 shadow-xs">
          <span class="text-xs font-extrabold uppercase tracking-wider text-[#0089A3]">Horario de atención</span>
          <h2 class="mt-2 text-xl font-extrabold text-[#072133]">Lunes a Sábado</h2>
          <p class="mt-2 text-sm sm:text-base text-slate-600">
            Lunes a Viernes de 8:30 a 18:30.<br />Sábados de 9:00 a 13:00.
          </p>
        </div>

        <div class="rounded-3xl bg-white border border-slate-200 border-t-4 border-t-[#E5197A] p-6 sm:p-7 shadow-xs">
          <span class="text-xs font-extrabold uppercase tracking-wider text-[#0089A3]">Facturación</span>
          <h2 class="mt-2 text-xl font-extrabold text-[#072133]">Todos los productos incluyen IVA</h2>
          <p class="mt-2 text-sm sm:text-base text-slate-600">
            Respaldo documental completo para empresas privadas, clínicas, hospitales e instituciones públicas.
          </p>
        </div>

        <div class="rounded-3xl bg-white border border-slate-200 border-t-4 border-t-[#97D700] p-6 sm:p-7 shadow-xs">
          <span class="text-xs font-extrabold uppercase tracking-wider text-[#0089A3]">Redes oficiales</span>
          <h2 class="mt-2 text-xl font-extrabold text-[#072133]">Canales digitales</h2>
          <div class="mt-3 flex flex-wrap gap-2">
            {SOCIAL_LINKS.map((net) =>
              net.active && net.url ? (
                <a
                  href={net.url}
                  target="_blank"
                  rel="noopener noreferrer"
                  class="rounded-full bg-[#072133] hover:bg-[#00A8C6] text-white text-xs font-bold px-3.5 py-1.5 transition"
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

      <aside class="lg:col-span-5 rounded-[2rem] bg-logo-surface border-2 border-[#072133]/12 p-7 sm:p-9 flex flex-col justify-between">
        <div>
          <span class="inline-block rounded-full bg-[#072133] text-[#FACC15] px-3.5 py-1 text-xs font-extrabold uppercase tracking-wider">
            WhatsApp +591 74463195
          </span>
          <h2 class="mt-3 text-2xl font-extrabold text-[#072133]">¿Necesitas una cotización rápida?</h2>
          <p class="mt-3 text-base text-[#072133]/80 leading-relaxed">
            Escríbenos directamente por WhatsApp o arma tu lista con cantidades exactas desde nuestro catálogo y envíala en un clic.
          </p>
        </div>

        <div class="mt-8 space-y-3">
          <a
            href={whatsappDirect}
            target="_blank"
            rel="noopener noreferrer"
            class="w-full inline-flex items-center justify-center rounded-full bg-[#072133] hover:bg-[#00A8C6] text-white font-bold text-base px-6 py-4 shadow-md transition"
          >
            Consultar por WhatsApp (+591 74463195)
          </a>
          <a
            href={withBase(base, 'catalogo/')}
            class="w-full inline-flex items-center justify-center rounded-full border-2 border-[#072133] bg-[#FACC15] hover:bg-white text-[#072133] font-extrabold text-base px-6 py-3.5 transition"
          >
            Ir al Catálogo de Productos
          </a>
        </div>
      </aside>
    </div>
  </section>
</div>
""",
    "src/pages/index.astro": r"""---
import BaseLayout from '../layouts/BaseLayout.astro';
import Navbar from '../components/Navbar';
import InicioPanel from '../components/panels/InicioPanel';
import Footer from '../components/Footer.astro';
import FloatingWhatsApp from '../components/FloatingWhatsApp';
import catalogoData from '../data/catalogo.json';
import { type CatalogProduct } from '../lib/store';

const base = import.meta.env.BASE_URL;
const products = catalogoData as CatalogProduct[];
---

<BaseLayout
  title="Importadora y Distribuidora GEMAPRIX (gemaprix) | Suministros en toda Bolivia"
  description="Importadora y Distribuidora GEMAPRIX (gemaprix): experiencia a nivel nacional con envíos a todo el país en tóners, tintas, limpieza, papel, material de escritorio y computación."
  canonicalPath=""
>
  <Navbar client:load base={base} activePath="inicio" />

  <main>
    <InicioPanel client:load products={products} base={base} />
  </main>

  <Footer base={base} />
  <FloatingWhatsApp client:load base={base} />
</BaseLayout>
""",
    "src/pages/nosotros.astro": r"""---
import BaseLayout from '../layouts/BaseLayout.astro';
import Navbar from '../components/Navbar';
import NosotrosPanel from '../components/panels/NosotrosPanel.astro';
import Footer from '../components/Footer.astro';
import FloatingWhatsApp from '../components/FloatingWhatsApp';

const base = import.meta.env.BASE_URL;
---

<BaseLayout
  title="Nosotros | Importadora y Distribuidora GEMAPRIX Bolivia"
  description="Conoce quiénes somos en Importadora y Distribuidora GEMAPRIX: misión, visión, valores y experiencia a nivel nacional con envíos a todo el país."
  canonicalPath="nosotros/"
>
  <Navbar client:load base={base} activePath="nosotros" />

  <main>
    <NosotrosPanel base={base} />
  </main>

  <Footer base={base} />
  <FloatingWhatsApp client:load base={base} />
</BaseLayout>
""",
    "src/pages/catalogo.astro": r"""---
import BaseLayout from '../layouts/BaseLayout.astro';
import Navbar from '../components/Navbar';
import CatalogoPanel from '../components/panels/CatalogoPanel';
import Footer from '../components/Footer.astro';
import FloatingWhatsApp from '../components/FloatingWhatsApp';
import catalogoData from '../data/catalogo.json';
import { type CatalogProduct } from '../lib/store';

const base = import.meta.env.BASE_URL;
const products = catalogoData as CatalogProduct[];
---

<BaseLayout
  title="Catálogo de Productos | GEMAPRIX Bolivia"
  description="Explora el catálogo corporativo de GEMAPRIX: tóners, tintas, limpieza institucional, papel bond, material de escritorio y computación con envíos a toda Bolivia."
  canonicalPath="catalogo/"
>
  <Navbar client:load base={base} activePath="catalogo" />

  <main class="min-h-[70vh] bg-[#F7FBFD]">
    <CatalogoPanel client:load products={products} base={base} />
  </main>

  <Footer base={base} />
  <FloatingWhatsApp client:load base={base} />
</BaseLayout>
""",
    "src/pages/contacto.astro": r"""---
import BaseLayout from '../layouts/BaseLayout.astro';
import Navbar from '../components/Navbar';
import ContactoPanel from '../components/panels/ContactoPanel.astro';
import Footer from '../components/Footer.astro';
import FloatingWhatsApp from '../components/FloatingWhatsApp';

const base = import.meta.env.BASE_URL;
---

<BaseLayout
  title="Contacto | Importadora y Distribuidora GEMAPRIX Bolivia"
  description="Contáctanos para cotizaciones de tóners, tintas, limpieza institucional, papel, escritorio y computación con facturación e IVA incluido y envíos a todo el país."
  canonicalPath="contacto/"
>
  <Navbar client:load base={base} activePath="contacto" />

  <main>
    <ContactoPanel base={base} />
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

print("Listo. Los 4 paneles estan creados y enlazados.")