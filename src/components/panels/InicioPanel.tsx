import { type PointerEvent, useMemo, useRef, useState } from 'react';
import {
  ArrowRight,
  ChevronLeft,
  ChevronRight,
  Package
} from 'lucide-react';
import {
  type CatalogProduct,
  CATEGORY_LABELS,
  DEFAULT_FILTERS,
  MAIN_CATEGORIES,
  normalizeSearchText,
  saveFilters,
  withBase
} from '../../lib/store';

interface Props {
  products: CatalogProduct[];
  base: string;
}

// 2 productos atractivos por cada seccion, colocados uno al lado del otro
const PAIR_SPECS: { category: (typeof MAIN_CATEGORIES)[number]; picks: string[][] }[] = [
  {
    category: 'Material de Computacion',
    picks: [
      ['teclado', 'mk120', 'mk220', 'kb-117'],
      ['mouse', 'm170', 'm90', 'nx-7000']
    ]
  },
  {
    category: 'Toners y Tintas',
    picks: [
      ['85a', 'ce285a', 'cf248a', '12a'],
      ['t664', 'magenta', 'cyan', 'amarillo']
    ]
  },
  {
    category: 'Material de Escritorio',
    picks: [
      ['engrapadora', 'engrampadora'],
      ['perforadora', 'calculadora', 'cuaderno', 'tijera']
    ]
  },
  {
    category: 'Papel',
    picks: [
      ['boreal', 'carta'],
      ['chamex', 'colores', 'oficio']
    ]
  },
  {
    category: 'Limpieza',
    picks: [
      ['lysol', 'clorox', 'lavandina'],
      ['alcohol', 'scott', 'dispensador', 'jabon']
    ]
  }
];

function buildPairedShowcase(products: CatalogProduct[]): CatalogProduct[] {
  const result: CatalogProduct[] = [];
  const used = new Set<string>();

  for (const spec of PAIR_SPECS) {
    const pool = products.filter((p) => p.categoria === spec.category);
    const withImg = pool.filter((p) => Boolean(p.imagen));
    const source = withImg.length > 0 ? withImg : pool;

    for (const keywords of spec.picks) {
      let picked: CatalogProduct | undefined;
      for (const kw of keywords) {
        picked = source.find(
          (p) => !used.has(p.slug) && normalizeSearchText(`${p.nombre} ${p.sku} ${p.marca}`).includes(kw)
        );
        if (picked) break;
      }
      if (!picked) {
        picked = source.find((p) => !used.has(p.slug));
      }
      if (picked) {
        result.push(picked);
        used.add(picked.slug);
      }
    }
  }

  return result;
}

function getCircularOffset(index: number, active: number, total: number): number {
  let diff = index - active;
  const half = Math.floor(total / 2);
  if (diff > half) diff -= total;
  if (diff < -half) diff += total;
  return diff;
}

