import { useEffect, useState } from 'react';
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
      aria-label={count > 0 ? 'Ver lista de consulta para WhatsApp' : 'Contactar por WhatsApp'}
      className="fixed bottom-5 right-5 z-40 inline-flex items-center gap-2.5 rounded-full bg-zinc-900 hover:bg-zinc-800 border-2 border-[#FACC15] text-white pl-2.5 pr-4 py-2 shadow-xl shadow-black/25 transition hover:scale-[1.03]"
    >
      <span className="inline-flex items-center justify-center w-9 h-9 rounded-full bg-[#FACC15] text-zinc-950 shrink-0">
        <MessageCircle className="w-5 h-5" />
      </span>
      <span className="hidden sm:inline text-sm font-extrabold tracking-tight">
        {count > 0 ? `Enviar consulta (${count})` : 'Contacto WhatsApp'}
      </span>
      {count > 0 && (
        <span className="sm:hidden inline-flex items-center justify-center min-w-6 h-6 px-1.5 rounded-full bg-[#FACC15] text-zinc-950 text-xs font-extrabold">
          {count}
        </span>
      )}
    </a>
  );
}