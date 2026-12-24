import React, { useState } from 'react';
import { Bot, Send, X, Volume2, Mic, WifiOff } from 'lucide-react';
import { api } from '../services/api';
import { useAuth } from '../store/authContext';

interface Msg {
  sender: 'user' | 'assistant';
  content: string;
  isOffline?: boolean;
}

const SUGGESTED = [
  'What pest is affecting my crop?',
  'How can I control this pest naturally?',
  'Why was this insect classified as unknown?',
  'Is chemical treatment necessary?',
  'Explain IPM in Telugu',
];

export const FloatingAgroBot: React.FC = () => {
  const { user } = useAuth();
  const [open, setOpen] = useState(false);
  const [lang, setLang] = useState<'en' | 'te' | 'hi'>(user?.preferred_language || 'en');
  const [input, setInput] = useState('');
  const [sessionId, setSessionId] = useState<number | null>(null);
  const [loading, setLoading] = useState(false);
  const [messages, setMessages] = useState<Msg[]>([
    {
      sender: 'assistant',
      content:
        'Namaste! I am AgroBot. Ask me about crop pests, IPM recommendations, unknown insect rejections, or your detection reports.',
    },
  ]);

  if (!user) return null;

  const sendMessage = async (text: string) => {
    if (!text.trim() || loading) return;
    const userMsg: Msg = { sender: 'user', content: text };
    setMessages((prev) => [...prev, userMsg]);
    setInput('');
    setLoading(true);
    try {
      const { data } = await api.post('/agent/chat', {
        message: text,
        session_id: sessionId,
        language: lang,
      });
      setSessionId(data.session_id);
      setMessages((prev) => [
        ...prev,
        { sender: 'assistant', content: data.reply, isOffline: data.is_offline_mode },
      ]);
    } catch {
      setMessages((prev) => [
        ...prev,
        { sender: 'assistant', content: 'Unable to reach AgroBot service right now. Please try again.', isOffline: true },
      ]);
    } finally {
      setLoading(false);
    }
  };

  const speak = (text: string) => {
    if ('speechSynthesis' in window) {
      window.speechSynthesis.cancel();
      const utter = new SpeechSynthesisUtterance(text);
      utter.lang = lang === 'te' ? 'te-IN' : lang === 'hi' ? 'hi-IN' : 'en-IN';
      window.speechSynthesis.speak(utter);
    }
  };

  const startVoice = () => {
    const SR = (window as unknown as Record<string, unknown>).webkitSpeechRecognition || (window as unknown as Record<string, unknown>).SpeechRecognition;
    if (!SR) return;
    // eslint-disable-next-line @typescript-eslint/no-explicit-any
    const rec = new (SR as any)();
    rec.lang = lang === 'te' ? 'te-IN' : lang === 'hi' ? 'hi-IN' : 'en-IN';
    // eslint-disable-next-line @typescript-eslint/no-explicit-any
    rec.onresult = (e: any) => {
      const transcript = e.results[0][0].transcript;
      setInput(transcript);
    };
    rec.start();
  };

  return (
    <>
      {!open && (
        <button
          onClick={() => setOpen(true)}
          className="fixed bottom-5 right-5 z-40 flex items-center gap-2 rounded-full bg-[#166534] px-4 py-3 text-sm font-semibold text-white shadow-xl hover:bg-emerald-800"
        >
          <Bot className="h-5 w-5" />
          <span>Ask AgroBot</span>
        </button>
      )}

      {open && (
        <div className="fixed bottom-5 right-5 z-50 flex h-[500px] w-[360px] max-w-[calc(100vw-2rem)] flex-col overflow-hidden rounded-2xl border border-emerald-200 bg-white shadow-2xl dark:border-slate-700 dark:bg-slate-900">
          <div className="flex items-center justify-between bg-[#166534] px-4 py-3 text-white">
            <div className="flex items-center gap-2">
              <Bot className="h-5 w-5" />
              <div>
                <p className="text-sm font-bold">AgroBot AI</p>
                <p className="text-[11px] text-emerald-100">IPM &amp; Unknown-Aware Assistant</p>
              </div>
            </div>
            <div className="flex items-center gap-2">
              <select
                value={lang}
                onChange={(e) => setLang(e.target.value as 'en' | 'te' | 'hi')}
                className="rounded bg-emerald-800 px-1.5 py-0.5 text-xs text-white"
              >
                <option value="en">EN</option>
                <option value="te">తెలుగు</option>
                <option value="hi">हिन्दी</option>
              </select>
              <button onClick={() => setOpen(false)} aria-label="Close AgroBot">
                <X className="h-4 w-4" />
              </button>
            </div>
          </div>

          <div className="flex-1 space-y-3 overflow-y-auto p-3 text-sm">
            {messages.map((m, idx) => (
              <div
                key={idx}
                className={`flex flex-col ${m.sender === 'user' ? 'items-end' : 'items-start'}`}
              >
                <div
                  className={`max-w-[85%] rounded-xl px-3 py-2 whitespace-pre-wrap ${
                    m.sender === 'user'
                      ? 'bg-[#166534] text-white'
                      : 'bg-slate-100 text-slate-800 dark:bg-slate-800 dark:text-slate-100'
                  }`}
                >
                  {m.isOffline && (
                    <div className="mb-1 flex items-center gap-1 text-[11px] font-semibold text-amber-600">
                      <WifiOff className="h-3 w-3" /> Offline RAG Mode
                    </div>
                  )}
                  {m.content}
                </div>
                {m.sender === 'assistant' && (
                  <button
                    onClick={() => speak(m.content)}
                    className="mt-1 flex items-center gap-1 text-[11px] text-slate-500 hover:text-[#166534]"
                  >
                    <Volume2 className="h-3 w-3" /> Listen
                  </button>
                )}
              </div>
            ))}
            {loading && <div className="text-xs text-slate-400">AgroBot is thinking...</div>}
          </div>

          <div className="flex gap-1.5 overflow-x-auto border-t border-slate-100 px-3 py-2 dark:border-slate-800">
            {SUGGESTED.slice(0, 3).map((q) => (
              <button
                key={q}
                onClick={() => sendMessage(q)}
                className="shrink-0 rounded-full border border-emerald-200 bg-emerald-50 px-2.5 py-1 text-[11px] font-medium text-[#166534] hover:bg-emerald-100 dark:border-slate-700 dark:bg-slate-800 dark:text-emerald-300"
              >
                {q}
              </button>
            ))}
          </div>

          <form
            onSubmit={(e) => {
              e.preventDefault();
              sendMessage(input);
            }}
            className="flex items-center gap-2 border-t border-slate-200 p-2.5 dark:border-slate-800"
          >
            <button type="button" onClick={startVoice} className="rounded-lg p-2 text-slate-500 hover:bg-slate-100" aria-label="Voice input">
              <Mic className="h-4 w-4" />
            </button>
            <input
              value={input}
              onChange={(e) => setInput(e.target.value)}
              placeholder="Ask AgroBot..."
              className="flex-1 rounded-lg border border-slate-200 px-3 py-1.5 text-sm outline-none focus:border-[#166534] dark:border-slate-700 dark:bg-slate-800"
            />
            <button
              type="submit"
              disabled={loading}
              className="rounded-lg bg-[#166534] p-2 text-white hover:bg-emerald-800 disabled:opacity-50"
              aria-label="Send"
            >
              <Send className="h-4 w-4" />
            </button>
          </form>
        </div>
      )}
    </>
  );
};
