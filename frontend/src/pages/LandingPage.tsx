import React from 'react';
import { Link } from 'react-router-dom';
import { motion } from 'framer-motion';
import {
  ShieldCheck,
  ScanSearch,
  AlertTriangle,
  Cpu,
  Bot,
  Sprout,
  CheckCircle2,
  ArrowRight,
  Microscope,
  Mail,
  MapPin,
} from 'lucide-react';
import { Navbar } from '../components/Navbar';
import { CROP_CATEGORIES } from '../utils/crops';
import { useLanguage } from '../store/languageContext';

const FAQS = [
  {
    q: 'Why does AgroShield AI reject some insects as "Unknown"?',
    a: 'Standard classifiers force every insect—including beneficial honeybees or ladybird beetles—into one of the known pest classes. AgroShield AI combines YOLO confidence with feature-distance prototype matching to flag unseen or uncertain insects safely.',
  },
  {
    q: 'Does AgroShield AI automatically recommend chemical pesticides?',
    a: 'No. We follow Integrated Pest Management (IPM) principles. Non-chemical and biological controls are prioritized. For unknown, beneficial, or uncertain detections, chemical recommendations are completely disabled and the case is routed to an agricultural expert.',
  },
  {
    q: 'Can it run offline in rural fields without internet?',
    a: 'Yes. The edge service exports YOLO models to ONNX/Quantized formats for Raspberry Pi and Jetson Nano, stores local SQLite history and offline agricultural knowledge, and synchronizes when connectivity returns.',
  },
];

