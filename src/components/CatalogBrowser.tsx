import { type KeyboardEvent, useEffect, useMemo, useRef, useState } from 'react';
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
