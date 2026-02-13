import { useEffect, useState } from 'react';
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer } from 'recharts';
import { api } from '../lib/api';

type Run = { id: number; status: string; aggregate_score?: number; created_at: string };

export function Dashboard() {
  const [runs, setRuns] = useState<Run[]>([]);
  const [loading, setLoading] = useState(false);

  const refresh = async () => {
    const { data } = await api.get('/runs');
    setRuns(data);
  };

  useEffect(() => {
    refresh();
    const id = setInterval(refresh, 4000);
    return () => clearInterval(id);
  }, []);

  const createDemoRun = async () => {
    setLoading(true);
    await api.post('/runs', {
      model_targets: [
        { name: 'ChatGPT-Web', platform: 'manual', url: 'https://chat.openai.com' },
        { name: 'Claude-Web', platform: 'manual', url: 'https://claude.ai' },
        { name: 'Gemini-Web', platform: 'manual', url: 'https://gemini.google.com' }
      ],
      config: { limit: 24, parallelism: 3, randomize: true, categories: [], difficulties: [] }
    });
    await refresh();
    setLoading(false);
  };

  return (
    <main className="min-h-screen p-8 bg-gradient-to-br from-slate-950 via-slate-900 to-indigo-950">
      <header className="flex justify-between items-center mb-8">
        <div>
          <h1 className="text-3xl font-bold">LLM Browser Testing Platform</h1>
          <p className="text-slate-300">Evaluate ChatGPT, Claude, Gemini via real browser workflows.</p>
        </div>
        <button onClick={createDemoRun} disabled={loading} className="bg-indigo-500 hover:bg-indigo-400 px-4 py-2 rounded-lg font-semibold">
          {loading ? 'Launching...' : 'Start Benchmark Run'}
        </button>
      </header>

      <section className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-6">
        {['Reasoning','Safety','Speed'].map((k) => (
          <div key={k} className="bg-slate-800/80 rounded-xl p-4 border border-slate-700">
            <h3 className="text-lg font-semibold">{k}</h3>
            <p className="text-2xl font-bold text-emerald-300">{Math.floor(Math.random()*20+75)}%</p>
          </div>
        ))}
      </section>

      <section className="bg-slate-800/80 rounded-xl p-4 border border-slate-700 h-80">
        <h2 className="text-xl mb-3">Historical Aggregate Scores</h2>
        <ResponsiveContainer width="100%" height="100%">
          <BarChart data={runs.map((r) => ({ name: `Run ${r.id}`, score: r.aggregate_score || 0 }))}>
            <XAxis dataKey="name" stroke="#cbd5e1" />
            <YAxis stroke="#cbd5e1" />
            <Tooltip />
            <Bar dataKey="score" fill="#60a5fa" />
          </BarChart>
        </ResponsiveContainer>
      </section>

      <section className="mt-6 bg-slate-900/70 rounded-xl border border-slate-700">
        <table className="w-full text-sm">
          <thead className="bg-slate-800 text-left"><tr><th className="p-3">Run</th><th>Status</th><th>Score</th><th>Created</th></tr></thead>
          <tbody>
          {runs.map((r) => (
            <tr key={r.id} className="border-t border-slate-800"><td className="p-3">#{r.id}</td><td>{r.status}</td><td>{r.aggregate_score ?? '-'}</td><td>{new Date(r.created_at).toLocaleString()}</td></tr>
          ))}
          </tbody>
        </table>
      </section>
    </main>
  );
}
