import { useEffect, useState } from 'react';
import {
  ChevronDown,
  ClipboardList,
  Menu,
  Phone,
  Truck,
  X
} from 'lucide-react';
import {
  buildGeneralWhatsAppUrl,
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
    `relative inline-flex items-center gap-1.5 px-4 py-2.5 text-base xl:text-[17px] font-bold tracking-tight transition ${
      active
        ? 'text-zinc-950 after:content-[""] after:absolute after:left-4 after:right-4 after:bottom-0.5 after:h-[3px] after:rounded-full after:bg-[#FACC15]'
        : 'text-zinc-700 hover:text-zinc-950'
    }`;

  return (
    <header className="sticky top-0 z-40 w-full bg-logo-surface border-b border-zinc-200/90 shadow-[0_2px_12px_rgba(0,0,0,0.04)]">
      <div className="bg-zinc-900 text-white text-xs sm:text-sm">
        <div className="max-w-[1400px] mx-auto px-5 sm:px-8 lg:px-12 h-9 sm:h-10 flex items-center justify-between gap-4">
          <div className="flex items-center gap-2 font-semibold truncate">
            <Truck className="w-4 h-4 text-[#FACC15] shrink-0" />
            <span className="truncate">Envíos a toda Bolivia • Facturación con IVA</span>
          </div>
          <div className="flex items-center gap-5 shrink-0">
            <a
              href={buildGeneralWhatsAppUrl()}
              target="_blank"
              rel="noopener noreferrer"
              className="hidden sm:inline-flex items-center gap-1.5 font-semibold text-zinc-200 hover:text-[#FACC15] transition"
            >
              <Phone className="w-3.5 h-3.5 text-[#FACC15]" />
              <span>+591 74463195</span>
            </a>
            <a
              href={withBase(base, 'contacto/')}
              className="font-bold uppercase tracking-wider text-xs text-[#FACC15] hover:text-white transition"
            >
              Contáctanos
            </a>
          </div>
        </div>
      </div>

      <div className="max-w-[1400px] mx-auto px-5 sm:px-8 lg:px-12 h-20 sm:h-24 flex items-center justify-between gap-6">
        <a href={withBase(base, '')} className="flex items-center gap-3.5 shrink-0">
          <img
            src={withBase(base, LOGO_ASSET)}
            alt="Importadora y Distribuidora GEMAPRIX"
            onLoad={(e) => syncLogoBackgroundColor(e.currentTarget)}
            className="h-14 sm:h-[68px] w-auto object-contain"
          />
          <div className="hidden xl:block pl-4 border-l border-zinc-300 leading-tight">
            <span className="block text-lg font-black tracking-tight text-zinc-950">GEMAPRIX</span>
            <span className="block text-xs font-semibold text-zinc-600 uppercase tracking-wider">
              Importadora y Distribuidora
            </span>
          </div>
        </a>

        <nav className="hidden lg:flex items-center gap-2 xl:gap-4">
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
              <div className="absolute left-0 top-full pt-2 w-64 z-50">
                <div className="bg-white rounded-2xl border border-zinc-200 shadow-xl py-2 overflow-hidden">
                  {MAIN_CATEGORIES.map((cat) => (
                    <a
                      key={cat}
                      href={withBase(base, `catalogo/?cat=${encodeURIComponent(cat)}`)}
                      onClick={() => selectCategoryFromNav(cat)}
                      className="block px-4 py-2.5 text-[15px] font-semibold text-zinc-800 hover:bg-zinc-100 hover:text-zinc-950 transition"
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
            className={`inline-flex items-center gap-2.5 rounded-full px-6 py-3 text-[15px] font-bold border-2 transition ${
              activePath === 'cotizacion'
                ? 'bg-[#FACC15] border-[#FACC15] text-zinc-950'
                : 'bg-zinc-900 hover:bg-zinc-800 border-zinc-900 text-white shadow-sm'
            }`}
          >
            <ClipboardList className={`w-4 h-4 ${activePath === 'cotizacion' ? 'text-zinc-950' : 'text-[#FACC15]'}`} />
            <span>Mi consulta</span>
            <span
              className={`inline-flex items-center justify-center min-w-6 h-6 px-1.5 rounded-full text-xs font-extrabold ${
                activePath === 'cotizacion' ? 'bg-zinc-900 text-white' : 'bg-[#FACC15] text-zinc-950'
              }`}
            >
              {quoteCount}
            </span>
          </a>
        </div>

        <div className="flex lg:hidden items-center gap-2">
          <a
            href={withBase(base, 'cotizacion/')}
            className="inline-flex items-center gap-1.5 rounded-full bg-zinc-900 text-white px-4 py-2.5 text-sm font-bold shadow-xs"
          >
            <ClipboardList className="w-4 h-4 text-[#FACC15]" />
            <span>Consulta</span>
            <span className="inline-flex items-center justify-center min-w-5 h-5 px-1 rounded-full bg-[#FACC15] text-zinc-950 text-xs font-extrabold">
              {quoteCount}
            </span>
          </a>
          <button
            type="button"
            onClick={() => setMobileOpen(!mobileOpen)}
            aria-label="Abrir menú de navegación"
            className="inline-flex items-center justify-center w-11 h-11 rounded-full border border-zinc-300 bg-white text-zinc-900 cursor-pointer"
          >
            {mobileOpen ? <X className="w-5 h-5" /> : <Menu className="w-5 h-5" />}
          </button>
        </div>
      </div>

      {mobileOpen && (
        <div className="lg:hidden border-t border-zinc-200 bg-logo-surface px-5 py-4 space-y-1.5 shadow-lg">
          <a
            href={withBase(base, '')}
            onClick={() => setMobileOpen(false)}
            className={`block rounded-2xl px-4 py-3 text-base font-bold ${
              activePath === 'inicio' ? 'bg-zinc-900 text-white' : 'text-zinc-900 hover:bg-white'
            }`}
          >
            Inicio
          </a>
          <a
            href={withBase(base, 'nosotros/')}
            onClick={() => setMobileOpen(false)}
            className={`block rounded-2xl px-4 py-3 text-base font-bold ${
              activePath === 'nosotros' ? 'bg-zinc-900 text-white' : 'text-zinc-900 hover:bg-white'
            }`}
          >
            Nosotros
          </a>

          <div className="rounded-2xl overflow-hidden">
            <div className="flex items-center justify-between">
              <a
                href={withBase(base, 'catalogo/')}
                onClick={() => setMobileOpen(false)}
                className="flex-1 px-4 py-3 text-base font-bold text-zinc-900"
              >
                Catálogo
              </a>
              <button
                type="button"
                onClick={() => setMobileCatalogOpen(!mobileCatalogOpen)}
                aria-label="Ver líneas del catálogo"
                className="p-2.5 text-zinc-900 cursor-pointer"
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
                    className="block rounded-xl px-4 py-2 text-sm font-semibold text-zinc-700 hover:bg-white"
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
            className={`block rounded-2xl px-4 py-3 text-base font-bold ${
              activePath === 'contacto' ? 'bg-zinc-900 text-white' : 'text-zinc-900 hover:bg-white'
            }`}
          >
            Contacto
          </a>
        </div>
      )}
    </header>
  );
}