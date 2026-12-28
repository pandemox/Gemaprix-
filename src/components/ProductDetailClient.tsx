import { useState } from 'react';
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
