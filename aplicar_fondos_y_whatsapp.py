import os
import re

CAROUSEL_DIR = os.path.join("public", "assets", "carrusel")
os.makedirs(CAROUSEL_DIR, exist_ok=True)

def resolve_bg(index):
    for ext in [".jpg", ".jpeg", ".png", ".webp"]:
        candidate = os.path.join(CAROUSEL_DIR, f"fondo-{index}{ext}")
        if os.path.exists(candidate):
            return f"assets/carrusel/fondo-{index}{ext}"
    return f"assets/carrusel/fondo-{index}.jpg"

BG_1 = resolve_bg(1)
BG_2 = resolve_bg(2)
BG_3 = resolve_bg(3)
BG_4 = resolve_bg(4)

store_path = os.path.join("src", "lib", "store.ts")
with open(store_path, "r", encoding="utf-8") as f:
    store_content = f.read()

store_content = re.sub(
    r"export const WHATSAPP_NUMBER = '[^']+';",
    "export const WHATSAPP_NUMBER = '59174463195';",
    store_content
)

with open(store_path, "w", encoding="utf-8", newline="\n") as f:
    f.write(store_content)
print("Actualizado: src/lib/store.ts (WhatsApp 59174463195)")

hero_content = f"""import {{ useEffect, useState }} from 'react';
import {{
  ArrowRight,
  Award,
  Building2,
  CheckCircle2,
  ChevronLeft,
  ChevronRight,
  Compass,
  Pause,
  Play,
  ShieldCheck,
  Target
}} from 'lucide-react';
import {{
  LOGO_ASSET,
  syncLogoBackgroundColor,
  withBase
}} from '../lib/store';

interface Props {{
  base: string;
  totalProducts: number;
}}

interface ValueItem {{
  label: string;
  detail: string;
}}

interface SlideItem {{
  id: string;
  eyebrow: string;
  title: string;
  paragraphs: string[];
  highlights?: string[];
  values?: ValueItem[];
  background: string;
  icon: typeof Award;
}}

const SLIDES: SlideItem[] = [
  {{
    id: 'quienes-somos',
    eyebrow: 'Importadora y Distribuidora GEMAPRIX',
    title: '¿Quiénes Somos?',
    paragraphs: [
      'En IMPORTADORA Y DISTRIBUIDORA GEMAPRIX somos una empresa boliviana dedicada a la comercialización y distribución de productos y suministros para oficinas, empresas e instituciones. Contamos con una amplia variedad de productos en las líneas de papelería, material de escritorio, artículos de oficina, productos de limpieza, material eléctrico y suministros en general.',
      'Trabajamos con una visión orientada a la calidad, la eficiencia y la satisfacción de nuestros clientes, ofreciendo soluciones de abastecimiento con precios competitivos, atención personalizada y cumplimiento oportuno. En GEMAPRIX creemos que un buen servicio comienza con la confianza y se fortalece con cada compromiso cumplido.'
    ],
    highlights: [
      '1 año de recorrido en La Paz',
      'Precios competitivos',
      'Atención personalizada',
      'Cumplimiento oportuno'
    ],
    background: '{BG_1}',
    icon: Building2
  }},
  {{
    id: 'mision',
    eyebrow: 'Nuestro propósito institucional',
    title: 'Nuestra Misión',
    paragraphs: [
      'Brindar soluciones integrales de abastecimiento mediante la comercialización y distribución de productos de calidad, ofreciendo variedad, precios competitivos y un servicio eficiente que responda a las necesidades de nuestros clientes, contribuyendo al desarrollo y funcionamiento de empresas e instituciones.'
    ],
    highlights: [
      'Soluciones integrales',
      'Variedad de marcas líderes',
      'Servicio eficiente',
      'Respaldo con facturación IVA'
    ],
    background: '{BG_2}',
    icon: Target
  }},
  {{
    id: 'vision',
    eyebrow: 'Proyección a nivel nacional',
    title: 'Nuestra Visión',
    paragraphs: [
      'Consolidarnos como una empresa referente a nivel nacional en la comercialización y distribución de suministros para oficinas e instituciones, reconocida por nuestra calidad, confiabilidad, capacidad de respuesta e innovación, construyendo relaciones comerciales duraderas basadas en la excelencia y la satisfacción de nuestros clientes.'
    ],
    highlights: [
      'Referente a nivel nacional',
      'Calidad y confiabilidad',
      'Capacidad de respuesta',
      'Relaciones duraderas'
    ],
    background: '{BG_3}',
    icon: Compass
  }},
  {{
    id: 'experiencia',
    eyebrow: '1 año de recorrido en La Paz',
    title: 'Nuestra Experiencia',
    paragraphs: [
      'Contamos con 1 año de recorrido vendiendo con empresas nacionales en el área de La Paz y experiencia en la comercialización y provisión de bienes para instituciones públicas y empresas privadas, atendiendo diferentes requerimientos de abastecimiento. A través de nuestra participación en procesos de contratación y operaciones comerciales, hemos fortalecido nuestra capacidad de gestión, coordinación con proveedores, organización logística y cumplimiento de especificaciones técnicas y condiciones de entrega.',
      'Nuestra experiencia nos permite ofrecer soluciones oportunas, productos adecuados y un servicio responsable, respaldado por el compromiso de cumplir con las expectativas de nuestros clientes.'
    ],
    highlights: [
      'Ministerio de la Presidencia',
      'Órgano Electoral',
      'Órgano Judicial',
      'Empresas Nacionales en La Paz'
    ],
    background: '{BG_4}',
    icon: Award
  }},
  {{
    id: 'valores',
    eyebrow: 'Principios que nos representan',
    title: 'Nuestros Valores',
    paragraphs: [],
    values: [
      {{ label: 'Confianza', detail: 'Construimos relaciones comerciales transparentes y duraderas.' }},
      {{ label: 'Calidad', detail: 'Seleccionamos productos que responden a las necesidades de nuestros clientes.' }},
      {{ label: 'Compromiso', detail: 'Cumplimos con responsabilidad cada compromiso comercial.' }},
      {{ label: 'Eficiencia', detail: 'Ofrecemos soluciones ágiles y oportunas de abastecimiento.' }},
      {{ label: 'Orientación al cliente', detail: 'Trabajamos para satisfacer las expectativas de quienes confían en nosotros.' }}
    ],
    background: '{BG_2}',
    icon: ShieldCheck
  }}
];

export default function HeroCarousel({{ base, totalProducts }}: Props) {{
  const [activeIndex, setActiveIndex] = useState(0);
  const [paused, setPaused] = useState(false);

  useEffect(() => {{
    if (paused) return;
    const timer = window.setInterval(() => {{
      setActiveIndex((prev) => (prev + 1) % SLIDES.length);
    }}, 2000);
    return () => window.clearInterval(timer);
  }}, [paused]);

  const activeSlide = SLIDES[activeIndex];
  const SlideIcon = activeSlide.icon;

  return (
    <section className="relative overflow-hidden bg-[#072133] border-b border-[#072133]/20 lg:min-h-[calc(100svh-76px)] flex items-center">
      <div className="absolute inset-0 pointer-events-none select-none">
        {{SLIDES.map((slide, idx) => (
          <img
            key={{`${{slide.id}}-bg`}}
            src={{withBase(base, slide.background)}}
            alt=""
            aria-hidden="true"
            onError={{(e) => {{
              e.currentTarget.style.display = 'none';
            }}}}
            className={{`absolute inset-0 w-full h-full object-cover object-center transition-opacity duration-700 ${{
              idx === activeIndex ? 'opacity-100' : 'opacity-0'
            }}`}}
          />
        ))}}
        <div className="absolute inset-0 bg-gradient-to-r from-[#072133]/92 via-[#072133]/80 to-[#072133]/55" />
        <div className="absolute inset-0 bg-gradient-to-t from-[#072133]/85 via-transparent to-[#072133]/35" />
      </div>

      <div className="relative z-10 w-full max-w-[1400px] mx-auto px-5 sm:px-8 lg:px-12 py-8 sm:py-10">
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-8 lg:gap-12 items-center lg:min-h-[420px]">
          <div className="lg:col-span-8 flex flex-col justify-center">
            <div className="inline-flex self-start items-center gap-2 rounded-full bg-[#00B87C]/20 border border-[#00B87C]/45 backdrop-blur-sm px-4 py-1.5 text-xs sm:text-sm font-bold text-emerald-100">
              <SlideIcon className="w-4 h-4 text-[#00B87C] shrink-0" />
              <span>{{activeSlide.eyebrow}}</span>
            </div>

            <h1 className="mt-4 text-3xl sm:text-5xl lg:text-[52px] font-extrabold text-white tracking-tight leading-[1.08] drop-shadow-sm">
              {{activeSlide.title}}
            </h1>

            {{activeSlide.paragraphs.length > 0 && (
              <div className="mt-4 space-y-3 max-w-3xl">
                {{activeSlide.paragraphs.map((text, idx) => (
                  <p key={{idx}} className="text-sm sm:text-base lg:text-[17px] text-slate-100/95 leading-relaxed">
                    {{text}}
                  </p>
                ))}}
              </div>
            )}}

            {{activeSlide.values && (
              <div className="mt-4 grid grid-cols-1 sm:grid-cols-2 gap-2.5 max-w-3xl">
                {{activeSlide.values.map((val) => (
                  <div
                    key={{val.label}}
                    className="rounded-2xl bg-white/12 backdrop-blur-md border border-white/18 px-4 py-3 flex items-start gap-2.5"
                  >
                    <CheckCircle2 className="w-4 h-4 text-[#00B87C] shrink-0 mt-0.5" />
                    <p className="text-xs sm:text-sm text-slate-100 leading-snug">
                      <strong className="text-white font-extrabold">{{val.label}}:</strong> {{val.detail}}
                    </p>
                  </div>
                ))}}
              </div>
            )}}

            {{activeSlide.highlights && (
              <div className="mt-5 flex flex-wrap gap-2">
                {{activeSlide.highlights.map((item) => (
                  <span
                    key={{item}}
                    className="inline-flex items-center gap-1.5 rounded-full bg-white/12 backdrop-blur-md border border-white/20 px-3.5 py-1.5 text-xs sm:text-sm font-bold text-white"
                  >
                    <span className="w-2 h-2 rounded-full bg-[#00A8C6] shrink-0" />
                    {{item}}
                  </span>
                ))}}
              </div>
            )}}
          </div>

          <div className="lg:col-span-4 flex flex-col items-center justify-center text-center">
            <div className="w-full max-w-[300px] rounded-3xl bg-logo-surface/95 backdrop-blur-md border border-white/30 p-6 shadow-2xl">
              <img
                src={{withBase(base, LOGO_ASSET)}}
                alt="Importadora y Distribuidora GEMAPRIX"
                onLoad={{(e) => syncLogoBackgroundColor(e.currentTarget)}}
                className="w-44 sm:w-52 mx-auto h-auto object-contain"
              />
              <div className="mt-4 w-full grid grid-cols-3 gap-2 pt-4 border-t border-[#072133]/12">
                <div>
                  <span className="block text-lg sm:text-xl font-extrabold text-[#00B87C]">1 Año</span>
                  <span className="block text-[11px] font-semibold text-slate-600">En La Paz</span>
                </div>
                <div>
                  <span className="block text-lg sm:text-xl font-extrabold text-[#00A8C6]">{{totalProducts}}</span>
                  <span className="block text-[11px] font-semibold text-slate-600">Productos</span>
                </div>
                <div>
                  <span className="block text-lg sm:text-xl font-extrabold text-[#072133]">IVA</span>
                  <span className="block text-[11px] font-semibold text-slate-600">Facturado</span>
                </div>
              </div>
              <p className="mt-3 text-xs font-semibold text-slate-600">
                Ministerio de la Presidencia, Órgano Electoral, Órgano Judicial y empresas nacionales.
              </p>
            </div>
          </div>
        </div>

        <div className="mt-7 pt-5 border-t border-white/15 flex flex-wrap items-center justify-between gap-4">
          <div className="flex items-center gap-3">
            <div className="flex items-center gap-2">
              {{SLIDES.map((s, idx) => (
                <button
                  key={{s.id}}
                  type="button"
                  onClick={{() => setActiveIndex(idx)}}
                  aria-label={{`Ver ${{s.title}}`}}
                  className={{`h-2.5 rounded-full transition-all cursor-pointer ${{
                    idx === activeIndex ? 'w-10 bg-[#00B87C]' : 'w-2.5 bg-white/35 hover:bg-white/60'
                  }}`}}
                />
              ))}}
            </div>
            <div className="flex items-center gap-1.5 ml-2">
              <button
                type="button"
                onClick={{() => setActiveIndex((prev) => (prev - 1 + SLIDES.length) % SLIDES.length)}}
                aria-label="Anterior"
                className="w-9 h-9 rounded-full border border-white/25 bg-white/10 backdrop-blur-sm hover:border-[#00A8C6] hover:bg-[#00A8C6]/25 inline-flex items-center justify-center text-white transition cursor-pointer"
              >
                <ChevronLeft className="w-4 h-4" />
              </button>
              <button
                type="button"
                onClick={{() => setActiveIndex((prev) => (prev + 1) % SLIDES.length)}}
                aria-label="Siguiente"
                className="w-9 h-9 rounded-full border border-white/25 bg-white/10 backdrop-blur-sm hover:border-[#00A8C6] hover:bg-[#00A8C6]/25 inline-flex items-center justify-center text-white transition cursor-pointer"
              >
                <ChevronRight className="w-4 h-4" />
              </button>
              <button
                type="button"
                onClick={{() => setPaused((p) => !p)}}
                aria-label={{paused ? 'Reanudar carrusel' : 'Pausar carrusel'}}
                className="w-9 h-9 rounded-full border border-white/25 bg-white/10 backdrop-blur-sm hover:border-[#00B87C] hover:bg-[#00B87C]/25 inline-flex items-center justify-center text-white transition cursor-pointer"
              >
                {{paused ? <Play className="w-4 h-4" /> : <Pause className="w-4 h-4" />}}
              </button>
            </div>
          </div>

          <div className="flex flex-wrap items-center gap-3">
            <a
              href={{withBase(base, 'nosotros/')}}
              className="inline-flex items-center justify-center rounded-full border border-white/30 bg-white/10 backdrop-blur-sm hover:bg-white hover:text-[#072133] text-white font-bold text-sm px-5 py-3 transition"
            >
              Conocer más de GEMAPRIX
            </a>
            <a
              href={{withBase(base, 'catalogo/')}}
              className="inline-flex items-center gap-2 rounded-full bg-[#00B87C] hover:bg-[#009E69] text-white font-bold text-sm px-6 py-3 shadow-lg shadow-emerald-950/30 transition"
            >
              <span>Ver Catálogo de Productos</span>
              <ArrowRight className="w-4 h-4" />
            </a>
          </div>
        </div>
      </div>
    </section>
  );
}}
"""

