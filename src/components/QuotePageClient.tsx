import { useEffect, useState } from 'react';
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
