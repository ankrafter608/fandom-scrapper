"use client";

import { useState, useEffect } from "react";
import { Search, Download, Loader2, CheckCircle2, AlertCircle, Globe, History, Settings } from "lucide-react";
import { motion, AnimatePresence } from "framer-motion";

export default function Home() {
    const [wiki, setWiki] = useState("");
    const [limit, setLimit] = useState(0);
    const [jobId, setJobId] = useState<string | null>(null);
    const [status, setStatus] = useState<any>(null);
    const [loading, setLoading] = useState(false);
    const [history, setHistory] = useState<any[]>([]);

    const startScrape = async () => {
        setLoading(true);
        setStatus(null);
        try {
            const res = await fetch("http://localhost:1337/scrape", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ wiki, limit: limit || null }),
            });
            const data = await res.json();
            setJobId(data.job_id);
            setHistory(prev => [{ id: data.job_id, wiki, date: new Date().toLocaleTimeString() }, ...prev]);
        } catch (err) {
            alert("Error: Backend is not reachable. Run 'python server.py' first!");
        }
        setLoading(false);
    };

    useEffect(() => {
        if (!jobId) return;

        const interval = setInterval(async () => {
            try {
                const res = await fetch(`http://localhost:1337/status/${jobId}`);
                const data = await res.json();
                setStatus(data);
                if (data.status === "completed" || data.status === "failed") {
                    clearInterval(interval);
                }
            } catch (err) {
                console.error(err);
            }
        }, 1000);

        return () => clearInterval(interval);
    }, [jobId]);

    return (
        <div className="min-h-screen bg-[#020617] text-slate-200 font-sans selection:bg-cyan-500/30">
            {/* Background decoration */}
            <div className="fixed inset-0 overflow-hidden pointer-events-none">
                <div className="absolute top-[-10%] left-[-10%] w-[40%] h-[40%] bg-cyan-500/10 rounded-full blur-[120px]" />
                <div className="absolute bottom-[-10%] right-[-10%] w-[40%] h-[40%] bg-blue-600/10 rounded-full blur-[120px]" />
            </div>

            <header className="relative z-10 border-b border-white/5 bg-slate-950/50 backdrop-blur-md px-6 py-4 flex items-center justify-between">
                <div className="flex items-center gap-3">
                    <div className="w-10 h-10 bg-gradient-to-br from-cyan-400 to-blue-600 rounded-xl flex items-center justify-center shadow-lg shadow-cyan-500/20">
                        <Globe className="text-white w-6 h-6" />
                    </div>
                    <h1 className="text-xl font-bold bg-gradient-to-r from-white to-slate-400 bg-clip-text text-transparent">
                        Fandom Perfection <span className="text-xs font-normal text-cyan-500 ml-2 py-0.5 px-2 bg-cyan-500/10 border border-cyan-500/20 rounded-full">v2.0</span>
                    </h1>
                </div>
                <div className="flex items-center gap-4 text-sm text-slate-400">
                    <button className="hover:text-white transition-colors flex items-center gap-1.5"><History size={16} /> History</button>
                    <button className="hover:text-white transition-colors flex items-center gap-1.5"><Settings size={16} /> Settings</button>
                </div>
            </header>

            <main className="relative z-10 max-w-5xl mx-auto px-6 py-12 grid grid-cols-1 lg:grid-cols-3 gap-12">
                {/* Left Column: Form */}
                <div className="lg:col-span-2 space-y-8">
                    <section className="space-y-6">
                        <div className="space-y-2">
                            <h2 className="text-3xl font-extrabold tracking-tight text-white">Скачай всё в один клик.</h2>
                            <p className="text-slate-400 text-lg">Просто введи название вики (например, <code className="text-cyan-400 bg-cyan-400/5 px-1.5 py-0.5 rounded">one-punch-man</code>) и я соберу все статьи, инфобоксы и изображения автоматически.</p>
                        </div>

                        <div className="p-6 rounded-2xl bg-slate-900/50 border border-white/5 shadow-2xl space-y-4">
                            <div>
                                <label className="block text-xs font-semibold text-slate-500 uppercase tracking-widest mb-2">Wiki Identifier</label>
                                <div className="relative group">
                                    <Search className="absolute left-4 top-1/2 -translate-y-1/2 text-slate-500 group-focus-within:text-cyan-400 transition-colors" size={20} />
                                    <input
                                        type="text"
                                        placeholder="e.g. harrypotter, minecraft, witcher"
                                        className="w-full bg-slate-950/50 border border-white/10 rounded-xl py-4 pl-12 pr-4 text-white focus:ring-2 focus:ring-cyan-500 transition-all outline-none text-lg"
                                        value={wiki}
                                        onChange={(e) => setWiki(e.target.value)}
                                    />
                                </div>
                            </div>

                            <div className="grid grid-cols-2 gap-4">
                                <div>
                                    <label className="block text-xs font-semibold text-slate-500 uppercase tracking-widest mb-2">Article Limit</label>
                                    <input
                                        type="number"
                                        placeholder="No limit"
                                        className="w-full bg-slate-950/50 border border-white/10 rounded-xl py-3 px-4 text-white focus:ring-2 focus:ring-cyan-500 transition-all outline-none"
                                        value={limit || ""}
                                        onChange={(e) => setLimit(parseInt(e.target.value) || 0)}
                                    />
                                </div>
                                <div>
                                    <label className="block text-xs font-semibold text-slate-500 uppercase tracking-widest mb-2">Format</label>
                                    <div className="flex h-[50px] bg-slate-950/50 border border-white/10 rounded-xl p-1 gap-1">
                                        <button className="flex-1 rounded-lg bg-white/5 text-white text-sm font-medium">JSON + MD</button>
                                    </div>
                                </div>
                            </div>

                            <motion.button
                                whileHover={{ scale: 1.01 }}
                                whileTap={{ scale: 0.98 }}
                                onClick={startScrape}
                                disabled={loading || !wiki || (status?.status === "scraping" && status?.status !== "completed")}
                                className="w-full py-4 rounded-xl bg-gradient-to-r from-cyan-500 to-blue-600 hover:from-cyan-400 hover:to-blue-500 disabled:opacity-30 disabled:cursor-not-allowed text-white font-bold text-lg shadow-xl shadow-cyan-500/20 flex items-center justify-center gap-3 transition-all"
                            >
                                {loading ? <Loader2 className="animate-spin" /> : <Download size={22} />}
                                {loading ? "Инициализация..." : "Начать Полный Сбор"}
                            </motion.button>
                        </div>
                    </section>

                    {/* Progress Display */}
                    <AnimatePresence>
                        {status && (
                            <motion.section
                                initial={{ opacity: 0, y: 20 }}
                                animate={{ opacity: 1, y: 0 }}
                                exit={{ opacity: 0, scale: 0.95 }}
                                className="p-8 rounded-2xl bg-slate-900 border border-white/10 shadow-2xl relative overflow-hidden"
                            >
                                {status.status === "completed" && (
                                    <div className="absolute top-0 right-0 p-4">
                                        <CheckCircle2 className="text-green-500 w-12 h-12 opacity-20" />
                                    </div>
                                )}

                                <div className="flex items-center gap-4 mb-8">
                                    <div className={`w-12 h-12 rounded-full flex items-center justify-center ${status.status === "failed" ? "bg-red-500/20 text-red-500" :
                                        status.status === "completed" ? "bg-green-500/20 text-green-500" :
                                            "bg-cyan-500/20 text-cyan-500"
                                        }`}>
                                        {status.status === "failed" ? <AlertCircle /> : status.status === "completed" ? <CheckCircle2 /> : <Loader2 className="animate-spin" />}
                                    </div>
                                    <div className="space-y-1">
                                        <h3 className="text-xl font-bold text-white capitalize">{status.status}</h3>
                                        <p className="text-slate-400 text-sm font-mono tracking-tight">{status.message}</p>
                                    </div>
                                </div>

                                <div className="space-y-4">
                                    <div className="flex justify-between items-end">
                                        <span className="text-sm font-medium text-slate-400">Progress</span>
                                        <span className="text-2xl font-black text-white">{Math.round((status.progress / (status.total || 1)) * 100)}%</span>
                                    </div>
                                    <div className="w-full bg-slate-950 h-3 rounded-full overflow-hidden border border-white/5">
                                        <motion.div
                                            className="h-full bg-gradient-to-r from-cyan-500 via-blue-500 to-indigo-500"
                                            initial={{ width: 0 }}
                                            animate={{ width: `${(status.progress / (status.total || 1)) * 100}%` }}
                                            transition={{ duration: 0.5 }}
                                        />
                                    </div>
                                    <div className="flex justify-between text-xs font-mono text-slate-500">
                                        <span>Processed: {status.progress} pages</span>
                                        <span>Total: {status.total} pages</span>
                                    </div>
                                </div>
                            </motion.section>
                        )}
                    </AnimatePresence>
                </div>

                {/* Right Column: Sidebar */}
                <div className="space-y-8 col-span-1">
                    <section className="bg-slate-950/40 border border-white/5 p-6 rounded-2xl">
                        <h3 className="text-sm font-bold text-slate-500 uppercase tracking-widest mb-4 flex items-center gap-2">
                            <History size={16} /> Последние задачи
                        </h3>
                        <div className="space-y-3">
                            {history.length === 0 ? (
                                <p className="text-slate-600 italic text-sm">История пуста...</p>
                            ) : history.map((h, i) => (
                                <div key={i} className="flex justify-between items-center p-3 bg-white/5 rounded-lg border border-white/5 group hover:border-cyan-500/30 transition-colors">
                                    <div>
                                        <p className="font-bold text-slate-200">{h.wiki}</p>
                                        <p className="text-[10px] text-slate-500 uppercase">{h.date}</p>
                                    </div>
                                    <div className="text-xs text-cyan-500 font-bold group-hover:underline cursor-pointer">Re-run</div>
                                </div>
                            ))}
                        </div>
                    </section>

                    <div className="p-6 rounded-2xl bg-gradient-to-br from-indigo-500/10 to-blue-500/10 border border-blue-500/20 space-y-4">
                        <h4 className="text-white font-bold">Нужна помощь?</h4>
                        <p className="text-sm text-slate-400">Для поиска используйте название вики из URL Fandom. Например, для <span className="text-white italic">onepunchman.fandom.com</span> используйте <span className="text-cyan-400 font-mono">onepunchman</span>.</p>
                    </div>
                </div>
            </main>
        </div>
    );
}
