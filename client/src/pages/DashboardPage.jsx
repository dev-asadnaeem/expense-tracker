import { useEffect, useState } from 'react';
import { Plus, DollarSign, Hash, Layers, BarChart3 } from 'lucide-react';
import { apiFetch } from '../api';
import ExpenseFormModal from '../components/ExpenseFormModal';

export default function DashboardPage({ showToast }) {
  const [summary, setSummary] = useState(null);
  const [loading, setLoading] = useState(true);
  const [modalOpen, setModalOpen] = useState(false);

  const loadSummary = async () => {
    setLoading(true);
    try {
      const data = await apiFetch('/api/expenses/summary');
      setSummary(data);
    } catch (err) {
      showToast(err.message, 'error');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadSummary();
  }, []);

  const handleQuickAdd = async (payload) => {
    await apiFetch('/api/expenses', {
      method: 'POST',
      body: JSON.stringify(payload),
    });
    showToast('Expense added!');
    loadSummary();
  };

  if (loading) {
    return <div className="py-12 text-center text-slate-500">Loading dashboard...</div>;
  }

  const maxMonthly = Math.max(1, ...(summary?.monthly?.map((m) => m.total) || [1]));

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold text-slate-900">Dashboard</h1>
        <button
          onClick={() => setModalOpen(true)}
          className="inline-flex items-center gap-2 rounded-lg bg-blue-600 px-4 py-2 text-sm font-semibold text-white hover:bg-blue-700"
        >
          <Plus className="h-4 w-4" />
          Quick Add
        </button>
      </div>

      {/* Stat Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
        <div className="bg-white rounded-xl border border-slate-200 p-5 flex items-center gap-4">
          <div className="p-3 rounded-lg bg-blue-50 text-blue-600">
            <DollarSign className="h-6 w-6" />
          </div>
          <div>
            <p className="text-sm text-slate-500">Total Spent</p>
            <p className="text-2xl font-bold text-slate-900">
              {(summary?.total_amount || 0).toFixed(2)}
            </p>
          </div>
        </div>
        <div className="bg-white rounded-xl border border-slate-200 p-5 flex items-center gap-4">
          <div className="p-3 rounded-lg bg-emerald-50 text-emerald-600">
            <Hash className="h-6 w-6" />
          </div>
          <div>
            <p className="text-sm text-slate-500">Record Count</p>
            <p className="text-2xl font-bold text-slate-900">{summary?.total_count || 0}</p>
          </div>
        </div>
        <div className="bg-white rounded-xl border border-slate-200 p-5 flex items-center gap-4">
          <div className="p-3 rounded-lg bg-amber-50 text-amber-600">
            <Layers className="h-6 w-6" />
          </div>
          <div>
            <p className="text-sm text-slate-500">Categories Used</p>
            <p className="text-2xl font-bold text-slate-900">{summary?.categories?.length || 0}</p>
          </div>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Monthly Chart */}
        <div className="bg-white rounded-xl border border-slate-200 p-6">
          <div className="flex items-center gap-2 mb-4">
            <BarChart3 className="h-5 w-5 text-blue-600" />
            <h2 className="text-lg font-bold text-slate-900">Monthly Spending</h2>
          </div>
          {summary?.monthly?.length ? (
            <div className="space-y-3">
              {summary.monthly.map((m) => (
                <div key={m.month}>
                  <div className="flex justify-between text-sm mb-1">
                    <span className="font-medium text-slate-700">{m.month}</span>
                    <span className="text-slate-600">{m.total.toFixed(2)}</span>
                  </div>
                  <div className="w-full bg-slate-100 rounded-full h-2.5">
                    <div
                      className="bg-blue-600 h-2.5 rounded-full"
                      style={{ width: `${Math.round((m.total / maxMonthly) * 100)}%` }}
                    />
                  </div>
                </div>
              ))}
            </div>
          ) : (
            <p className="text-sm text-slate-500">No monthly data yet.</p>
          )}
        </div>

        {/* Category Summary */}
        <div className="bg-white rounded-xl border border-slate-200 p-6">
          <h2 className="text-lg font-bold text-slate-900 mb-4">Category Summary</h2>
          {summary?.categories?.length ? (
            <div className="space-y-3">
              {summary.categories.map((c) => (
                <div
                  key={c.category}
                  className="flex items-center justify-between py-2 border-b border-slate-100 last:border-0"
                >
                  <div>
                    <p className="font-medium text-slate-800">{c.category}</p>
                    <p className="text-xs text-slate-500">{c.item_count} expenses</p>
                  </div>
                  <span className="font-semibold text-slate-900">{c.category_total.toFixed(2)}</span>
                </div>
              ))}
            </div>
          ) : (
            <p className="text-sm text-slate-500">No categories recorded yet.</p>
          )}
        </div>
      </div>

      {/* Recent Expenses */}
      <div className="bg-white rounded-xl border border-slate-200 p-6">
        <h2 className="text-lg font-bold text-slate-900 mb-4">Recent Expenses</h2>
        {summary?.recent?.length ? (
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead>
                <tr className="border-b border-slate-200 text-left text-slate-500">
                  <th className="py-2">Date</th>
                  <th className="py-2">Title</th>
                  <th className="py-2">Category</th>
                  <th className="py-2 text-right">Amount</th>
                </tr>
              </thead>
              <tbody>
                {summary.recent.map((exp) => (
                  <tr key={exp.id} className="border-b border-slate-100 last:border-0">
                    <td className="py-2.5 text-slate-600">{exp.expense_date}</td>
                    <td className="py-2.5 font-medium text-slate-900">{exp.title}</td>
                    <td className="py-2.5">
                      <span className="px-2 py-0.5 rounded-full text-xs font-medium bg-slate-100 text-slate-700">
                        {exp.category}
                      </span>
                    </td>
                    <td className="py-2.5 text-right font-semibold">{exp.amount.toFixed(2)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        ) : (
          <p className="text-sm text-slate-500">No recent expenses yet.</p>
        )}
      </div>

      <ExpenseFormModal
        isOpen={modalOpen}
        onClose={() => setModalOpen(false)}
        onSubmit={handleQuickAdd}
      />
    </div>
  );
}
