import React, { useEffect, useState } from 'react';
import { useLocation } from 'react-router-dom';
import { Bot, Send, WifiOff } from 'lucide-react';
import { api } from '../services/api';
import { useAuth } from '../store/authContext';

interface Msg {
  sender: 'user' | 'assistant';
  content: string;
  references?: string[];
  is_offline_mode?: boolean;
}

export const AssistantPage: React.FC = () => {
  const { user } = useAuth();
  const location = useLocation();
  const passedSessionId = (location.state as { sessionId?: number } | null)?.sessionId;

  const [lang, setLang] = useState<'en' | 'te' | 'hi'>(user?.preferred_language || 'en');
  const [input, setInput] = useState('');
  const [sessionId, setSessionId] = useState<number | null>(null);
  const [messages, setMessages] = useState<Msg[]>([]);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    api.get('/agent/history').then((res) => {
      if (res.data?.length) {
        setSessionId(res.data[0].session_id);
        setMessages(res.data[0].messages);
      }
    });
  }, []);

  const send = async (text: string) => {
    if (!text.trim() || loading) return;
    setMessages((p) => [...p, { sender: 'user', content: text }]);
    setInput('');
    setLoading(true);
    try {
      const { data } = await api.post('/agent/chat', {
        message: text,
        session_id: sessionId,
        language: lang,
        detection_session_id: passedSessionId || undefined,
      });
      setSessionId(data.session_id);
      setMessages((p) => [
        ...p,
        {
          sender: 'assistant',
          content: data.reply,
          references: data.references,
          is_offline_mode: data.is_offline_mode,
        },
      ]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="flex h-[calc(100vh-10rem)] flex-col rounded-2xl border border-emerald-100 bg-white dark:border-slate-800 dark:bg-slate-900">
      <div className="flex items-center justify-between border-b px-5 py-3 dark:border-slate-800">
        <div className="flex items-center gap-2">
          <Bot className="h-5 w-5 text-[#166534]" />
          <span className="font-bold">AgroBot — Multilingual Agricultural Assistant</span>
        </div>
        <select
          value={lang}
          onChange={(e) => setLang(e.target.value as 'en' | 'te' | 'hi')}
          className="rounded-lg border px-2.5 py-1 text-xs dark:border-slate-700 dark:bg-slate-800"
        >
          <option value="en">English</option>
          <option value="te">Telugu (తెలుగు)</option>
          <option value="hi">Hindi (हिन्दी)</option>
        </select>
      </div>

      <div className="flex-1 space-y-4 overflow-y-auto p-5">
        {messages.length === 0 && (
          <div className="text-center text-sm text-slate-400 mt-12">
            Ask AgroBot about pest identification, biological control, unknown insects, or your detection reports.
          </div>
        )}
        {messages.map((m, i) => (
          <div key={i} className={`flex flex-col ${m.sender === 'user' ? 'items-end' : 'items-start'}`}>
            <div
              className={`max-w-2xl rounded-2xl px-4 py-3 text-sm whitespace-pre-wrap ${
                m.sender === 'user' ? 'bg-[#166534] text-white' : 'bg-slate-100 dark:bg-slate-800'
              }`}
            >
              {m.is_offline_mode && (
                <p className="mb-1 flex items-center gap-1 text-xs font-semibold text-amber-600">
                  <WifiOff className="h-3 w-3" /> Offline RAG Mode
                </p>
              )}
              {m.content}
            </div>
            {m.references && m.references.length > 0 && (
              <p className="mt-1 text-[11px] text-slate-500">Sources: {m.references.join(' | ')}</p>
            )}
          </div>
        ))}
      </div>

      <form
        onSubmit={(e) => {
          e.preventDefault();
          send(input);
        }}
        className="flex gap-2 border-t p-3 dark:border-slate-800"
      >
        <input
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="Ask AgroBot in English, Telugu, or Hindi..."
          className="flex-1 rounded-xl border px-4 py-2 text-sm dark:border-slate-700 dark:bg-slate-800"
        />
        <button type="submit" disabled={loading} className="rounded-xl bg-[#166534] px-4 py-2 text-white">
          <Send className="h-4 w-4" />
        </button>
      </form>
    </div>
  );
};
