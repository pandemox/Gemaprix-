import { type KeyboardEvent, useEffect, useMemo, useRef, useState } from 'react';
import {
  ArrowUpRight,
  Check,
  ChevronDown,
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

type FilterTab = 'tipo' | 'marca' | 'color' | 'orden';

const ITEMS_PER_PAGE = 24;

const SEARCH_PLACEHOLDERS = [
  'Aquí buscas lo que desees...',
  'Tenemos lo que necesitas.....',
  'Prueba buscando algo....'
];

const CATEGORY_BUTTON_STYLE: Record<
  string,
  { active: string; badge: string }
> = {
  'Toners y Tintas': {
    active: 'bg-[#DB2777] border-[#DB2777] text-white shadow-sm',
    badge: 'bg-white/25 text-white'
  },
  Limpieza: {
    active: 'bg-[#16A34A] border-[#16A34A] text-white shadow-sm',
    badge: 'bg-white/25 text-white'
  },
  Papel: {
    active: 'bg-[#FACC15] border-[#FACC15] text-zinc-950 shadow-sm',
    badge: 'bg-zinc-950/15 text-zinc-950'
  },
  'Material de Escritorio': {
    active: 'bg-[#84CC16] border-[#84CC16] text-zinc-950 shadow-sm',
    badge: 'bg-zinc-950/15 text-zinc-950'
  },
  'Material de Computacion': {
    active: 'bg-zinc-900 border-zinc-900 text-white shadow-sm',
    badge: 'bg-[#FACC15] text-zinc-950'
  }
};

const ORDER_OPTIONS: { value: SavedFilters['orden']; label: string }[] = [
  { value: 'seleccion', label: 'Por selección' },
  { value: 'nombre', label: 'Nombre A - Z' },
  { value: 'marca', label: 'Por Marca' },
  { value: 'linea', label: 'Por Línea' }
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
      <div className="w-full h-full flex flex-col items-center justify-center bg-[#F7F7F5] rounded-2xl p-4 text-center border border-zinc-200/80">
        <Package className="w-9 h-9 text-zinc-300 mb-2" />
        <span className="text-xs font-bold text-zinc-900 uppercase tracking-wide">{brand}</span>
        <span className="text-xs font-mono text-zinc-500 mt-1">{sku}</span>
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
          <mark key={idx} className="bg-[#FACC15]/60 text-zinc-950 font-extrabold rounded px-0.5">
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
  const [filterMenuOpen, setFilterMenuOpen] = useState(false);
  const [activeFilterTab, setActiveFilterTab] = useState<FilterTab>('tipo');
  const [dropdownOpen, setDropdownOpen] = useState(false);
  const [activeSuggestionIdx, setActiveSuggestionIdx] = useState(-1);
  const [animatedPlaceholder, setAnimatedPlaceholder] = useState(SEARCH_PLACEHOLDERS[0]);
  const catalogTopRef = useRef<HTMLDivElement | null>(null);
  const searchBoxRef = useRef<HTMLDivElement | null>(null);
  const filterMenuRef = useRef<HTMLDivElement | null>(null);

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

    if (!(MAIN_CATEGORIES as readonly string[]).includes(initial.categoria)) {
      initial.categoria = DEFAULT_FILTERS.categoria;
    }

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
      const safeCat = (MAIN_CATEGORIES as readonly string[]).includes(updated.categoria)
        ? updated.categoria
        : DEFAULT_FILTERS.categoria;
      const resolved = pickBestCategoryForSearch({ ...updated, categoria: safeCat });
      saveFilters(resolved, false);
      setFilters(resolved);
    });
  }, [products]);

  useEffect(() => {
    const handleOutside = (e: MouseEvent) => {
      if (searchBoxRef.current && !searchBoxRef.current.contains(e.target as Node)) {
        setDropdownOpen(false);
      }
      if (filterMenuRef.current && !filterMenuRef.current.contains(e.target as Node)) {
        setFilterMenuOpen(false);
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

  const activeGeneralFiltersCount =
    (filters.subcategoria !== 'Todas' ? 1 : 0) +
    (filters.marca !== 'Todas' ? 1 : 0) +
    (filters.color !== 'Todos' ? 1 : 0) +
    (filters.orden !== 'seleccion' ? 1 : 0);

  const hasResettableFilter =
    activeGeneralFiltersCount > 0 || queryTokens.length > 0 || Boolean(filters.destacado);

  const handleResetFilters = () => {
    setDropdownOpen(false);
    setFilterMenuOpen(false);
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

  const currentOrderLabel =
    ORDER_OPTIONS.find((o) => o.value === filters.orden)?.label || 'Por selección';

  const renderPagination = (position: 'top' | 'bottom') => {
    if (filteredProducts.length === 0) return null;
    const pages = getPageNumbers(safePage, totalPages);

    return (
      <div
        className={`flex flex-col sm:flex-row items-center justify-between gap-3 ${
          position === 'top'
            ? 'pb-4 mb-5 border-b border-zinc-200'
            : 'pt-7 mt-8 border-t border-zinc-200'
        }`}
      >
        <p className="text-sm text-zinc-600">
          Mostrando{' '}
          <span className="font-bold text-zinc-950">
            {startIndex + 1}-{endIndex}
          </span>{' '}
          de <span className="font-bold text-zinc-950">{filteredProducts.length}</span> productos en{' '}
          <span className="font-bold text-zinc-950">{CATEGORY_LABELS[filters.categoria]}</span>
        </p>

        {totalPages > 1 && (
          <nav aria-label="Paginación del catálogo" className="flex flex-wrap items-center justify-center gap-1.5">
            <button
              type="button"
              disabled={safePage <= 1}
              onClick={() => updateFilters({ pagina: safePage - 1 }, true)}
              className="inline-flex items-center gap-1 rounded-full border border-zinc-300 bg-white px-3.5 py-2 text-sm font-semibold text-zinc-900 hover:border-zinc-900 disabled:opacity-40 disabled:pointer-events-none transition cursor-pointer"
            >
              <ChevronLeft className="w-4 h-4" />
              <span>Anterior</span>
            </button>

            {pages.map((entry, idx) =>
              entry === 'ellipsis' ? (
                <span key={`e-${idx}`} className="px-1.5 text-zinc-400 text-sm select-none">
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
                      ? 'bg-zinc-900 text-[#FACC15] shadow-sm'
                      : 'bg-white border border-zinc-300 text-zinc-900 hover:border-zinc-900'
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
              className="inline-flex items-center gap-1 rounded-full border border-zinc-300 bg-white px-3.5 py-2 text-sm font-semibold text-zinc-900 hover:border-zinc-900 disabled:opacity-40 disabled:pointer-events-none transition cursor-pointer"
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
    <section id="catalogo" ref={catalogTopRef} className="scroll-mt-[110px] py-7 sm:py-10 bg-[#F7F7F5]">
      <div className="max-w-[1400px] mx-auto px-5 sm:px-8 lg:px-12">
        <div className="rounded-3xl bg-white border border-zinc-200 p-5 sm:p-7 shadow-xs mb-7">
          <div className="flex flex-col md:flex-row md:items-end justify-between gap-3 mb-5">
            <div>
              <h1 className="text-2xl sm:text-3xl lg:text-4xl font-black text-zinc-950 tracking-tight leading-tight">
                {currentHeading}
              </h1>
              <p className="mt-1.5 text-sm sm:text-base text-zinc-600 text-justify max-w-3xl">
                {currentDescription}
              </p>
            </div>

            {hasResettableFilter && (
              <button
                type="button"
                onClick={handleResetFilters}
                className="self-start md:self-end inline-flex items-center gap-2 rounded-full border border-zinc-300 bg-zinc-50 hover:bg-zinc-900 text-zinc-900 hover:text-white px-4 py-2 text-sm font-bold transition cursor-pointer shrink-0"
              >
                <RotateCcw className="w-4 h-4" />
                Quitar filtros
              </button>
            )}
          </div>

          <div className="flex flex-wrap items-center gap-2 mb-5" role="tablist" aria-label="Categorías principales">
            {MAIN_CATEGORIES.map((cat) => {
              const isActive = filters.categoria === cat;
              const style = CATEGORY_BUTTON_STYLE[cat];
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
                  className={`inline-flex items-center gap-2 rounded-full px-4 py-2.5 text-xs sm:text-sm font-extrabold border-2 transition cursor-pointer ${
                    isActive
                      ? style.active
                      : 'bg-[#F7F7F5] text-zinc-800 border-zinc-200 hover:border-zinc-900 hover:bg-white'
                  }`}
                >
                  <CategoryIcon category={cat} />
                  <span>{CATEGORY_LABELS[cat]}</span>
                  <span
                    className={`inline-flex items-center justify-center rounded-full px-2 py-0.5 text-[11px] font-extrabold ${
                      isActive ? style.badge : 'bg-white text-zinc-700 border border-zinc-200'
                    }`}
                  >
                    {categoryCounts[cat] || 0}
                  </span>
                </button>
              );
            })}
          </div>

          <div
            ref={searchBoxRef}
            className="relative flex flex-col sm:flex-row items-stretch sm:items-center rounded-3xl sm:rounded-full border-2 border-zinc-300 focus-within:border-zinc-900 bg-white shadow-xs transition"
          >
            <div ref={filterMenuRef} className="relative shrink-0">
              <button
                type="button"
                onClick={() => {
                  setDropdownOpen(false);
                  setFilterMenuOpen((o) => !o);
                }}
                className={`w-full sm:w-auto flex items-center justify-between gap-2.5 px-5 py-3.5 text-sm sm:text-[15px] font-bold text-zinc-900 rounded-t-3xl sm:rounded-l-full sm:rounded-tr-none transition cursor-pointer ${
                  filterMenuOpen ? 'bg-zinc-100' : 'hover:bg-zinc-50'
                }`}
              >
                <span className="inline-flex items-center gap-2">
                  <SlidersHorizontal className="w-4 h-4 text-zinc-700 shrink-0" />
                  <span>Filtros</span>
                  {activeGeneralFiltersCount > 0 && (
                    <span className="inline-flex items-center justify-center min-w-5 h-5 px-1.5 rounded-full bg-[#FACC15] text-zinc-950 text-xs font-extrabold">
                      {activeGeneralFiltersCount}
                    </span>
                  )}
                </span>
                <ChevronDown className={`w-4 h-4 text-zinc-600 shrink-0 transition ${filterMenuOpen ? 'rotate-180' : ''}`} />
              </button>

              {filterMenuOpen && (
                <div className="absolute left-0 top-full mt-2 z-50 w-full sm:w-[330px] rounded-2xl bg-white border border-zinc-200 shadow-2xl overflow-hidden">
                  <div className="grid grid-cols-4 border-b border-zinc-200 bg-zinc-50 p-1.5 gap-1">
                    {(
                      [
                        { id: 'tipo', label: 'Tipo', active: filters.subcategoria !== 'Todas' },
                        { id: 'marca', label: 'Marca', active: filters.marca !== 'Todas' },
                        { id: 'color', label: 'Color', active: filters.color !== 'Todos' },
                        { id: 'orden', label: 'Orden', active: filters.orden !== 'seleccion' }
                      ] as { id: FilterTab; label: string; active: boolean }[]
                    ).map((tab) => (
                      <button
                        key={tab.id}
                        type="button"
                        onClick={() => setActiveFilterTab(tab.id)}
                        className={`relative rounded-xl py-2 px-2 text-xs font-extrabold transition cursor-pointer ${
                          activeFilterTab === tab.id
                            ? 'bg-zinc-900 text-white shadow-xs'
                            : 'text-zinc-600 hover:bg-white hover:text-zinc-950'
                        }`}
                      >
                        <span>{tab.label}</span>
                        {tab.active && (
                          <span className="inline-block w-1.5 h-1.5 rounded-full bg-[#FACC15] ml-1 align-middle" />
                        )}
                      </button>
                    ))}
                  </div>

                  <div className="max-h-72 overflow-y-auto py-2">
                    {activeFilterTab === 'tipo' &&
                      subcategories.map((sub) => {
                        const selected = filters.subcategoria === sub;
                        return (
                          <button
                            key={sub}
                            type="button"
                            onClick={() => updateFilters({ subcategoria: sub, pagina: 1 })}
                            className={`w-full flex items-center justify-between gap-3 px-4 py-2.5 text-left text-sm transition cursor-pointer ${
                              selected
                                ? 'bg-zinc-100 text-zinc-950 font-bold'
                                : 'text-zinc-700 hover:bg-zinc-50 font-medium'
                            }`}
                          >
                            <span className="truncate">{sub === 'Todas' ? 'Todos los tipos' : sub}</span>
                            {selected && <Check className="w-4 h-4 text-zinc-950 shrink-0" />}
                          </button>
                        );
                      })}

                    {activeFilterTab === 'marca' &&
                      brands.map((brand) => {
                        const selected = filters.marca === brand;
                        return (
                          <button
                            key={brand}
                            type="button"
                            onClick={() => updateFilters({ marca: brand, pagina: 1 })}
                            className={`w-full flex items-center justify-between gap-3 px-4 py-2.5 text-left text-sm transition cursor-pointer ${
                              selected
                                ? 'bg-zinc-100 text-zinc-950 font-bold'
                                : 'text-zinc-700 hover:bg-zinc-50 font-medium'
                            }`}
                          >
                            <span className="truncate">{brand === 'Todas' ? 'Todas las marcas' : brand}</span>
                            {selected && <Check className="w-4 h-4 text-zinc-950 shrink-0" />}
                          </button>
                        );
                      })}

                    {activeFilterTab === 'color' &&
                      colors.map((c) => {
                        const selected = filters.color === c;
                        return (
                          <button
                            key={c}
                            type="button"
                            onClick={() => updateFilters({ color: c, pagina: 1 })}
                            className={`w-full flex items-center justify-between gap-3 px-4 py-2.5 text-left text-sm transition cursor-pointer ${
                              selected
                                ? 'bg-zinc-100 text-zinc-950 font-bold'
                                : 'text-zinc-700 hover:bg-zinc-50 font-medium'
                            }`}
                          >
                            <span className="truncate">{c === 'Todos' ? 'Todos los colores' : c}</span>
                            {selected && <Check className="w-4 h-4 text-zinc-950 shrink-0" />}
                          </button>
                        );
                      })}

                    {activeFilterTab === 'orden' &&
                      ORDER_OPTIONS.map((opt) => {
                        const selected = filters.orden === opt.value;
                        return (
                          <button
                            key={opt.value}
                            type="button"
                            onClick={() => updateFilters({ orden: opt.value, pagina: 1 })}
                            className={`w-full flex items-center justify-between gap-3 px-4 py-2.5 text-left text-sm transition cursor-pointer ${
                              selected
                                ? 'bg-zinc-100 text-zinc-950 font-bold'
                                : 'text-zinc-700 hover:bg-zinc-50 font-medium'
                            }`}
                          >
                            <span className="truncate">{opt.label}</span>
                            {selected && <Check className="w-4 h-4 text-zinc-950 shrink-0" />}
                          </button>
                        );
                      })}
                  </div>

                  <div className="border-t border-zinc-200 px-4 py-2.5 bg-zinc-50 flex items-center justify-between gap-2">
                    <button
                      type="button"
                      onClick={() =>
                        updateFilters({
                          subcategoria: 'Todas',
                          marca: 'Todas',
                          color: 'Todos',
                          orden: 'seleccion',
                          pagina: 1
                        })
                      }
                      className="text-xs font-bold text-zinc-600 hover:text-zinc-950 cursor-pointer"
                    >
                      Restablecer
                    </button>
                    <button
                      type="button"
                      onClick={() => setFilterMenuOpen(false)}
                      className="rounded-full bg-zinc-900 hover:bg-zinc-800 text-white text-xs font-bold px-4 py-1.5 cursor-pointer transition"
                    >
                      Aplicar
                    </button>
                  </div>
                </div>
              )}
            </div>

            <div className="hidden sm:block w-px h-7 bg-zinc-300 shrink-0" />
            <div className="sm:hidden h-px w-full bg-zinc-200" />

            <div className="relative flex-1 flex items-center">
              <Search className="w-5 h-5 text-zinc-900 absolute left-4 pointer-events-none" />
              <input
                type="text"
                value={filters.busqueda}
                onFocus={() => {
                  setFilterMenuOpen(false);
                  setDropdownOpen(true);
                }}
                onChange={(e) => {
                  setDropdownOpen(true);
                  setActiveSuggestionIdx(-1);
                  updateFilters({ busqueda: e.target.value, pagina: 1 });
                }}
                onKeyDown={handleSearchKeyDown}
                placeholder={animatedPlaceholder}
                aria-label="Buscador inteligente de productos"
                aria-expanded={dropdownOpen && normalizedQuery.length > 0}
                className="w-full bg-transparent pl-12 pr-11 py-3.5 text-sm sm:text-base font-medium text-zinc-900 placeholder:text-zinc-400 focus:outline-none"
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
                  className="absolute right-3 p-1.5 rounded-full text-zinc-400 hover:text-zinc-900 hover:bg-zinc-100 cursor-pointer"
                >
                  <X className="w-4 h-4" />
                </button>
              )}
            </div>

            {dropdownOpen && normalizedQuery.length > 0 && (
              <div className="absolute right-0 left-0 top-full mt-2 z-50 bg-white text-zinc-900 rounded-2xl border border-zinc-200 shadow-2xl overflow-hidden">
                {searchRecommendations.quick.length === 0 && searchRecommendations.items.length === 0 ? (
                  <div className="p-5 text-center text-sm text-zinc-500">
                    No hay sugerencias para <strong className="text-zinc-950">"{filters.busqueda}"</strong>. Prueba con un código SKU o marca.
                  </div>
                ) : (
                  <div className="max-h-[440px] overflow-y-auto divide-y divide-zinc-100">
                    {searchRecommendations.quick.length > 0 && (
                      <div className="p-2.5 bg-zinc-50">
                        <p className="px-3 py-1 text-[11px] font-extrabold uppercase tracking-wider text-zinc-500">
                          Sugerencias rápidas
                        </p>
                        {searchRecommendations.quick.map((sug, idx) => {
                          const isHighlighted = idx === activeSuggestionIdx;
                          return (
                            <button
                              key={`${sug.kind}-${sug.label}-${sug.categoria}`}
                              type="button"
                              onClick={() => applyQuickSuggestion(sug)}
                              className={`w-full flex items-center justify-between gap-2 rounded-xl px-3 py-2 text-left text-sm transition cursor-pointer ${
                                isHighlighted ? 'bg-[#FACC15]/30 text-zinc-950' : 'hover:bg-white text-zinc-900'
                              }`}
                            >
                              <span className="flex items-center gap-2.5 min-w-0">
                                <Tag className="w-4 h-4 text-zinc-500 shrink-0" />
                                <span className="truncate font-bold">
                                  <HighlightMatch text={sug.label} query={filters.busqueda} />
                                </span>
                                <span className="text-xs text-zinc-500 shrink-0">
                                  en {CATEGORY_LABELS[sug.categoria] || sug.categoria}
                                </span>
                              </span>
                              <span className="text-xs font-extrabold text-zinc-700 shrink-0">
                                {sug.count}
                              </span>
                            </button>
                          );
                        })}
                      </div>
                    )}

                    {searchRecommendations.items.length > 0 && (
                      <div className="p-2.5">
                        <p className="px-3 py-1 text-[11px] font-extrabold uppercase tracking-wider text-zinc-500">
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
                              className={`w-full text-left flex items-center gap-3 rounded-xl px-3 py-2.5 transition cursor-pointer ${
                                isHighlighted ? 'bg-zinc-100' : 'hover:bg-zinc-50'
                              }`}
                            >
                              <div className="w-11 h-11 rounded-xl bg-white border border-zinc-200 p-1 shrink-0 flex items-center justify-center">
                                {thumb ? (
                                  <img src={thumb} alt={prod.nombre} className="w-full h-full object-contain" />
                                ) : (
                                  <Package className="w-5 h-5 text-zinc-300" />
                                )}
                              </div>
                              <div className="flex-1 min-w-0">
                                <p className="text-sm font-bold text-zinc-950 truncate">
                                  <HighlightMatch text={prod.nombre} query={filters.busqueda} />
                                </p>
                                <div className="flex flex-wrap items-center gap-1.5 mt-0.5 text-[11px] text-zinc-500">
                                  <span className="font-mono font-bold text-zinc-900 bg-zinc-100 rounded px-1.5 py-0.5">
                                    <HighlightMatch text={prod.sku} query={filters.busqueda} />
                                  </span>
                                  <span>{prod.marca}</span>
                                  <span>-</span>
                                  <span className="font-semibold text-zinc-700">
                                    {CATEGORY_LABELS[prod.categoria] || prod.categoria}
                                  </span>
                                </div>
                              </div>
                              <ArrowUpRight className="w-4 h-4 text-zinc-500 shrink-0" />
                            </button>
                          );
                        })}
                      </div>
                    )}

                    <button
                      type="button"
                      onClick={() => setDropdownOpen(false)}
                      className="w-full py-3 px-4 text-center text-xs sm:text-sm font-extrabold text-zinc-950 bg-[#FACC15]/30 hover:bg-[#FACC15]/50 transition cursor-pointer"
                    >
                      Ver los {searchRecommendations.totalGlobal} resultados en el catálogo
                    </button>
                  </div>
                )}
              </div>
            )}
          </div>

          {activeGeneralFiltersCount > 0 && (
            <div className="mt-3.5 flex flex-wrap items-center gap-2">
              {filters.subcategoria !== 'Todas' && (
                <button
                  type="button"
                  onClick={() => updateFilters({ subcategoria: 'Todas', pagina: 1 })}
                  className="inline-flex items-center gap-1.5 rounded-full bg-zinc-900 text-white px-3.5 py-1.5 text-xs font-bold cursor-pointer hover:bg-zinc-700 transition"
                >
                  <span>Tipo: {filters.subcategoria}</span>
                  <X className="w-3.5 h-3.5 text-[#FACC15]" />
                </button>
              )}
              {filters.marca !== 'Todas' && (
                <button
                  type="button"
                  onClick={() => updateFilters({ marca: 'Todas', pagina: 1 })}
                  className="inline-flex items-center gap-1.5 rounded-full bg-zinc-900 text-white px-3.5 py-1.5 text-xs font-bold cursor-pointer hover:bg-zinc-700 transition"
                >
                  <span>Marca: {filters.marca}</span>
                  <X className="w-3.5 h-3.5 text-[#FACC15]" />
                </button>
              )}
              {filters.color !== 'Todos' && (
                <button
                  type="button"
                  onClick={() => updateFilters({ color: 'Todos', pagina: 1 })}
                  className="inline-flex items-center gap-1.5 rounded-full bg-zinc-900 text-white px-3.5 py-1.5 text-xs font-bold cursor-pointer hover:bg-zinc-700 transition"
                >
                  <span>Color: {filters.color}</span>
                  <X className="w-3.5 h-3.5 text-[#FACC15]" />
                </button>
              )}
              {filters.orden !== 'seleccion' && (
                <button
                  type="button"
                  onClick={() => updateFilters({ orden: 'seleccion', pagina: 1 })}
                  className="inline-flex items-center gap-1.5 rounded-full bg-[#FACC15] text-zinc-950 px-3.5 py-1.5 text-xs font-extrabold cursor-pointer hover:bg-zinc-900 hover:text-white transition"
                >
                  <span>Orden: {currentOrderLabel}</span>
                  <X className="w-3.5 h-3.5" />
                </button>
              )}
            </div>
          )}
        </div>

        {selectedSpotlight && safePage === 1 && (
          <div className="mb-7 rounded-3xl bg-white border-2 border-zinc-900 shadow-md overflow-hidden">
            <div className="bg-zinc-900 text-white px-5 py-2.5 flex flex-wrap items-center justify-between gap-2">
              <span className="inline-flex items-center gap-2 text-xs sm:text-sm font-extrabold text-[#FACC15]">
                <Star className="w-4 h-4 fill-[#FACC15] text-[#FACC15]" />
                EN PRIMERA PLANA • ARTÍCULO SELECCIONADO (POSICIÓN #1)
              </span>
              <button
                type="button"
                onClick={() => updateFilters({ destacado: '' })}
                className="text-xs font-bold text-zinc-300 hover:text-white inline-flex items-center gap-1 cursor-pointer"
              >
                <X className="w-3.5 h-3.5" />
                Quitar selección
              </button>
            </div>

            <div className="p-5 sm:p-6 grid grid-cols-1 md:grid-cols-12 gap-6 items-center">
              <a
                href={withBase(base, `producto/${selectedSpotlight.slug}/`)}
                className="md:col-span-4 aspect-[4/3] bg-[#F7F7F5] rounded-2xl p-5 flex items-center justify-center border border-zinc-200"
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
                  <span className="rounded-full bg-zinc-900 text-[#FACC15] px-3 py-1 text-xs font-extrabold">
                    {selectedSpotlight.marca}
                  </span>
                  <span className="rounded-full bg-zinc-100 text-zinc-800 px-3 py-1 text-xs font-bold">
                    {selectedSpotlight.subcategoria}
                  </span>
                  <span className="font-mono text-xs font-bold bg-zinc-100 text-zinc-900 px-3 py-1 rounded-full">
                    SKU: {selectedSpotlight.sku}
                  </span>
                </div>

                <h2 className="text-xl sm:text-2xl lg:text-3xl font-extrabold text-zinc-950 leading-tight">
                  {selectedSpotlight.nombre}
                </h2>
                <p className="mt-2.5 text-sm sm:text-base text-zinc-600 leading-relaxed text-justify">
                  {selectedSpotlight.descripcion}
                </p>

                <div className="mt-5 flex flex-wrap gap-3">
                  <a
                    href={withBase(base, `producto/${selectedSpotlight.slug}/`)}
                    className="inline-flex items-center justify-center rounded-full bg-zinc-900 hover:bg-zinc-800 text-white font-bold text-sm px-6 py-3 transition"
                  >
                    Ver ficha y agregar a consulta
                  </a>
                  <a
                    href={buildSingleProductWhatsAppUrl(selectedSpotlight, 1)}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="inline-flex items-center justify-center gap-2 rounded-full bg-[#FACC15] hover:bg-zinc-900 text-zinc-950 hover:text-white font-extrabold text-sm px-6 py-3 transition"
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
              <div key={i} className="bg-white rounded-3xl border border-zinc-200 p-4 animate-pulse">
                <div className="aspect-[4/3] rounded-2xl bg-zinc-100 mb-4" />
                <div className="h-5 bg-zinc-100 rounded w-3/4 mb-2" />
                <div className="h-4 bg-zinc-100 rounded w-full mb-4" />
                <div className="h-11 bg-zinc-100 rounded-full w-full" />
              </div>
            ))}
          </div>
        ) : pageProducts.length === 0 ? (
          <div className="bg-white rounded-3xl border border-zinc-200 p-10 text-center max-w-xl mx-auto my-8">
            <Package className="w-12 h-12 text-zinc-300 mx-auto mb-3" />
            <h2 className="text-lg font-extrabold text-zinc-950">No encontramos coincidencias</h2>
            <p className="mt-1.5 text-sm text-zinc-600">
              Prueba con otro término, selecciona otra línea arriba o limpia los filtros activos.
            </p>
            <button
              type="button"
              onClick={handleResetFilters}
              className="mt-5 inline-flex items-center gap-2 rounded-full bg-zinc-900 hover:bg-zinc-800 text-white font-bold px-6 py-3 text-sm transition cursor-pointer"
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
                  className={`group bg-white rounded-3xl border shadow-xs hover:shadow-xl hover:shadow-black/[0.06] transition flex flex-col overflow-hidden ${
                    isSelected ? 'border-zinc-900 ring-2 ring-[#FACC15]' : 'border-zinc-200 hover:border-zinc-400'
                  }`}
                >
                  <a
                    href={detailHref}
                    onClick={() =>
                      saveFilters({ ...filters, destacado: product.slug, pagina: safePage }, false)
                    }
                    className="relative block aspect-[4/3] w-full bg-white p-4 sm:p-5 border-b border-zinc-100"
                  >
                    {isSelected && (
                      <span className="absolute top-3 right-3 z-10 inline-flex items-center gap-1 rounded-full bg-[#FACC15] text-zinc-950 px-2.5 py-1 text-[11px] font-extrabold shadow-xs">
                        <Star className="w-3 h-3 fill-zinc-950" />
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
                      className="text-sm sm:text-base font-extrabold text-zinc-950 hover:text-zinc-600 leading-snug line-clamp-2 transition"
                    >
                      {product.nombre}
                    </a>

                    <p className="mt-1.5 text-xs sm:text-sm text-zinc-600 leading-relaxed line-clamp-2 text-justify">
                      {getShortDescription(product)}
                    </p>

                    <div className="mt-3 pt-3 border-t border-zinc-100 flex flex-wrap items-center gap-1.5 text-[11px] sm:text-xs">
                      <span className="inline-flex items-center gap-1.5 rounded-full bg-zinc-100 px-2.5 py-1 font-semibold text-zinc-900">
                        <span
                          className="w-2.5 h-2.5 rounded-full border border-zinc-300 shrink-0"
                          style={{ backgroundColor: accent.dotHex }}
                        />
                        {accent.colorLabel}
                      </span>
                      <span className="rounded-full bg-zinc-100 px-2.5 py-1 font-semibold text-zinc-700">
                        {product.marca}
                      </span>
                      <span className="rounded-full bg-[#FFFBE6] border border-[#FACC15]/60 px-2.5 py-1 font-semibold text-zinc-900">
                        {product.subcategoria}
                      </span>
                    </div>

                    <div className="mt-auto pt-4 flex items-center gap-2">
                      <a
                        href={detailHref}
                        onClick={() =>
                          saveFilters({ ...filters, destacado: product.slug, pagina: safePage }, false)
                        }
                        className="flex-1 min-h-11 inline-flex items-center justify-center rounded-full bg-zinc-900 hover:bg-zinc-700 text-white text-xs sm:text-sm font-bold px-4 py-2.5 transition"
                      >
                        Consultar este producto
                      </a>
                      <button
                        type="button"
                        title="Poner en primera plana"
                        onClick={() => promoteProductToFirst(product)}
                        className={`w-11 h-11 shrink-0 rounded-full border inline-flex items-center justify-center transition cursor-pointer ${
                          isSelected
                            ? 'bg-[#FACC15] border-[#FACC15] text-zinc-950'
                            : 'bg-zinc-50 border-zinc-200 text-zinc-500 hover:border-zinc-900 hover:bg-[#FACC15]/30 hover:text-zinc-950'
                        }`}
                      >
                        <Star className={`w-4 h-4 ${isSelected ? 'fill-zinc-950' : ''}`} />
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