export default function InicioPanel({ products, base }: Props) {
  const showcase = useMemo(() => buildPairedShowcase(products), [products]);
  const [activeIdx, setActiveIdx] = useState(0);
  const [dragDelta, setDragDelta] = useState(0);
  const pointerState = useRef({ active: false, startX: 0, moved: false });

  const total = showcase.length;

  const stepCarousel = (delta: number) => {
    if (total === 0) return;
    setActiveIdx((prev) => (prev + delta + total) % total);
  };

  const handlePointerDown = (e: PointerEvent<HTMLDivElement>) => {
    if ((e.target as HTMLElement).closest('button')) return;
    pointerState.current = { active: true, startX: e.clientX, moved: false };
    setDragDelta(0);
  };

  const handlePointerMove = (e: PointerEvent<HTMLDivElement>) => {
    if (!pointerState.current.active) return;
    const dx = e.clientX - pointerState.current.startX;
    if (Math.abs(dx) > 8) {
      pointerState.current.moved = true;
    }
    setDragDelta(Math.max(-140, Math.min(140, dx)));
  };

  const handlePointerUp = () => {
    if (!pointerState.current.active) return;
    const finalDelta = dragDelta;
    pointerState.current.active = false;
    setDragDelta(0);
    if (finalDelta <= -45) {
      stepCarousel(1);
    } else if (finalDelta >= 45) {
      stepCarousel(-1);
    }
    window.setTimeout(() => {
      pointerState.current.moved = false;
    }, 90);
  };

  const openProductInCatalog = (product: CatalogProduct) => {
    if (pointerState.current.moved) return;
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
    window.location.href = withBase(
      base,
      `catalogo/?cat=${encodeURIComponent(product.categoria)}&destacado=${encodeURIComponent(product.slug)}`
    );
  };

  return (
    <div className="bg-[#EFEFED] text-zinc-900">
      <section className="max-w-[1400px] mx-auto px-5 sm:px-8 lg:px-12 pt-8 pb-12 sm:pt-10 sm:pb-16">
        <div className="max-w-4xl mx-auto text-center">
          <h1 className="text-3xl sm:text-5xl font-black tracking-tight text-zinc-950 leading-[1.08]">
            Suministros corporativos con envíos a todo el país
          </h1>
          <p className="mt-4 text-base sm:text-lg text-zinc-600 leading-relaxed text-justify sm:text-center max-w-3xl mx-auto">
            Importadora y Distribuidora GEMAPRIX abastece a empresas privadas e instituciones públicas en toda Bolivia con experiencia a nivel nacional. Desliza nuestros productos y haz clic sobre cualquier foto para abrir su sección en primera plana.
          </p>
        </div>

        <div
          onPointerDown={handlePointerDown}
          onPointerMove={handlePointerMove}
          onPointerUp={handlePointerUp}
          onPointerCancel={handlePointerUp}
          onPointerLeave={handlePointerUp}
          style={{ perspective: '1250px', touchAction: 'pan-y' }}
          className="relative mt-6 sm:mt-8 h-[350px] sm:h-[430px] lg:h-[470px] flex items-center justify-center overflow-hidden select-none cursor-grab active:cursor-grabbing"
        >
          <button
            type="button"
            onClick={() => stepCarousel(-1)}
            aria-label="Producto anterior"
            className="absolute left-1 sm:left-4 z-40 w-12 h-12 rounded-full bg-white hover:bg-zinc-900 text-zinc-900 hover:text-white border border-zinc-300 shadow-lg inline-flex items-center justify-center transition cursor-pointer"
          >
            <ChevronLeft className="w-6 h-6" />
          </button>

          <button
            type="button"
            onClick={() => stepCarousel(1)}
            aria-label="Producto siguiente"
            className="absolute right-1 sm:right-4 z-40 w-12 h-12 rounded-full bg-white hover:bg-zinc-900 text-zinc-900 hover:text-white border border-zinc-300 shadow-lg inline-flex items-center justify-center transition cursor-pointer"
          >
            <ChevronRight className="w-6 h-6" />
          </button>

          <div
            className="relative w-full h-full flex items-center justify-center"
            style={{ transformStyle: 'preserve-3d' }}
          >
            {showcase.map((product, index) => {
              const offset = getCircularOffset(index, activeIdx, total);
              const abs = Math.abs(offset);
              const isVisible = abs <= 2;

              const baseShift =
                offset === 0 ? 0 : offset > 0 ? (abs === 1 ? 235 : 405) : abs === 1 ? -235 : -405;
              const translateX = baseShift + dragDelta * 0.65;
              const translateZ = abs === 0 ? 85 : abs === 1 ? -55 : -190;
              const rotateY = offset === 0 ? 0 : offset > 0 ? (abs === 1 ? -34 : -48) : abs === 1 ? 34 : 48;
              const scale = abs === 0 ? 1 : abs === 1 ? 0.84 : 0.68;
              const opacity = !isVisible ? 0 : abs === 0 ? 1 : abs === 1 ? 0.96 : 0.7;
              const zIndex = abs === 0 ? 30 : abs === 1 ? 20 : abs === 2 ? 10 : 1;
              const imgSrc = product.imagen ? withBase(base, product.imagen) : '';

              return (
                <div
                  key={product.slug}
                  role="button"
                  tabIndex={isVisible ? 0 : -1}
                  aria-label={`Abrir ${product.nombre} en ${CATEGORY_LABELS[product.categoria]}`}
                  onClick={() => openProductInCatalog(product)}
                  onKeyDown={(e) => {
                    if (e.key === 'Enter' || e.key === ' ') {
                      e.preventDefault();
                      openProductInCatalog(product);
                    }
                  }}
                  style={{
                    transform: `translate3d(${translateX}px, 0px, ${translateZ}px) rotateY(${rotateY}deg) scale(${scale})`,
                    opacity,
                    zIndex,
                    pointerEvents: isVisible ? 'auto' : 'none',
                    transition: pointerState.current.active
                      ? 'none'
                      : 'transform 520ms cubic-bezier(0.22, 1, 0.36, 1), opacity 420ms ease'
                  }}
                  className="absolute w-[235px] h-[275px] sm:w-[295px] sm:h-[345px] lg:w-[330px] lg:h-[385px] rounded-[30px] bg-white border border-zinc-200/90 shadow-[0_24px_60px_rgba(0,0,0,0.14)] p-6 sm:p-8 flex items-center justify-center cursor-pointer hover:border-zinc-400"
                >
                  {imgSrc ? (
                    <img
                      src={imgSrc}
                      alt={product.nombre}
                      draggable={false}
                      loading="eager"
                      className="w-full h-full object-contain pointer-events-none"
                    />
                  ) : (
                    <Package className="w-16 h-16 text-zinc-300" />
                  )}
                </div>
              );
            })}
          </div>
        </div>

        <div className="mt-2 flex items-center justify-center gap-2">
          {showcase.map((prod, idx) => (
            <button
              key={prod.slug}
              type="button"
              onClick={() => setActiveIdx(idx)}
              aria-label={`Ver imagen ${idx + 1}`}
              className={`h-2.5 rounded-full transition-all cursor-pointer ${
                idx === activeIdx ? 'w-9 bg-zinc-900' : 'w-2.5 bg-zinc-400/60 hover:bg-zinc-600'
              }`}
            />
          ))}
        </div>

        <div className="mt-8 flex flex-wrap items-center justify-center gap-2.5">
          {MAIN_CATEGORIES.map((cat) => (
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
              className="rounded-full bg-white hover:bg-zinc-900 text-zinc-900 hover:text-white border border-zinc-300 hover:border-zinc-900 px-5 py-2.5 text-sm sm:text-[15px] font-bold transition shadow-xs"
            >
              {CATEGORY_LABELS[cat]}
            </a>
          ))}
        </div>

        <div className="mt-7 flex flex-wrap items-center justify-center gap-3">
          <a
            href={withBase(base, 'catalogo/')}
            className="inline-flex items-center gap-2 rounded-full bg-zinc-900 hover:bg-zinc-800 text-white font-bold text-base px-8 py-3.5 shadow-md transition"
          >
            <span>Explorar Catálogo</span>
            <ArrowRight className="w-4 h-4 text-[#FACC15]" />
          </a>
          <a
            href={withBase(base, 'nosotros/')}
            className="inline-flex items-center justify-center rounded-full bg-white hover:bg-[#FACC15] text-zinc-900 border-2 border-zinc-900 font-bold text-base px-7 py-3.5 transition"
          >
            Sobre Nosotros
          </a>
        </div>
      </section>
    </div>
  );
}