with open(os.path.join("src", "components", "HeroCarousel.tsx"), "w", encoding="utf-8", newline="\n") as f:
    f.write(hero_content)
print("Actualizado: src/components/HeroCarousel.tsx")

footer_path = os.path.join("src", "components", "Footer.astro")
with open(footer_path, "r", encoding="utf-8") as f:
    footer_content = f.read()

if "74463195" not in footer_content:
    footer_content = footer_content.replace(
        "<li>Horario: Lun a Vie 8:30 - 18:30 | Sáb 9:00 - 13:00</li>",
        "<li>WhatsApp: +591 74463195</li>\n        <li>Horario: Lun a Vie 8:30 - 18:30 | Sáb 9:00 - 13:00</li>"
    )
    with open(footer_path, "w", encoding="utf-8", newline="\n") as f:
        f.write(footer_content)
    print("Actualizado: src/components/Footer.astro")

contacto_path = os.path.join("src", "pages", "contacto.astro")
with open(contacto_path, "r", encoding="utf-8") as f:
    contacto_content = f.read()

if "74463195" not in contacto_content:
    contacto_content = contacto_content.replace(
        "Consultar por WhatsApp",
        "Consultar por WhatsApp (+591 74463195)"
    )
    with open(contacto_path, "w", encoding="utf-8", newline="\n") as f:
        f.write(contacto_content)
    print("Actualizado: src/pages/contacto.astro")

workflow_dir = os.path.join(".github", "workflows")
os.makedirs(workflow_dir, exist_ok=True)
workflow_yml = """name: Deploy GEMAPRIX to GitHub Pages

on:
  push:
    branches: [ main ]
  workflow_dispatch:

permissions:
  contents: read
  pages: write
  id-token: write

concurrency:
  group: pages
  cancel-in-progress: false

jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - name: Checkout
        uses: actions/checkout@v4
      - name: Setup Node
        uses: actions/setup-node@v4
        with:
          node-version: 20
          cache: npm
      - name: Install dependencies
        run: npm ci
      - name: Build Astro site
        run: npm run build
      - name: Upload artifact
        uses: actions/upload-pages-artifact@v3
        with:
          path: ./dist

  deploy:
    environment:
      name: github-pages
      url: ${{ steps.deployment.outputs.page_url }}
    needs: build
    runs-on: ubuntu-latest
    steps:
      - name: Deploy to GitHub Pages
        id: deployment
        uses: actions/deploy-pages@v4
"""

with open(os.path.join(workflow_dir, "deploy.yml"), "w", encoding="utf-8", newline="\n") as f:
    f.write(workflow_yml)
print("Creado: .github/workflows/deploy.yml")