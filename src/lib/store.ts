export interface CatalogProduct {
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

export const LOGO_ASSET = 'assets/logo-gemaprix.jpg';
export const WHATSAPP_NUMBER = '59174463195';

export const SOCIAL_LINKS = [
  { name: 'Facebook', url: '', active: false },
  { name: 'Instagram', url: '', active: false },
  { name: 'TikTok', url: '', active: false },
  { name: 'LinkedIn', url: '', active: false }
];

export const CLIENT_COMPANIES: ClientEntity[] = [
  { nombre: 'Ministerio de la Presidencia', sector: 'Institución Pública', acento: '#18181B' },
  { nombre: 'Órgano Electoral Plurinacional', sector: 'Institución Pública', acento: '#EAB308' },
  { nombre: 'Órgano Judicial', sector: 'Institución Pública', acento: '#DB2777' },
  { nombre: 'Ministerios y Entidades del Estado', sector: 'Sector Gubernamental', acento: '#16A34A' },
  { nombre: 'Empresas Privadas Nacionales', sector: 'Sector Corporativo', acento: '#18181B' },
  { nombre: 'Clínicas y Centros de Salud', sector: 'Sector Hospitalario', acento: '#65A30D' },
  { nombre: 'Instituciones Educativas y Fundaciones', sector: 'Educación y Servicios', acento: '#EAB308' },
  { nombre: 'Envíos a los 9 Departamentos', sector: 'Cobertura Nacional', acento: '#18181B' }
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
    'Artículos de archivo, engrapadoras, escritura, organización y suministros diarios para oficinas y entidades.',
  'Material de Computacion':
    'Cámaras web, mouses, teclados, mousepads, almacenamiento, protección eléctrica y accesorios para PC.'
};

const QUOTE_KEY = 'gemaprix_quote_v3';
const FILTER_KEY = 'gemaprix_filters_v5';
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
    return { colorKey: 'Cian / Azul', colorLabel: 'Cian / Azul', borderHex: '#0284C7', dotHex: '#0284C7' };
  }
  if (/\b(magenta|rojo|roja|rojas|red|rosado)\b/.test(text) || /t6643|ce313|cb543|ce263|cf363/.test(text)) {
    return { colorKey: 'Magenta / Rojo', colorLabel: 'Magenta / Rojo', borderHex: '#DB2777', dotHex: '#DB2777' };
  }
  if (/\b(amarillo|yellow)\b/.test(text) || /t6644|ce312|cb542|ce262|cf362/.test(text)) {
    return { colorKey: 'Amarillo', colorLabel: 'Amarillo', borderHex: '#EAB308', dotHex: '#EAB308' };
  }
  if (/\b(colores|color|tricolor|multicolor)\b/.test(text)) {
    return { colorKey: 'Colores', colorLabel: 'Colores', borderHex: '#16A34A', dotHex: '#16A34A' };
  }
  if (/\b(negro|negra|negras|black)\b/.test(text) || /t6641|ce310|cb540|cf248|t2320|tn-323/.test(text)) {
    return { colorKey: 'Negro', colorLabel: 'Negro', borderHex: '#18181B', dotHex: '#18181B' };
  }
  if (/\b(blanco|blanca|bond|carta|oficio|a4)\b/.test(text)) {
    return { colorKey: 'Blanco', colorLabel: 'Blanco', borderHex: '#D4D4D8', dotHex: '#E4E4E7' };
  }
  if (/\b(verde|green)\b/.test(text)) {
    return { colorKey: 'Verde', colorLabel: 'Verde', borderHex: '#16A34A', dotHex: '#16A34A' };
  }

  return {
    colorKey: 'Estandar',
    colorLabel: 'Estándar',
    borderHex: '#E4E4E7',
    dotHex: '#52525B'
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
    if (parsed.categoria !== 'Todas' && !(MAIN_CATEGORIES as readonly string[]).includes(parsed.categoria)) {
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