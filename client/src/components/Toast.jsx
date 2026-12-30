import { CheckCircle2, XCircle, X } from 'lucide-react';

export default function Toast({ toast, onClose }) {
  if (!toast) return null;
  const isError = toast.type === 'error';

  return (
    <div className="fixed bottom-5 right-5 z-50 flex items-center gap-3 rounded-xl border px-4 py-3 shadow-lg transition-all bg-white border-slate-200">
      {isError ? (
        <XCircle className="h-5 w-5 text-red-600 shrink-0" />
      ) : (
        <CheckCircle2 className="h-5 w-5 text-emerald-600 shrink-0" />
      )}
      <span className="text-sm font-medium text-slate-800">{toast.message}</span>
      <button onClick={onClose} className="text-slate-400 hover:text-slate-600">
        <X className="h-4 w-4" />
      </button>
    </div>
  );
}