export const LandingPage: React.FC = () => {
  const { t } = useLanguage();

  return (
    <div className="min-h-screen bg-[#F8FAF7] text-[#14281D] dark:bg-slate-950 dark:text-slate-100">
      <Navbar />

      {/* Hero Section */}
      <section className="relative overflow-hidden border-b border-emerald-100 bg-white py-16 lg:py-24 dark:border-slate-800 dark:bg-slate-900">
        <div className="mx-auto grid max-w-7xl items-center gap-12 px-4 sm:px-6 lg:grid-cols-2 lg:px-8">
          <motion.div initial={{ opacity: 0, y: 16 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.45 }}>
            <span className="inline-flex items-center gap-2 rounded-full border border-emerald-200 bg-emerald-50 px-3.5 py-1 text-xs font-semibold text-[#166534] dark:border-emerald-800 dark:bg-emerald-950/60 dark:text-emerald-300">
              <ShieldCheck className="h-3.5 w-3.5" /> {t('hero.badge')}
            </span>
            <h1 className="mt-4 text-4xl font-extrabold tracking-tight sm:text-5xl">
              {t('hero.title')}
            </h1>
            <p className="mt-4 text-base leading-relaxed text-slate-600 sm:text-lg dark:text-slate-300">
              {t('hero.desc')}
            </p>
            <div className="mt-8 flex flex-wrap gap-4">
              <Link
                to="/dashboard/detect"
                className="inline-flex items-center gap-2 rounded-xl bg-[#166534] px-6 py-3 text-sm font-semibold text-white shadow-sm hover:bg-emerald-800"
              >
                <ScanSearch className="h-4 w-4" /> {t('hero.cta_detect')}
              </Link>
              <a
                href="#how-it-works"
                className="inline-flex items-center gap-2 rounded-xl border border-emerald-200 bg-white px-6 py-3 text-sm font-semibold text-[#166534] hover:bg-emerald-50 dark:border-slate-700 dark:bg-slate-800 dark:text-emerald-300"
              >
                {t('hero.cta_explore')} <ArrowRight className="h-4 w-4" />
              </a>
            </div>
          </motion.div>

          <div className="rounded-3xl border border-emerald-100 bg-[#F8FAF7] p-6 shadow-sm dark:border-slate-800 dark:bg-slate-950">
            <div className="grid gap-4 sm:grid-cols-2">
              <div className="rounded-2xl border border-emerald-200 bg-white p-4 dark:border-emerald-900 dark:bg-slate-900">
                <span className="inline-block rounded-full bg-emerald-100 px-2.5 py-0.5 text-xs font-bold text-[#166534]">
                  {t('hero.known_badge')}
                </span>
                <p className="mt-2 font-bold">{t('hero.known_title')}</p>
                <p className="text-xs italic text-slate-500">Spodoptera frugiperda</p>
                <p className="mt-2 text-xs text-slate-600 dark:text-slate-300">
                  {t('hero.known_desc')}
                </p>
              </div>
              <div className="rounded-2xl border border-amber-200 bg-white p-4 dark:border-amber-900 dark:bg-slate-900">
                <span className="inline-block rounded-full bg-amber-100 px-2.5 py-0.5 text-xs font-bold text-amber-800">
                  {t('hero.unknown_badge')}
                </span>
                <p className="mt-2 font-bold">{t('hero.unknown_title')}</p>
                <p className="text-xs italic text-slate-500">{t('hero.unknown_sub')}</p>
                <p className="mt-2 text-xs text-slate-600 dark:text-slate-300">
                  {t('hero.unknown_desc')}
                </p>
              </div>
            </div>
            <div className="mt-4 rounded-2xl bg-[#166534] p-4 text-white">
              <p className="text-xs font-semibold uppercase tracking-wider text-emerald-200">{t('hero.safety_label')}</p>
              <p className="mt-1 text-sm">{t('hero.safety_text')}</p>
            </div>
          </div>
        </div>
      </section>

      {/* Workflow & Known vs Unknown */}
      <section id="how-it-works" className="mx-auto max-w-7xl px-4 py-16 sm:px-6 lg:px-8">
        <div className="text-center">
          <h2 className="text-3xl font-bold">{t('workflow.title')}</h2>
          <p className="mt-2 text-slate-600 dark:text-slate-400">{t('workflow.sub')}</p>
        </div>

        <div className="mt-10 grid gap-6 md:grid-cols-4">
          {[
            { icon: ScanSearch, title: t('workflow.s1_title'), desc: t('workflow.s1_desc') },
            { icon: Microscope, title: t('workflow.s2_title'), desc: t('workflow.s2_desc') },
            { icon: AlertTriangle, title: t('workflow.s3_title'), desc: t('workflow.s3_desc') },
            { icon: CheckCircle2, title: t('workflow.s4_title'), desc: t('workflow.s4_desc') },
          ].map((step) => {
            const Icon = step.icon;
            return (
              <div key={step.title} className="rounded-2xl border border-emerald-100 bg-white p-6 shadow-sm dark:border-slate-800 dark:bg-slate-900">
                <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-emerald-50 text-[#166534] dark:bg-emerald-950 dark:text-emerald-400">
                  <Icon className="h-5 w-5" />
                </div>
                <h3 className="mt-4 font-bold">{step.title}</h3>
                <p className="mt-2 text-sm text-slate-600 dark:text-slate-400">{step.desc}</p>
              </div>
            );
          })}
        </div>
      </section>

      {/* Supported Crops & Edge + AI */}
      <section className="border-y border-emerald-100 bg-white py-16 dark:border-slate-800 dark:bg-slate-900">
        <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8">
          <div className="grid gap-10 lg:grid-cols-2">
            <div>
              <h2 className="text-2xl font-bold flex items-center gap-2">
                <Sprout className="h-6 w-6 text-[#166534]" /> {t('crops.title')}
              </h2>
              <p className="mt-2 text-sm text-slate-600 dark:text-slate-400">{t('crops.sub')}</p>
              <div className="mt-5 flex flex-wrap gap-2">
                {CROP_CATEGORIES.map((g) => (
                  <span
                    key={g.category}
                    className="rounded-full border border-emerald-200 bg-[#F8FAF7] px-3.5 py-1.5 text-xs font-semibold text-[#14281D] dark:border-slate-700 dark:bg-slate-800 dark:text-slate-200"
                  >
                    {g.category} ({g.crops.length})
                  </span>
                ))}
              </div>
            </div>

            <div className="grid gap-4 sm:grid-cols-2">
              <div className="rounded-2xl border border-emerald-100 bg-[#F8FAF7] p-5 dark:border-slate-800 dark:bg-slate-950">
                <Bot className="h-6 w-6 text-[#166534]" />
                <h3 className="mt-3 font-bold">{t('feat.bot_title')}</h3>
                <p className="mt-1 text-sm text-slate-600 dark:text-slate-400">{t('feat.bot_desc')}</p>
              </div>
              <div className="rounded-2xl border border-emerald-100 bg-[#F8FAF7] p-5 dark:border-slate-800 dark:bg-slate-950">
                <Cpu className="h-6 w-6 text-[#166534]" />
                <h3 className="mt-3 font-bold">{t('feat.edge_title')}</h3>
                <p className="mt-1 text-sm text-slate-600 dark:text-slate-400">{t('feat.edge_desc')}</p>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* About / Research Objectives & FAQ */}
      <section id="about" className="mx-auto max-w-7xl px-4 py-16 sm:px-6 lg:px-8">
        <div className="grid gap-12 lg:grid-cols-2">
          <div>
            <h2 className="text-2xl font-bold">{t('about.title')}</h2>
            <ul className="mt-4 space-y-3 text-sm text-slate-700 dark:text-slate-300">
              <li className="flex gap-2">
                <CheckCircle2 className="h-4 w-4 shrink-0 text-[#22C55E] mt-0.5" />
                <span>{t('about.b1')}</span>
              </li>
              <li className="flex gap-2">
                <CheckCircle2 className="h-4 w-4 shrink-0 text-[#22C55E] mt-0.5" />
                <span>{t('about.b2')}</span>
              </li>
              <li className="flex gap-2">
                <CheckCircle2 className="h-4 w-4 shrink-0 text-[#22C55E] mt-0.5" />
                <span>{t('about.b3')}</span>
              </li>
            </ul>
          </div>

          <div>
            <h2 className="text-2xl font-bold">{t('faq.title')}</h2>
            <div className="mt-4 space-y-4">
              {FAQS.map((f) => (
                <div key={f.q} className="rounded-2xl border border-emerald-100 bg-white p-4 dark:border-slate-800 dark:bg-slate-900">
                  <p className="font-semibold text-sm">{f.q}</p>
                  <p className="mt-1.5 text-sm text-slate-600 dark:text-slate-400">{f.a}</p>
                </div>
              ))}
            </div>
          </div>
        </div>
      </section>

      {/* Footer */}
      <footer className="border-t border-emerald-100 bg-white py-10 dark:border-slate-800 dark:bg-slate-900">
        <div className="mx-auto flex max-w-7xl flex-col justify-between gap-6 px-4 sm:flex-row sm:px-6 lg:px-8">
          <div>
            <p className="font-bold text-[#166534]">AgroShield AI</p>
            <p className="text-xs text-slate-500">Detect Smart. Protect Crops. Grow Better.</p>
          </div>
          <div className="flex flex-wrap gap-6 text-xs text-slate-600 dark:text-slate-400">
            <span className="flex items-center gap-1.5"><Mail className="h-3.5 w-3.5" /> support@agroshield.ai</span>
            <span className="flex items-center gap-1.5"><MapPin className="h-3.5 w-3.5" /> India Agricultural Research Initiative</span>
          </div>
        </div>
      </footer>
    </div>
  );
};
