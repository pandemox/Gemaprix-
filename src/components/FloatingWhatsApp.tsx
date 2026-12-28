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
      aria-label={count > 0 ? 'Ver lista de consulta para WhatsApp' : 'Consultar por WhatsApp'}
      className="fixed bottom-5 right-5 z-40 inline-flex items-center gap-2.5 rounded-full bg-[#00B87C] hover:bg-[#009E69] text-white px-4 py-3.5 shadow-lg shadow-emerald-900/20 transition hover:scale-[1.03]"
    >
      <MessageCircle className="w-6 h-6 shrink-0" />
      <span className="hidden sm:inline text-sm font-semibold">
        {count > 0 ? `Enviar consulta (${count})` : 'Consultar por WhatsApp'}
      </span>
      {count > 0 && (
        <span className="sm:hidden inline-flex items-center justify-center min-w-5 h-5 px-1 rounded-full bg-white text-[#072133] text-xs font-bold">
          {count}
        </span>
      )}
    </a>
  );
}
