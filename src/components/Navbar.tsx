import { useEffect, useState } from 'react';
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
