import os

FILES = {
    "src/styles/global.css": r"""@import "tailwindcss";

@theme {
  --font-sans: "Inter", ui-sans-serif, system-ui, sans-serif;
  --font-mono: "JetBrains Mono", ui-monospace, SFMono-Regular, monospace;
}

html {
  scroll-behavior: smooth;
}

.no-scrollbar::-webkit-scrollbar {
  display: none;
}

.no-scrollbar {
  -ms-overflow-style: none;
  scrollbar-width: none;
}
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

export const WHATSAPP_NUMBER = '59170000000';

export const MAIN_CATEGORIES = [
  'Todos',
  'Toners y Tintas',
  'Limpieza',
  'Papel',
  'Material de Escritorio',
  'Material de Computacion'
] as const;

export const CATEGORY_LABELS: Record<string, string> = {
  Todos: 'Todos',
  'Toners y Tintas': 'Toners y Tintas',
  Limpieza: 'Limpieza',
  Papel: 'Papel',
  'Material de Escritorio': 'Material de Escritorio',
  'Material de Computacion': 'Material de Computacion'
};

const QUOTE_KEY = 'gemaprix_quote_v2';
const FILTER_KEY = 'gemaprix_filters_v2';
const QUOTE_EVENT = 'gemaprix:quote-updated';
const FILTER_EVENT = 'gemaprix:filters-updated';

export const DEFAULT_FILTERS: SavedFilters = {
  categoria: 'Todos',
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

export function getProductAccent(product: CatalogProduct): ProductAccent {
  const text = `${product.nombre} ${product.subcategoria} ${product.tags.join(' ')}`.toLowerCase();

  if (/\b(cian|cyan|azul|blue)\b/.test(text) || /t6642|ce311|cb541|ce261|cf361/.test(text)) {
    return { colorKey: 'Cian / Azul', colorLabel: 'Cian / Azul', borderHex: '#00A8C6', dotHex: '#00A8C6' };
  }
  if (/\b(magenta|rojo|roja|rojas|red|rosado)\b/.test(text) || /t6643|ce313|cb543|ce263|cf363/.test(text)) {
    return { colorKey: 'Magenta / Rojo', colorLabel: 'Magenta / Rojo', borderHex: '#E11D74', dotHex: '#E11D74' };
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
    'Material de Escritorio': { colorKey: 'Estandar', colorLabel: 'Oficina', borderHex: '#84CC16', dotHex: '#84CC16' },
    'Material de Computacion': { colorKey: 'Estandar', colorLabel: 'Tecnologia', borderHex: '#0284C7', dotHex: '#0284C7' }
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
    return `${product.condicion} marca ${product.marca}. Ideal para impresion nitida de alto rendimiento en oficinas.`;
  }
  if (product.categoria === 'Limpieza') {
    return `Insumo de ${product.subcategoria.toLowerCase()} marca ${product.marca} apto para ${product.sector.toLowerCase()}.`;
  }
  if (product.categoria === 'Papel') {
    return `Presentacion ${product.subcategoria.toLowerCase()} marca ${product.marca} para impresion y uso corporativo diario.`;
  }
  if (product.categoria === 'Material de Computacion') {
    return `${product.subcategoria} marca ${product.marca} disenado para estaciones de trabajo y productividad diaria.`;
  }
  return `Articulo de ${product.subcategoria.toLowerCase()} marca ${product.marca} para gestion administrativa y escritorio.`;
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
    return raw ? { ...DEFAULT_FILTERS, ...JSON.parse(raw) } : { ...DEFAULT_FILTERS };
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
    'CONSULTA DE COTIZACION - GEMA PRIX',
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
    'CONSULTA DE PRODUCTO - GEMA PRIX',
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
  const msg = 'Hola Gema Prix, quisiera solicitar informacion y cotizacion sobre sus productos.';
  return `https://wa.me/${WHATSAPP_NUMBER}?text=${encodeURIComponent(msg)}`;
}
""",
    "src/components/Navbar.tsx": r"""import { type FormEvent, useEffect, useState } from 'react';
import {
  ClipboardList,
  Clock,
  MapPin,
  Menu,
  Search,
  X
} from 'lucide-react';
import {
  DEFAULT_FILTERS,
  getQuote,
  getSavedFilters,
  saveFilters,
  subscribeQuote,
  withBase
} from '../lib/store';

interface Props {
  base: string;
  activePath?: 'inicio' | 'producto' | 'cotizacion';
}

export default function Navbar({ base, activePath = 'inicio' }: Props) {
  const [query, setQuery] = useState('');
  const [quoteCount, setQuoteCount] = useState(0);
  const [mobileOpen, setMobileOpen] = useState(false);

  useEffect(() => {
    const syncQuote = () => {
      const total = getQuote().reduce((acc, item) => acc + item.cantidad, 0);
      setQuoteCount(total);
    };
    syncQuote();
    const saved = getSavedFilters();
    setQuery(saved.busqueda || '');
    return subscribeQuote(() => syncQuote());
  }, []);

  const handleSearchSubmit = (e: FormEvent) => {
    e.preventDefault();
    const current = getSavedFilters();
    const next = {
      ...current,
      busqueda: query.trim(),
      pagina: 1
    };
    saveFilters(next, true);
    setMobileOpen(false);

    if (activePath === 'inicio') {
      const el = document.getElementById('catalogo');
      if (el) {
        el.scrollIntoView({ behavior: 'smooth', block: 'start' });
      }
    } else {
      window.location.href = withBase(base, '#catalogo');
    }
  };

  const handleResetHome = () => {
    saveFilters({ ...DEFAULT_FILTERS }, true);
  };

  return (
    <header className="sticky top-0 z-40 w-full bg-white/95 backdrop-blur border-b border-slate-200/80 shadow-xs">
      <div className="bg-[#072133] text-white">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 py-2 flex flex-wrap items-center justify-between gap-2 text-xs">
          <div className="flex items-center gap-4">
            <span className="inline-flex items-center gap-1.5 font-medium text-slate-100">
              <MapPin className="w-3.5 h-3.5 text-[#00B87C]" />
              La Paz y envios a toda Bolivia
            </span>
            <span className="hidden md:inline-flex items-center gap-1.5 text-slate-300">
              <Clock className="w-3.5 h-3.5 text-[#00A8C6]" />
              Lun a Vie 8:30 - 18:30 | Sab 9:00 - 13:00
            </span>
          </div>
          <span className="text-slate-200 font-medium">
            Atencion a empresas, hospitales e instituciones
          </span>
        </div>
      </div>

      <div className="max-w-7xl mx-auto px-4 sm:px-6 py-3">
        <div className="flex items-center justify-between gap-3 lg:gap-6">
          <a
            href={withBase(base, '')}
            onClick={handleResetHome}
            className="flex items-center gap-3 shrink-0 group"
          >
            <img
              src={withBase(base, 'assets/logo-gemaprix.png')}
              alt="Logo Gema Prix"
              className="h-11 w-11 sm:h-12 sm:w-12 object-contain rounded-xl bg-slate-50 p-1 border border-slate-200/70"
            />
            <div className="leading-tight">
              <span className="block text-lg sm:text-xl font-extrabold tracking-tight text-[#072133]">
                GEMA <span className="text-[#00B87C]">PRIX</span>
              </span>
              <span className="hidden sm:block text-[11px] font-medium text-slate-500">
                Suministros corporativos en Bolivia
              </span>
            </div>
          </a>

          <form
            onSubmit={handleSearchSubmit}
            className="hidden md:flex flex-1 max-w-xl items-center bg-slate-50 border border-slate-200 rounded-full p-1 focus-within:border-[#00A8C6] focus-within:bg-white focus-within:ring-2 focus-within:ring-[#00A8C6]/15 transition"
          >
            <Search className="w-4 h-4 text-slate-400 ml-3.5 shrink-0" />
            <input
              type="text"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              placeholder="Buscar toners, papel, limpieza, marcas o codigo SKU..."
              aria-label="Buscar productos"
              className="w-full bg-transparent px-3 py-2 text-sm text-[#072133] placeholder:text-slate-400 focus:outline-none"
            />
            <button
              type="submit"
              className="shrink-0 rounded-full bg-[#00B87C] hover:bg-[#009E69] text-white text-sm font-semibold px-5 py-2 transition cursor-pointer"
            >
              Buscar
            </button>
          </form>

          <nav className="hidden lg:flex items-center gap-2 shrink-0">
            <a
              href={withBase(base, '#nosotros')}
              className="rounded-full border border-slate-200 px-4 py-2 text-sm font-semibold text-[#072133] hover:border-[#072133] hover:bg-[#072133] hover:text-white transition"
            >
              Nosotros
            </a>
            <a
              href={withBase(base, '#catalogo')}
              className="rounded-full border border-slate-200 px-4 py-2 text-sm font-semibold text-[#072133] hover:border-[#00A8C6] hover:bg-[#00A8C6] hover:text-white transition"
            >
              Catalogo
            </a>
            <a
              href={withBase(base, '#contacto')}
              className="rounded-full border border-slate-200 px-4 py-2 text-sm font-semibold text-[#072133] hover:border-[#072133] hover:bg-[#072133] hover:text-white transition"
            >
              Contacto
            </a>
            <a
              href={withBase(base, 'cotizacion/')}
              className={`inline-flex items-center gap-2 rounded-full px-4 py-2 text-sm font-semibold transition ${
                activePath === 'cotizacion'
                  ? 'bg-[#072133] text-white'
                  : 'bg-[#00B87C] hover:bg-[#009E69] text-white shadow-sm shadow-emerald-600/20'
              }`}
            >
              <ClipboardList className="w-4 h-4" />
              <span>Mi consulta</span>
              <span className="inline-flex items-center justify-center min-w-6 h-6 px-1.5 rounded-full bg-white text-[#072133] text-xs font-bold">
                {quoteCount}
              </span>
            </a>
          </nav>

          <div className="flex lg:hidden items-center gap-2">
            <a
              href={withBase(base, 'cotizacion/')}
              className="inline-flex items-center gap-1.5 rounded-full bg-[#00B87C] text-white px-3.5 py-2.5 text-xs font-semibold shadow-xs"
            >
              <ClipboardList className="w-4 h-4" />
              <span>Consulta</span>
              <span className="inline-flex items-center justify-center min-w-5 h-5 px-1 rounded-full bg-white text-[#072133] text-[11px] font-bold">
                {quoteCount}
              </span>
            </a>
            <button
              type="button"
              onClick={() => setMobileOpen(!mobileOpen)}
              aria-label="Abrir menu"
              className="inline-flex items-center justify-center w-11 h-11 rounded-full border border-slate-200 text-[#072133] hover:bg-slate-50"
            >
              {mobileOpen ? <X className="w-5 h-5" /> : <Menu className="w-5 h-5" />}
            </button>
          </div>
        </div>

        <form
          onSubmit={handleSearchSubmit}
          className="mt-3 flex md:hidden items-center bg-slate-50 border border-slate-200 rounded-full p-1 focus-within:border-[#00A8C6] focus-within:bg-white"
        >
          <Search className="w-4 h-4 text-slate-400 ml-3 shrink-0" />
          <input
            type="text"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Buscar producto, marca o SKU..."
            aria-label="Buscar productos"
            className="w-full bg-transparent px-2.5 py-2 text-sm text-[#072133] placeholder:text-slate-400 focus:outline-none"
          />
          <button
            type="submit"
            className="shrink-0 rounded-full bg-[#00B87C] text-white text-xs font-semibold px-4 py-2.5"
          >
            Buscar
          </button>
        </form>

        {mobileOpen && (
          <div className="mt-3 pt-3 border-t border-slate-100 flex flex-wrap gap-2 lg:hidden">
            <a
              href={withBase(base, '#nosotros')}
              onClick={() => setMobileOpen(false)}
              className="rounded-full border border-slate-200 px-4 py-2.5 text-sm font-semibold text-[#072133]"
            >
              Nosotros
            </a>
            <a
              href={withBase(base, '#catalogo')}
              onClick={() => setMobileOpen(false)}
              className="rounded-full border border-slate-200 px-4 py-2.5 text-sm font-semibold text-[#072133]"
            >
              Catalogo
            </a>
            <a
              href={withBase(base, '#contacto')}
              onClick={() => setMobileOpen(false)}
              className="rounded-full border border-slate-200 px-4 py-2.5 text-sm font-semibold text-[#072133]"
            >
              Contacto
            </a>
          </div>
        )}
      </div>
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
      aria-label={count > 0 ? 'Ver lista de consulta para WhatsApp' : 'Consultar por WhatsApp'}
      className="fixed bottom-5 right-5 z-40 inline-flex items-center gap-2.5 rounded-full bg-[#00B87C] hover:bg-[#009E69] text-white px-4 py-3.5 shadow-lg shadow-emerald-900/20 transition hover:scale-[1.03]"
    >
      <MessageCircle className="w-6 h-6 shrink-0" />
      <span className="hidden sm:inline text-sm font-semibold">
        {count > 0 ? `Enviar consulta (${count})` : 'Consultar por WhatsApp'}
      </span>
      {count > 0 && (
        <span className="sm:hidden inline-flex items-center justify-center min-w-5 h-5 px-1 rounded-full bg-white text-[#072133] text-xs font-bold">
          {count}
        </span>
      )}
    </a>
  );
}
""",
    "src/components/Footer.astro": r"""---
import { buildGeneralWhatsAppUrl, withBase } from '../lib/store';

interface Props {
  base: string;
}

const { base } = Astro.props;
const whatsappDirect = buildGeneralWhatsAppUrl();
---

<footer id="contacto" class="bg-[#072133] text-slate-200 mt-16">
  <div class="max-w-7xl mx-auto px-4 sm:px-6 py-14 grid grid-cols-1 md:grid-cols-3 gap-10">
    <div>
      <div class="flex items-center gap-3">
        <img
          src={withBase(base, 'assets/logo-gemaprix.png')}
          alt="Gema Prix Bolivia"
          class="h-12 w-12 object-contain rounded-xl bg-white p-1"
        />
        <div>
          <p class="text-xl font-extrabold tracking-tight text-white">
            GEMA <span class="text-[#00B87C]">PRIX</span>
          </p>
          <p class="text-xs text-slate-300">gemaprix | Suministros en Bolivia</p>
        </div>
      </div>
      <p class="mt-4 text-sm text-slate-300 leading-relaxed">
        Abastecimiento integral de toners, tintas, insumos de limpieza institucional y hospitalaria, papel, material de escritorio y computacion con facturacion e IVA incluido.
      </p>
    </div>

    <div>
      <h2 class="text-sm font-bold uppercase tracking-wider text-white">Lineas del catalogo</h2>
      <ul class="mt-4 space-y-2.5 text-sm text-slate-300">
        <li><a href={withBase(base, '#catalogo')} class="hover:text-[#00B87C] transition">Toners y Tintas originales y compatibles</a></li>
        <li><a href={withBase(base, '#catalogo')} class="hover:text-[#00B87C] transition">Limpieza institucional y hospitalaria</a></li>
        <li><a href={withBase(base, '#catalogo')} class="hover:text-[#00B87C] transition">Papel bond carta, oficio y colores</a></li>
        <li><a href={withBase(base, '#catalogo')} class="hover:text-[#00B87C] transition">Material de escritorio y oficina</a></li>
        <li><a href={withBase(base, '#catalogo')} class="hover:text-[#00B87C] transition">Material y accesorios de computacion</a></li>
      </ul>
    </div>

    <div>
      <h2 class="text-sm font-bold uppercase tracking-wider text-white">Atencion y contacto</h2>
      <ul class="mt-4 space-y-2.5 text-sm text-slate-300">
        <li>Ubicacion: La Paz, Bolivia (envios a nivel nacional)</li>
        <li>Horario: Lunes a Viernes de 8:30 a 18:30 | Sabados de 9:00 a 13:00</li>
        <li>Modalidad: Cotizaciones rapidas por WhatsApp para empresas e instituciones</li>
      </ul>
      <div class="mt-5 flex flex-wrap gap-3">
        <a
          href={whatsappDirect}
          target="_blank"
          rel="noopener noreferrer"
          class="inline-flex items-center justify-center rounded-full bg-[#00B87C] hover:bg-[#009E69] text-white text-sm font-semibold px-5 py-2.5 transition"
        >
          Pedir informacion
        </a>
        <a
          href={withBase(base, 'cotizacion/')}
          class="inline-flex items-center justify-center rounded-full border border-slate-500 hover:border-white text-white text-sm font-semibold px-5 py-2.5 transition"
        >
          Ver mi consulta
        </a>
      </div>
    </div>
  </div>

  <div class="border-t border-white/10">
    <div class="max-w-7xl mx-auto px-4 sm:px-6 py-5 flex flex-col sm:flex-row items-center justify-between gap-2 text-xs text-slate-400">
      <p>Gema Prix (gemaprix) - Catalogo oficial de cotizaciones corporativas.</p>
      <p>Todos los productos cuentan con respaldo y facturacion legal.</p>
    </div>
  </div>
</footer>
""",
    "src/components/CatalogBrowser.tsx": r"""import { useEffect, useMemo, useRef, useState } from 'react';
import {
  ChevronLeft,
  ChevronRight,
  FileText,
  LayoutGrid,
  Monitor,
  Package,
  PenTool,
  Printer,
  RotateCcw,
  Search,
  SlidersHorizontal,
  Sparkles,
  X
} from 'lucide-react';
import {
  type CatalogProduct,
  CATEGORY_LABELS,
  DEFAULT_FILTERS,
  getProductAccent,
  getSavedFilters,
  getShortDescription,
  MAIN_CATEGORIES,
  saveFilters,
  type SavedFilters,
  subscribeFilters,
  withBase
} from '../lib/store';

interface Props {
  products: CatalogProduct[];
  base: string;
}

const ITEMS_PER_PAGE = 24;

function CategoryIcon({ category }: { category: string }) {
  const cls = 'w-4 h-4 shrink-0';
  if (category === 'Toners y Tintas') return <Printer className={cls} />;
  if (category === 'Limpieza') return <Sparkles className={cls} />;
  if (category === 'Papel') return <FileText className={cls} />;
  if (category === 'Material de Escritorio') return <PenTool className={cls} />;
  if (category === 'Material de Computacion') return <Monitor className={cls} />;
  return <LayoutGrid className={cls} />;
}

function ProductImage({ src, alt, brand, sku }: { src: string; alt: string; brand: string; sku: string }) {
  const [failed, setFailed] = useState(false);

  if (!src || failed) {
    return (
      <div className="w-full h-full flex flex-col items-center justify-center bg-slate-50 rounded-xl p-4 text-center border border-slate-100">
        <Package className="w-9 h-9 text-slate-300 mb-2" />
        <span className="text-xs font-bold text-[#072133] uppercase tracking-wide">{brand}</span>
        <span className="text-[11px] font-mono text-slate-500 mt-0.5">{sku}</span>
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
      className="w-full h-full object-contain transition duration-300 group-hover:scale-[1.04]"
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

export default function CatalogBrowser({ products, base }: Props) {
  const [filters, setFilters] = useState<SavedFilters>(DEFAULT_FILTERS);
  const [hydrated, setHydrated] = useState(false);
  const [mobileFiltersOpen, setMobileFiltersOpen] = useState(false);
  const catalogTopRef = useRef<HTMLDivElement | null>(null);

  useEffect(() => {
    setFilters(getSavedFilters());
    setHydrated(true);
    return subscribeFilters((updated) => {
      setFilters(updated);
    });
  }, []);

  const updateFilters = (patch: Partial<SavedFilters>, scrollToCatalog = false) => {
    setFilters((prev) => {
      const next: SavedFilters = { ...prev, ...patch };
      saveFilters(next, false);
      return next;
    });
    if (scrollToCatalog && catalogTopRef.current) {
      catalogTopRef.current.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }
  };

  const categoryCounts = useMemo(() => {
    const map: Record<string, number> = { Todos: products.length };
    for (const p of products) {
      map[p.categoria] = (map[p.categoria] || 0) + 1;
    }
    return map;
  }, [products]);

  const scopedByCategory = useMemo(() => {
    if (filters.categoria === 'Todos') return products;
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
    const term = filters.busqueda.trim().toLowerCase();
    return products.filter((p) => {
      if (filters.categoria !== 'Todos' && p.categoria !== filters.categoria) return false;
      if (filters.subcategoria !== 'Todas' && p.subcategoria !== filters.subcategoria) return false;
      if (filters.marca !== 'Todas' && p.marca !== filters.marca) return false;
      if (filters.color !== 'Todos' && getProductAccent(p).colorKey !== filters.color) return false;
      if (term) {
        const haystack = `${p.nombre} ${p.sku} ${p.marca} ${p.categoria} ${p.subcategoria} ${p.tags.join(' ')}`.toLowerCase();
        if (!haystack.includes(term)) return false;
      }
      return true;
    });
  }, [products, filters]);

  const totalPages = Math.max(1, Math.ceil(filteredProducts.length / ITEMS_PER_PAGE));
  const safePage = Math.min(Math.max(1, filters.pagina), totalPages);
  const startIndex = (safePage - 1) * ITEMS_PER_PAGE;
  const endIndex = Math.min(startIndex + ITEMS_PER_PAGE, filteredProducts.length);
  const pageProducts = filteredProducts.slice(startIndex, endIndex);

  const activeSecondaryCount =
    (filters.subcategoria !== 'Todas' ? 1 : 0) +
    (filters.marca !== 'Todas' ? 1 : 0) +
    (filters.color !== 'Todos' ? 1 : 0);

  const hasAnyFilter =
    filters.categoria !== 'Todos' ||
    activeSecondaryCount > 0 ||
    filters.busqueda.trim().length > 0;

  const handleResetAll = () => {
    updateFilters({ ...DEFAULT_FILTERS }, true);
  };

  const renderPagination = (position: 'top' | 'bottom') => {
    if (filteredProducts.length === 0) return null;
    const pages = getPageNumbers(safePage, totalPages);

    return (
      <div
        className={`flex flex-col sm:flex-row items-center justify-between gap-3 ${
          position === 'top' ? 'pb-5 border-b border-slate-200/80 mb-6' : 'pt-8 mt-8 border-t border-slate-200/80'
        }`}
      >
        <p className="text-sm text-slate-600">
          Mostrando{' '}
          <span className="font-bold text-[#072133]">
            {startIndex + 1}-{endIndex}
          </span>{' '}
          de <span className="font-bold text-[#072133]">{filteredProducts.length}</span> productos
        </p>

        {totalPages > 1 && (
          <nav aria-label="Paginacion del catalogo" className="flex flex-wrap items-center justify-center gap-1.5">
            <button
              type="button"
              disabled={safePage <= 1}
              onClick={() => updateFilters({ pagina: safePage - 1 }, true)}
              className="inline-flex items-center gap-1 rounded-full border border-slate-200 bg-white px-3.5 py-2 text-sm font-semibold text-[#072133] hover:border-[#00A8C6] hover:text-[#00A8C6] disabled:opacity-40 disabled:pointer-events-none transition cursor-pointer"
            >
              <ChevronLeft className="w-4 h-4" />
              <span>Anterior</span>
            </button>

            {pages.map((entry, idx) =>
              entry === 'ellipsis' ? (
                <span key={`e-${idx}`} className="px-2 text-slate-400 text-sm select-none">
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
              className="inline-flex items-center gap-1 rounded-full border border-slate-200 bg-white px-3.5 py-2 text-sm font-semibold text-[#072133] hover:border-[#00A8C6] hover:text-[#00A8C6] disabled:opacity-40 disabled:pointer-events-none transition cursor-pointer"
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
    <section id="catalogo" ref={catalogTopRef} className="scroll-mt-24 py-10 sm:py-14 bg-slate-50/70 border-y border-slate-200/70">
      <div className="max-w-7xl mx-auto px-4 sm:px-6">
        <div className="flex flex-col md:flex-row md:items-end justify-between gap-4 mb-6">
          <div>
            <span className="inline-block rounded-full bg-cyan-50 border border-cyan-200/80 px-3.5 py-1 text-xs font-bold uppercase tracking-wider text-[#0089A3]">
              Catalogo general para cotizaciones
            </span>
            <h2 className="mt-2.5 text-2xl sm:text-3xl font-extrabold text-[#072133] tracking-tight">
              Explora nuestras 5 lineas de productos
            </h2>
          </div>
          {hasAnyFilter && (
            <button
              type="button"
              onClick={handleResetAll}
              className="self-start md:self-auto inline-flex items-center gap-2 rounded-full border border-slate-300 bg-white hover:border-[#072133] hover:bg-[#072133] hover:text-white px-4 py-2.5 text-sm font-semibold text-[#072133] transition cursor-pointer"
            >
              <RotateCcw className="w-4 h-4" />
              Quitar filtros
            </button>
          )}
        </div>

        <div className="flex flex-wrap gap-2.5 mb-6" role="tablist" aria-label="Categorias principales">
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
                className={`inline-flex items-center gap-2 rounded-full px-4 sm:px-5 py-2.5 sm:py-3 text-sm font-semibold border transition cursor-pointer ${
                  isActive
                    ? 'bg-[#00B87C] text-white border-[#00B87C] shadow-md shadow-emerald-600/20'
                    : 'bg-white text-[#072133] border-slate-200 hover:border-[#00A8C6] hover:bg-cyan-50/60 hover:text-[#0089A3]'
                }`}
              >
                <CategoryIcon category={cat} />
                <span>{CATEGORY_LABELS[cat] || cat}</span>
                <span
                  className={`inline-flex items-center justify-center rounded-full px-2 py-0.5 text-xs font-bold ${
                    isActive ? 'bg-white/20 text-white' : 'bg-slate-100 text-slate-600'
                  }`}
                >
                  {categoryCounts[cat] || 0}
                </span>
              </button>
            );
          })}
        </div>

        <div className="bg-white rounded-2xl border border-slate-200/90 p-4 sm:p-5 mb-6 shadow-xs">
          <div className="flex flex-col lg:flex-row items-stretch lg:items-center gap-3">
            <div className="relative flex-1">
              <Search className="w-4 h-4 text-slate-400 absolute left-4 top-1/2 -translate-y-1/2 pointer-events-none" />
              <input
                type="text"
                value={filters.busqueda}
                onChange={(e) => updateFilters({ busqueda: e.target.value, pagina: 1 })}
                placeholder="Filtrar por nombre, tipo de producto, marca o codigo SKU..."
                aria-label="Filtrar catalogo"
                className="w-full rounded-full border border-slate-200 bg-slate-50 pl-11 pr-10 py-3 text-sm text-[#072133] placeholder:text-slate-400 focus:bg-white focus:border-[#00A8C6] focus:outline-none focus:ring-2 focus:ring-[#00A8C6]/15 transition"
              />
              {filters.busqueda && (
                <button
                  type="button"
                  onClick={() => updateFilters({ busqueda: '', pagina: 1 })}
                  aria-label="Limpiar busqueda"
                  className="absolute right-3 top-1/2 -translate-y-1/2 p-1.5 rounded-full text-slate-400 hover:text-[#072133] hover:bg-slate-100 cursor-pointer"
                >
                  <X className="w-4 h-4" />
                </button>
              )}
            </div>

            <button
              type="button"
              onClick={() => setMobileFiltersOpen(!mobileFiltersOpen)}
              className="lg:hidden inline-flex items-center justify-center gap-2 rounded-full border border-slate-200 bg-slate-50 px-5 py-3 text-sm font-semibold text-[#072133]"
            >
              <SlidersHorizontal className="w-4 h-4 text-[#00A8C6]" />
              <span>Filtros avanzados</span>
              {activeSecondaryCount > 0 && (
                <span className="inline-flex items-center justify-center w-5 h-5 rounded-full bg-[#00B87C] text-white text-xs font-bold">
                  {activeSecondaryCount}
                </span>
              )}
            </button>

            <div className={`${mobileFiltersOpen ? 'grid' : 'hidden'} lg:grid grid-cols-1 sm:grid-cols-3 gap-3 lg:w-auto`}>
              <select
                value={filters.subcategoria}
                onChange={(e) => updateFilters({ subcategoria: e.target.value, pagina: 1 })}
                aria-label="Filtrar por tipo o linea"
                className="rounded-full border border-slate-200 bg-slate-50 px-4 py-3 text-sm font-medium text-[#072133] focus:bg-white focus:border-[#00A8C6] focus:outline-none cursor-pointer"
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
                className="rounded-full border border-slate-200 bg-slate-50 px-4 py-3 text-sm font-medium text-[#072133] focus:bg-white focus:border-[#00A8C6] focus:outline-none cursor-pointer"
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
                className="rounded-full border border-slate-200 bg-slate-50 px-4 py-3 text-sm font-medium text-[#072133] focus:bg-white focus:border-[#00A8C6] focus:outline-none cursor-pointer"
              >
                {colors.map((c) => (
                  <option key={c} value={c}>
                    {c === 'Todos' ? 'Color: Todos' : c}
                  </option>
                ))}
              </select>
            </div>
          </div>
        </div>

        {renderPagination('top')}

        {!hydrated ? (
          <div className="grid grid-cols-1 min-[380px]:grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-4 sm:gap-5">
            {Array.from({ length: 8 }).map((_, i) => (
              <div key={i} className="bg-white rounded-2xl border border-slate-200 p-4 animate-pulse">
                <div className="aspect-square rounded-xl bg-slate-100 mb-4" />
                <div className="h-4 bg-slate-100 rounded w-3/4 mb-2" />
                <div className="h-3 bg-slate-100 rounded w-full mb-4" />
                <div className="h-10 bg-slate-100 rounded-full w-full" />
              </div>
            ))}
          </div>
        ) : pageProducts.length === 0 ? (
          <div className="bg-white rounded-3xl border border-slate-200 p-10 text-center max-w-xl mx-auto my-8">
            <Package className="w-12 h-12 text-slate-300 mx-auto mb-3" />
            <h3 className="text-lg font-bold text-[#072133]">No encontramos coincidencias</h3>
            <p className="mt-1.5 text-sm text-slate-600">
              Prueba con otro termino o limpia los filtros activos para explorar todo el catalogo disponible.
            </p>
            <button
              type="button"
              onClick={handleResetAll}
              className="mt-5 inline-flex items-center gap-2 rounded-full bg-[#00B87C] hover:bg-[#009E69] text-white font-semibold px-6 py-3 text-sm transition cursor-pointer"
            >
              <RotateCcw className="w-4 h-4" />
              Ver todos los productos
            </button>
          </div>
        ) : (
          <div className="grid grid-cols-1 min-[380px]:grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-3.5 sm:gap-5">
            {pageProducts.map((product) => {
              const accent = getProductAccent(product);
              const imgSrc = product.imagen ? withBase(base, product.imagen) : '';
              const detailHref = withBase(base, `producto/${product.slug}/`);

              return (
                <article
                  key={product.slug}
                  style={{ borderTopWidth: '4px', borderTopColor: accent.borderHex }}
                  className="group bg-white rounded-2xl border border-slate-200/90 shadow-xs hover:shadow-md hover:border-slate-300 transition flex flex-col overflow-hidden"
                >
                  <a
                    href={detailHref}
                    onClick={() => saveFilters({ ...filters, pagina: safePage }, false)}
                    className="block aspect-square w-full bg-white p-4 sm:p-5 border-b border-slate-100"
                  >
                    <ProductImage
                      src={imgSrc}
                      alt={`${product.nombre} ${product.marca}`}
                      brand={product.marca}
                      sku={product.sku}
                    />
                  </a>

                  <div className="p-3.5 sm:p-4 flex flex-col flex-1">
                    <a
                      href={detailHref}
                      onClick={() => saveFilters({ ...filters, pagina: safePage }, false)}
                      className="text-sm sm:text-[15px] font-bold text-[#072133] hover:text-[#0089A3] leading-snug line-clamp-2 transition"
                    >
                      {product.nombre}
                    </a>

                    <p className="mt-1.5 text-xs sm:text-sm text-slate-600 leading-relaxed line-clamp-2">
                      {getShortDescription(product)}
                    </p>

                    <div className="mt-3 pt-3 border-t border-slate-100 flex flex-wrap items-center gap-1.5 text-[11px] sm:text-xs">
                      <span className="inline-flex items-center gap-1.5 rounded-full bg-slate-100 px-2.5 py-1 font-semibold text-[#072133]">
                        <span
                          className="w-2.5 h-2.5 rounded-full border border-slate-300/60 shrink-0"
                          style={{ backgroundColor: accent.dotHex }}
                        />
                        {accent.colorLabel}
                      </span>
                      <span className="rounded-full bg-slate-100 px-2.5 py-1 font-medium text-slate-700">
                        {product.marca}
                      </span>
                      <span className="rounded-full bg-cyan-50 px-2.5 py-1 font-medium text-[#0089A3]">
                        {product.subcategoria}
                      </span>
                    </div>

                    <div className="mt-auto pt-4">
                      <a
                        href={detailHref}
                        onClick={() => saveFilters({ ...filters, pagina: safePage }, false)}
                        className="w-full min-h-11 inline-flex items-center justify-center rounded-full bg-[#072133] hover:bg-[#00B87C] text-white text-xs sm:text-sm font-semibold px-4 py-2.5 transition"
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
    <div className="max-w-7xl mx-auto px-4 sm:px-6 py-8 sm:py-12">
      <div className="flex flex-wrap items-center justify-between gap-4 pb-6 mb-8 border-b border-slate-200/80">
        <nav aria-label="Ruta de navegacion" className="flex flex-wrap items-center gap-1.5 text-xs sm:text-sm text-slate-500">
          <a href={withBase(base, '#catalogo')} className="hover:text-[#072133] font-medium">
            Inicio
          </a>
          <span>/</span>
          <a
            href={withBase(base, '#catalogo')}
            onClick={() => handleCategoryClick(product.categoria)}
            className="hover:text-[#072133] font-medium"
          >
            {product.categoria}
          </a>
          <span>/</span>
          <a
            href={withBase(base, '#catalogo')}
            onClick={() => handleCategoryClick(product.categoria, product.subcategoria)}
            className="hover:text-[#072133] font-medium"
          >
            {product.subcategoria}
          </a>
          <span>/</span>
          <span className="text-[#072133] font-semibold line-clamp-1">{product.nombre}</span>
        </nav>

        <div className="flex items-center gap-2">
          {prevProduct && (
            <a
              href={withBase(base, `producto/${prevProduct.slug}/`)}
              title={prevProduct.nombre}
              className="inline-flex items-center justify-center w-10 h-10 rounded-full border border-slate-200 text-[#072133] hover:border-[#00A8C6] hover:text-[#00A8C6] transition"
            >
              <ChevronLeft className="w-4 h-4" />
            </a>
          )}
          <a
            href={withBase(base, '#catalogo')}
            title="Volver al catalogo con tus filtros guardados"
            className="inline-flex items-center justify-center w-10 h-10 rounded-full border border-slate-200 text-[#072133] hover:border-[#00B87C] hover:text-[#00B87C] transition"
          >
            <LayoutGrid className="w-4 h-4" />
          </a>
          {nextProduct && (
            <a
              href={withBase(base, `producto/${nextProduct.slug}/`)}
              title={nextProduct.nombre}
              className="inline-flex items-center justify-center w-10 h-10 rounded-full border border-slate-200 text-[#072133] hover:border-[#00A8C6] hover:text-[#00A8C6] transition"
            >
              <ChevronRight className="w-4 h-4" />
            </a>
          )}
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-8 lg:gap-12 items-start">
        <div className="lg:col-span-6">
          <div
            style={{ borderTopWidth: '5px', borderTopColor: accent.borderHex }}
            className="relative aspect-square w-full bg-white rounded-3xl border border-slate-200 p-6 sm:p-10 flex items-center justify-center shadow-xs"
          >
            {!imgSrc || imgFailed ? (
              <div className="flex flex-col items-center justify-center text-center p-6">
                <Package className="w-16 h-16 text-slate-300 mb-3" />
                <span className="text-base font-bold text-[#072133] uppercase">{product.marca}</span>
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
                  className="absolute bottom-4 left-4 inline-flex items-center justify-center w-11 h-11 rounded-full bg-white border border-slate-200 text-[#072133] hover:border-[#00A8C6] hover:text-[#00A8C6] shadow-sm transition cursor-pointer"
                >
                  <Maximize2 className="w-4 h-4" />
                </button>
              </>
            )}
          </div>
        </div>

        <div className="lg:col-span-6">
          <div className="flex flex-wrap items-center gap-2 mb-4">
            <span className="rounded-full bg-[#072133] text-white px-3.5 py-1 text-xs font-bold uppercase tracking-wide">
              {product.marca}
            </span>
            <span className="rounded-full bg-emerald-50 border border-emerald-200 text-emerald-800 px-3.5 py-1 text-xs font-semibold">
              {product.condicion}
            </span>
            <span className="inline-flex items-center gap-1.5 rounded-full bg-slate-100 text-[#072133] px-3.5 py-1 text-xs font-semibold">
              <span
                className="w-2.5 h-2.5 rounded-full border border-slate-300"
                style={{ backgroundColor: accent.dotHex }}
              />
              {accent.colorLabel}
            </span>
          </div>

          <h1 className="text-2xl sm:text-3xl lg:text-4xl font-extrabold text-[#072133] tracking-tight leading-tight">
            {product.nombre}
          </h1>

          <p className="mt-4 text-base text-slate-600 leading-relaxed">
            {product.descripcion}
          </p>

          <div className="mt-6 space-y-2.5 text-sm text-slate-700">
            <div className="flex items-center gap-2.5">
              <CheckCircle2 className="w-4 h-4 text-[#00B87C] shrink-0" />
              <span>Disponible para cotizacion corporativa e institucional</span>
            </div>
            <div className="flex items-center gap-2.5">
              <CheckCircle2 className="w-4 h-4 text-[#00B87C] shrink-0" />
              <span>Todos los productos incluyen facturacion con IVA</span>
            </div>
            <div className="flex items-center gap-2.5">
              <CheckCircle2 className="w-4 h-4 text-[#00B87C] shrink-0" />
              <span>Atencion en La Paz y envios coordinados a toda Bolivia</span>
            </div>
          </div>

          <div className="mt-7 p-5 bg-slate-50 rounded-2xl border border-slate-200/80">
            <label htmlFor="cantidad-producto" className="block text-xs font-bold uppercase tracking-wider text-slate-500 mb-3">
              Cantidad estimada para cotizar
            </label>

            <div className="flex flex-wrap items-center gap-3">
              <div className="inline-flex items-center rounded-full bg-white border border-slate-300 p-1">
                <button
                  type="button"
                  onClick={() => setQty((q) => Math.max(1, q - 1))}
                  aria-label="Disminuir cantidad"
                  className="w-10 h-10 rounded-full inline-flex items-center justify-center text-[#072133] hover:bg-slate-100 transition cursor-pointer"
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
                  className="w-16 text-center text-base font-bold text-[#072133] focus:outline-none"
                />
                <button
                  type="button"
                  onClick={() => setQty((q) => Math.min(9999, q + 1))}
                  aria-label="Aumentar cantidad"
                  className="w-10 h-10 rounded-full inline-flex items-center justify-center text-[#072133] hover:bg-slate-100 transition cursor-pointer"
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
                    className="rounded-full bg-white border border-slate-200 hover:border-[#00A8C6] hover:text-[#0089A3] px-3.5 py-2 text-xs font-bold text-[#072133] transition cursor-pointer"
                  >
                    +{inc}
                  </button>
                ))}
              </div>
            </div>

            <div className="mt-5 flex flex-col sm:flex-row gap-3">
              <button
                type="button"
                onClick={handleAdd}
                className="flex-1 min-h-12 inline-flex items-center justify-center gap-2 rounded-full bg-[#00B87C] hover:bg-[#009E69] text-white font-bold text-sm px-6 py-3 shadow-sm shadow-emerald-600/20 transition cursor-pointer"
              >
                <ClipboardPlus className="w-4 h-4" />
                <span>Agregar a mi consulta</span>
              </button>

              <a
                href={buildSingleProductWhatsAppUrl(product, qty)}
                target="_blank"
                rel="noopener noreferrer"
                className="min-h-12 inline-flex items-center justify-center gap-2 rounded-full border-2 border-[#072133] bg-white hover:bg-[#072133] text-[#072133] hover:text-white font-bold text-sm px-6 py-3 transition"
              >
                <MessageCircle className="w-4 h-4" />
                <span>Pedir informacion</span>
              </a>
            </div>

            {added && (
              <div className="mt-4 p-4 rounded-2xl bg-emerald-50 border border-emerald-200">
                <p className="text-sm font-bold text-emerald-900">
                  Producto agregado a tu lista de consulta ({qty} {qty === 1 ? 'unidad' : 'unidades'}).
                </p>
                <p className="text-xs text-emerald-800 mt-0.5">
                  Puedes seguir agregando mas articulos manteniendo tu busqueda anterior o enviar tu cotizacion ahora.
                </p>
                <div className="mt-3 flex flex-wrap gap-2.5">
                  <a
                    href={withBase(base, '#catalogo')}
                    className="inline-flex items-center gap-1.5 rounded-full bg-white border border-emerald-300 hover:border-[#072133] text-[#072133] font-semibold text-xs sm:text-sm px-4 py-2.5 transition"
                  >
                    <ArrowLeft className="w-4 h-4" />
                    Seguir consultando productos
                  </a>
                  <a
                    href={withBase(base, 'cotizacion/')}
                    className="inline-flex items-center gap-1.5 rounded-full bg-[#072133] hover:bg-[#00B87C] text-white font-semibold text-xs sm:text-sm px-4 py-2.5 transition"
                  >
                    Finalizar y enviar por WhatsApp
                  </a>
                </div>
              </div>
            )}
          </div>

          <div className="mt-6 pt-6 border-t border-slate-200 flex flex-wrap gap-x-8 gap-y-2 text-sm text-slate-600">
            <div>
              <span className="font-bold text-[#072133]">SKU:</span>{' '}
              <span className="font-mono text-slate-700">{product.sku}</span>
            </div>
            <div>
              <span className="font-bold text-[#072133]">Categoria:</span> {product.categoria}
            </div>
            <div>
              <span className="font-bold text-[#072133]">Linea:</span> {product.subcategoria}
            </div>
          </div>

          <div className="mt-6">
            <a
              href={withBase(base, '#catalogo')}
              className="inline-flex items-center gap-2 text-sm font-semibold text-[#0089A3] hover:text-[#072133] transition"
            >
              <ArrowLeft className="w-4 h-4" />
              Volver al catalogo conservando mi busqueda
            </a>
          </div>
        </div>
      </div>

      <section className="mt-14 pt-10 border-t border-slate-200">
        <h2 className="text-xl sm:text-2xl font-extrabold text-[#072133] mb-5">
          Especificaciones y detalles del producto
        </h2>
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
          {product.especificaciones.map((spec) => (
            <div
              key={spec.clave}
              className="rounded-2xl bg-slate-50 border border-slate-200/80 p-4"
            >
              <span className="block text-xs font-bold uppercase tracking-wider text-slate-500">
                {spec.clave}
              </span>
              <span className="mt-1 block text-sm sm:text-base font-semibold text-[#072133]">
                {spec.valor}
              </span>
            </div>
          ))}
        </div>
      </section>

      {relatedProducts.length > 0 && (
        <section className="mt-14 pt-10 border-t border-slate-200">
          <div className="flex items-center justify-between gap-4 mb-6">
            <h2 className="text-xl sm:text-2xl font-extrabold text-[#072133]">
              Productos relacionados
            </h2>
            <a
              href={withBase(base, '#catalogo')}
              onClick={() => handleCategoryClick(product.categoria)}
              className="text-sm font-semibold text-[#0089A3] hover:text-[#072133]"
            >
              Ver toda la categoria
            </a>
          </div>

          <div className="grid grid-cols-1 min-[380px]:grid-cols-2 lg:grid-cols-4 gap-4 sm:gap-5">
            {relatedProducts.map((rel) => {
              const relAccent = getProductAccent(rel);
              const relImg = rel.imagen ? withBase(base, rel.imagen) : '';
              const relHref = withBase(base, `producto/${rel.slug}/`);
              return (
                <article
                  key={rel.slug}
                  style={{ borderTopWidth: '4px', borderTopColor: relAccent.borderHex }}
                  className="bg-white rounded-2xl border border-slate-200 shadow-xs hover:shadow-md transition flex flex-col overflow-hidden"
                >
                  <a
                    href={relHref}
                    className="aspect-square bg-white p-4 flex items-center justify-center border-b border-slate-100"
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
                        <Package className="w-8 h-8 text-slate-300 mx-auto mb-1" />
                        <span className="text-xs font-mono text-slate-500">{rel.sku}</span>
                      </div>
                    )}
                  </a>
                  <div className="p-4 flex flex-col flex-1">
                    <a
                      href={relHref}
                      className="text-sm font-bold text-[#072133] hover:text-[#0089A3] line-clamp-2"
                    >
                      {rel.nombre}
                    </a>
                    <p className="mt-1.5 text-xs text-slate-600 line-clamp-2">
                      {getShortDescription(rel)}
                    </p>
                    <div className="mt-auto pt-4">
                      <a
                        href={relHref}
                        className="w-full min-h-10 inline-flex items-center justify-center rounded-full bg-[#072133] hover:bg-[#00B87C] text-white text-xs font-semibold px-4 py-2 transition"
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
          className="fixed inset-0 z-50 bg-[#072133]/85 backdrop-blur-xs flex items-center justify-center p-4"
        >
          <button
            type="button"
            onClick={() => setLightboxOpen(false)}
            aria-label="Cerrar vista ampliada"
            className="absolute top-5 right-5 w-11 h-11 rounded-full bg-white text-[#072133] inline-flex items-center justify-center shadow-lg cursor-pointer"
          >
            <X className="w-5 h-5" />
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
  'Potosi',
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
      'CONSULTA DE COTIZACION - GEMA PRIX',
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
      <div className="max-w-3xl mx-auto px-4 sm:px-6 py-16 text-center">
        <div className="bg-slate-50 rounded-3xl border border-slate-200 p-10">
          <ClipboardList className="w-12 h-12 text-slate-300 mx-auto mb-4" />
          <h1 className="text-2xl font-extrabold text-[#072133]">Tu lista de consulta esta vacia</h1>
          <p className="mt-2 text-sm sm:text-base text-slate-600">
            Explora nuestro catalogo de toners, tintas, limpieza, papel, escritorio y computacion para armar tu solicitud de cotizacion.
          </p>
          <a
            href={withBase(base, '#catalogo')}
            className="mt-6 inline-flex items-center gap-2 rounded-full bg-[#00B87C] hover:bg-[#009E69] text-white font-bold text-sm px-6 py-3.5 transition"
          >
            <ArrowLeft className="w-4 h-4" />
            Explorar el catalogo
          </a>
        </div>
      </div>
    );
  }

  const whatsappUrl = buildWhatsAppUrl(items, { nombre, empresa, ciudad, notas });

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 py-10 sm:py-12">
      <div className="flex flex-wrap items-center justify-between gap-4 mb-8">
        <div>
          <span className="inline-block rounded-full bg-emerald-50 border border-emerald-200 px-3.5 py-1 text-xs font-bold uppercase tracking-wider text-emerald-800">
            Resumen de cotizacion
          </span>
          <h1 className="mt-2 text-2xl sm:text-3xl font-extrabold text-[#072133]">
            Tu lista de consulta ({items.length} {items.length === 1 ? 'producto' : 'productos'})
          </h1>
        </div>
        <div className="flex flex-wrap items-center gap-2.5">
          <a
            href={withBase(base, '#catalogo')}
            className="inline-flex items-center gap-2 rounded-full border border-slate-300 bg-white hover:border-[#072133] px-4 py-2.5 text-sm font-semibold text-[#072133] transition"
          >
            <ArrowLeft className="w-4 h-4" />
            Seguir consultando productos
          </a>
          <button
            type="button"
            onClick={() => clearQuote()}
            className="inline-flex items-center gap-2 rounded-full border border-rose-200 bg-rose-50 hover:bg-rose-100 px-4 py-2.5 text-sm font-semibold text-rose-700 transition cursor-pointer"
          >
            <Trash2 className="w-4 h-4" />
            Vaciar lista
          </button>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-8 items-start">
        <div className="lg:col-span-7 space-y-3.5">
          {items.map((item) => {
            const imgSrc = item.imagen ? withBase(base, item.imagen) : '';
            return (
              <div
                key={item.slug}
                className="bg-white rounded-2xl border border-slate-200 p-4 flex flex-col sm:flex-row sm:items-center gap-4 shadow-xs"
              >
                <a
                  href={withBase(base, `producto/${item.slug}/`)}
                  className="w-20 h-20 rounded-xl bg-slate-50 border border-slate-100 p-2 shrink-0 flex items-center justify-center"
                >
                  {imgSrc ? (
                    <img src={imgSrc} alt={item.nombre} className="w-full h-full object-contain" />
                  ) : (
                    <Package className="w-7 h-7 text-slate-300" />
                  )}
                </a>

                <div className="flex-1 min-w-0">
                  <a
                    href={withBase(base, `producto/${item.slug}/`)}
                    className="text-sm sm:text-base font-bold text-[#072133] hover:text-[#0089A3] line-clamp-2"
                  >
                    {item.nombre}
                  </a>
                  <div className="mt-1 flex flex-wrap items-center gap-2 text-xs text-slate-500">
                    <span className="font-mono font-semibold text-slate-700">{item.sku}</span>
                    <span>-</span>
                    <span>{item.marca}</span>
                    <span>-</span>
                    <span>{item.categoria}</span>
                  </div>
                </div>

                <div className="flex items-center justify-between sm:justify-end gap-3 shrink-0">
                  <div className="inline-flex items-center rounded-full border border-slate-300 bg-slate-50 p-1">
                    <button
                      type="button"
                      onClick={() => updateQuoteQty(item.slug, item.cantidad - 1)}
                      aria-label="Restar unidad"
                      className="w-8 h-8 rounded-full inline-flex items-center justify-center text-[#072133] hover:bg-white cursor-pointer"
                    >
                      <Minus className="w-3.5 h-3.5" />
                    </button>
                    <input
                      type="number"
                      min={1}
                      max={9999}
                      value={item.cantidad}
                      onChange={(e) => updateQuoteQty(item.slug, parseInt(e.target.value, 10) || 1)}
                      className="w-12 text-center text-sm font-bold text-[#072133] bg-transparent focus:outline-none"
                    />
                    <button
                      type="button"
                      onClick={() => updateQuoteQty(item.slug, item.cantidad + 1)}
                      aria-label="Sumar unidad"
                      className="w-8 h-8 rounded-full inline-flex items-center justify-center text-[#072133] hover:bg-white cursor-pointer"
                    >
                      <Plus className="w-3.5 h-3.5" />
                    </button>
                  </div>

                  <button
                    type="button"
                    onClick={() => removeFromQuote(item.slug)}
                    aria-label="Quitar producto"
                    className="w-9 h-9 rounded-full inline-flex items-center justify-center text-slate-400 hover:text-rose-600 hover:bg-rose-50 transition cursor-pointer"
                  >
                    <Trash2 className="w-4 h-4" />
                  </button>
                </div>
              </div>
            );
          })}
        </div>

        <aside className="lg:col-span-5 bg-slate-50 rounded-3xl border border-slate-200 p-6 sm:p-7">
          <h2 className="text-lg font-extrabold text-[#072133]">Datos para enviar tu cotizacion</h2>
          <p className="mt-1 text-xs sm:text-sm text-slate-600">
            Completa tus datos opcionales y enviaremos el detalle ordenado directamente a nuestro WhatsApp de atencion.
          </p>

          <div className="mt-5 space-y-3.5">
            <div>
              <label htmlFor="q-nombre" className="block text-xs font-bold text-slate-600 mb-1.5">
                Nombre de contacto
              </label>
              <input
                id="q-nombre"
                type="text"
                value={nombre}
                onChange={(e) => setNombre(e.target.value)}
                placeholder="Ej. Lic. Carlos Mendoza"
                className="w-full rounded-xl border border-slate-200 bg-white px-4 py-3 text-sm text-[#072133] focus:border-[#00A8C6] focus:outline-none"
              />
            </div>

            <div>
              <label htmlFor="q-empresa" className="block text-xs font-bold text-slate-600 mb-1.5">
                Empresa, hospital o institucion
              </label>
              <input
                id="q-empresa"
                type="text"
                value={empresa}
                onChange={(e) => setEmpresa(e.target.value)}
                placeholder="Ej. Clinica Central / Consultora"
                className="w-full rounded-xl border border-slate-200 bg-white px-4 py-3 text-sm text-[#072133] focus:border-[#00A8C6] focus:outline-none"
              />
            </div>

            <div>
              <label htmlFor="q-ciudad" className="block text-xs font-bold text-slate-600 mb-1.5">
                Ciudad de entrega
              </label>
              <select
                id="q-ciudad"
                value={ciudad}
                onChange={(e) => setCiudad(e.target.value)}
                className="w-full rounded-xl border border-slate-200 bg-white px-4 py-3 text-sm text-[#072133] focus:border-[#00A8C6] focus:outline-none"
              >
                {CIUDADES.map((c) => (
                  <option key={c} value={c}>
                    {c}
                  </option>
                ))}
              </select>
            </div>

            <div>
              <label htmlFor="q-notas" className="block text-xs font-bold text-slate-600 mb-1.5">
                Observaciones adicionales
              </label>
              <textarea
                id="q-notas"
                rows={3}
                value={notas}
                onChange={(e) => setNotas(e.target.value)}
                placeholder="Ej. Requerimos proforma con NIT o entrega urgente"
                className="w-full rounded-xl border border-slate-200 bg-white px-4 py-3 text-sm text-[#072133] focus:border-[#00A8C6] focus:outline-none"
              />
            </div>
          </div>

          <div className="mt-6 pt-5 border-t border-slate-200 flex items-center justify-between text-sm">
            <span className="text-slate-600">Total acumulado</span>
            <span className="font-extrabold text-[#072133]">
              {items.length} refs / {totalUnidades} unidades
            </span>
          </div>

          <div className="mt-5 space-y-3">
            <a
              href={whatsappUrl}
              target="_blank"
              rel="noopener noreferrer"
              className="w-full min-h-12 inline-flex items-center justify-center gap-2 rounded-full bg-[#00B87C] hover:bg-[#009E69] text-white font-bold text-sm px-6 py-3.5 shadow-md shadow-emerald-600/20 transition"
            >
              <MessageCircle className="w-5 h-5" />
              <span>Enviar consulta por WhatsApp</span>
            </a>

            <button
              type="button"
              onClick={handleCopy}
              className="w-full min-h-11 inline-flex items-center justify-center gap-2 rounded-full border border-slate-300 bg-white hover:border-[#072133] text-[#072133] font-semibold text-sm px-5 py-2.5 transition cursor-pointer"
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
    "src/pages/index.astro": r"""---
import BaseLayout from '../layouts/BaseLayout.astro';
import Navbar from '../components/Navbar';
import CatalogBrowser from '../components/CatalogBrowser';
import Footer from '../components/Footer.astro';
import FloatingWhatsApp from '../components/FloatingWhatsApp';
import catalogoData from '../data/catalogo.json';
import { type CatalogProduct, withBase } from '../lib/store';

const base = import.meta.env.BASE_URL;
const products = catalogoData as CatalogProduct[];
---

<BaseLayout
  title="Gema Prix (gemaprix) | Toners, Tintas, Papel, Limpieza y Computacion en Bolivia"
  description="Gema Prix (gemaprix): catalogo corporativo en Bolivia para cotizar toners, tintas, insumos de limpieza institucional y hospitalaria, papel bond, material de escritorio y computacion."
  canonicalPath=""
>
  <Navbar client:load base={base} activePath="inicio" />

  <main>
    <section id="nosotros" class="bg-white py-10 sm:py-14">
      <div class="max-w-7xl mx-auto px-4 sm:px-6">
        <div class="grid grid-cols-1 lg:grid-cols-12 gap-8 items-center">
          <div class="lg:col-span-7">
            <span class="inline-block rounded-full bg-emerald-50 border border-emerald-200 px-3.5 py-1 text-xs font-bold uppercase tracking-wider text-emerald-800">
              Gema Prix Bolivia | Proveedor integral
            </span>
            <h1 class="mt-4 text-3xl sm:text-4xl lg:text-5xl font-extrabold text-[#072133] tracking-tight leading-[1.12]">
              Suministros confiables para empresas, hospitales y oficinas en un solo catalogo
            </h1>
            <p class="mt-4 text-base sm:text-lg text-slate-600 leading-relaxed max-w-2xl">
              En <strong class="text-[#072133]">Gema Prix (gemaprix)</strong> reunimos toners, tintas, limpieza institucional, papel, material de escritorio y computacion para que armes tu lista y solicites tu cotizacion rapida por WhatsApp.
            </p>
            <div class="mt-6 flex flex-wrap gap-3">
              <a
                href="#catalogo"
                class="inline-flex items-center justify-center rounded-full bg-[#00B87C] hover:bg-[#009E69] text-white font-bold text-sm px-6 py-3.5 shadow-sm shadow-emerald-600/20 transition"
              >
                Explorar catalogo ({products.length} productos)
              </a>
              <a
                href={withBase(base, 'cotizacion/')}
                class="inline-flex items-center justify-center rounded-full border-2 border-[#072133] text-[#072133] hover:bg-[#072133] hover:text-white font-bold text-sm px-6 py-3.5 transition"
              >
                Ir a mi consulta
              </a>
            </div>
          </div>

          <div class="lg:col-span-5 grid grid-cols-2 gap-3.5">
            <div class="rounded-2xl bg-slate-50 border border-slate-200/80 p-5">
              <p class="text-2xl sm:text-3xl font-extrabold text-[#00B87C]">+290</p>
              <p class="mt-1 text-xs sm:text-sm font-semibold text-[#072133]">Referencias activas</p>
              <p class="mt-0.5 text-xs text-slate-500">Stock comercial en Bolivia</p>
            </div>
            <div class="rounded-2xl bg-slate-50 border border-slate-200/80 p-5">
              <p class="text-2xl sm:text-3xl font-extrabold text-[#00A8C6]">5 Lineas</p>
              <p class="mt-1 text-xs sm:text-sm font-semibold text-[#072133]">Abastecimiento total</p>
              <p class="mt-0.5 text-xs text-slate-500">Oficina, TI y bioseguridad</p>
            </div>
            <div class="rounded-2xl bg-slate-50 border border-slate-200/80 p-5">
              <p class="text-2xl sm:text-3xl font-extrabold text-[#072133]">IVA</p>
              <p class="mt-1 text-xs sm:text-sm font-semibold text-[#072133]">Facturacion legal</p>
              <p class="mt-0.5 text-xs text-slate-500">Respaldo para instituciones</p>
            </div>
            <div class="rounded-2xl bg-slate-50 border border-slate-200/80 p-5">
              <p class="text-2xl sm:text-3xl font-extrabold text-[#00B87C]">24h</p>
              <p class="mt-1 text-xs sm:text-sm font-semibold text-[#072133]">Respuesta agil</p>
              <p class="mt-0.5 text-xs text-slate-500">Proformas por WhatsApp</p>
            </div>
          </div>
        </div>

        <div class="mt-12 grid grid-cols-1 md:grid-cols-3 gap-5">
          <div class="rounded-2xl bg-white border border-slate-200 border-t-4 border-t-[#00B87C] p-6 shadow-xs">
            <h2 class="text-base font-extrabold uppercase tracking-wide text-[#072133]">Mision</h2>
            <p class="mt-2.5 text-sm text-slate-600 leading-relaxed">
              Proveer suministros de impresion, papeleria, computacion y limpieza institucional con calidad garantizada, atencion personalizada y tiempos de respuesta agiles que impulsen la continuidad operativa de cada cliente.
            </p>
          </div>

          <div class="rounded-2xl bg-white border border-slate-200 border-t-4 border-t-[#00A8C6] p-6 shadow-xs">
            <h2 class="text-base font-extrabold uppercase tracking-wide text-[#072133]">Vision</h2>
            <p class="mt-2.5 text-sm text-slate-600 leading-relaxed">
              Consolidarnos como el aliado estrategico referente en Bolivia para el abastecimiento corporativo y hospitalario, destacando por nuestra transparencia, variedad de marcas lideres y servicio confiable a nivel nacional.
            </p>
          </div>

          <div class="rounded-2xl bg-white border border-slate-200 border-t-4 border-t-[#072133] p-6 shadow-xs">
            <h2 class="text-base font-extrabold uppercase tracking-wide text-[#072133]">Experiencia</h2>
            <p class="mt-2.5 text-sm text-slate-600 leading-relaxed">
              Acompañamos a empresas privadas, centros de salud, entidades educativas e instituciones publicas en el suministro periodico de consumibles originales, papeleria y equipamiento con asesoria tecnica en cada pedido.
            </p>
          </div>
        </div>
      </div>
    </section>

    <CatalogBrowser client:load products={products} base={base} />
  </main>

  <Footer base={base} />
  <FloatingWhatsApp client:load base={base} />
</BaseLayout>
""",
    "src/pages/producto/[slug].astro": r"""---
import BaseLayout from '../../layouts/BaseLayout.astro';
import Navbar from '../../components/Navbar';
import ProductDetailClient from '../../components/ProductDetailClient';
import Footer from '../../components/Footer.astro';
import FloatingWhatsApp from '../../components/FloatingWhatsApp';
import catalogoData from '../../data/catalogo.json';
import { type CatalogProduct, withBase } from '../../lib/store';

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
  : `${siteOrigin}${withBase(base, 'assets/logo-gemaprix.png')}`;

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
        name: 'Gema Prix'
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
        name: product.categoria,
        item: `${siteOrigin}${withBase(base, '#catalogo')}`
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
  title={`${product.nombre} (${product.sku}) | Gema Prix Bolivia`}
  description={`Cotiza ${product.nombre} marca ${product.marca} (SKU ${product.sku}) en Gema Prix (gemaprix). ${product.categoria} con facturacion e IVA incluido en Bolivia.`}
  image={product.imagen || 'assets/logo-gemaprix.png'}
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
""",
    "src/pages/cotizacion.astro": r"""---
import BaseLayout from '../layouts/BaseLayout.astro';
import Navbar from '../components/Navbar';
import QuotePageClient from '../components/QuotePageClient';
import Footer from '../components/Footer.astro';

const base = import.meta.env.BASE_URL;
---

<BaseLayout
  title="Mi Consulta y Cotizacion | Gema Prix Bolivia"
  description="Revisa los productos seleccionados en Gema Prix (gemaprix), ajusta cantidades y envia tu solicitud de cotizacion directamente por WhatsApp."
  canonicalPath="cotizacion/"
>
  <Navbar client:load base={base} activePath="cotizacion" />

  <main class="bg-white min-h-[65vh]">
    <QuotePageClient client:load base={base} />
  </main>

  <Footer base={base} />
</BaseLayout>
"""
}

for rel_path, content in FILES.items():
    os.makedirs(os.path.dirname(rel_path), exist_ok=True)
    with open(rel_path, "w", encoding="utf-8", newline="\n") as f:
        f.write(content)
    print(f"Creado: {rel_path}")

print(f"Total: {len(FILES)} archivos escritos correctamente.")