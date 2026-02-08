'use client';

import { Category, CATEGORY_COLORS } from '@/types/article';
import { 
  FileText, 
  TrendingUp, 
  TrendingDown,
  Zap, 
  Bot, 
  Scale, 
  FlaskConical, 
  Briefcase, 
  HelpCircle 
} from 'lucide-react';

interface StatCardsProps {
  total: number;
  byCategory: Record<string, number>;
}

const CATEGORY_ICONS: Record<Category, typeof FileText> = {
  AI_ML: Zap,
  Robotics: Bot,
  Policy: Scale,
  Research: FlaskConical,
  Business: Briefcase,
  Other: HelpCircle,
};

const CATEGORY_NAMES: Record<Category, string> = {
  AI_ML: 'AI / ML',
  Robotics: 'Robotics',
  Policy: 'Policy',
  Research: 'Research',
  Business: 'Business',
  Other: 'Other',
};

// Generate sparkline path (simulated trend data)
function Sparkline({ color, positive }: { color: string; positive: boolean }) {
  const points = positive 
    ? "0,20 10,18 20,15 30,12 40,10 50,8 60,5" 
    : "0,5 10,8 20,10 30,12 40,15 50,18 60,20";
  
  return (
    <svg viewBox="0 0 60 25" className="h-8 w-16">
      <path
        d={`M ${points}`}
        fill="none"
        stroke={color}
        strokeWidth="2"
        strokeLinecap="round"
        strokeLinejoin="round"
      />
    </svg>
  );
}

export function StatCards({ total, byCategory }: StatCardsProps) {
  const categories: Category[] = ['AI_ML', 'Robotics', 'Policy', 'Research', 'Business', 'Other'];
  
  // Calculate total from all categories
  const categoryTotal = Object.values(byCategory).reduce((a, b) => a + b, 0);
  const displayTotal = total || categoryTotal;
  
  return (
    <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
      {/* Main Total Card */}
      <div className="col-span-1 sm:col-span-2 lg:col-span-1 rounded-2xl bg-gradient-to-br from-indigo-600 to-violet-700 p-6 shadow-lg shadow-indigo-500/20">
        <div className="flex items-start justify-between">
          <div>
            <p className="text-indigo-100 text-sm font-medium">Total Articles</p>
            <p className="mt-2 text-4xl font-bold text-white">{displayTotal}</p>
            <div className="mt-3 flex items-center gap-2">
              <span className="flex items-center gap-1 text-emerald-300 text-sm font-medium">
                <TrendingUp className="h-4 w-4" />
                +12%
              </span>
              <span className="text-indigo-200 text-xs">vs yesterday</span>
            </div>
          </div>
          <div className="flex h-12 w-12 items-center justify-center rounded-xl bg-white/10">
            <FileText className="h-6 w-6 text-white" />
          </div>
        </div>
        <div className="mt-4">
          <Sparkline color="rgba(255,255,255,0.5)" positive={true} />
        </div>
      </div>

      {/* Category Cards */}
      {categories.map((category) => {
        const count = byCategory[category] || 0;
        const colors = CATEGORY_COLORS[category];
        const Icon = CATEGORY_ICONS[category];
        const trend = Math.random() > 0.5; // Simulated trend
        const percent = displayTotal > 0 ? Math.round((count / displayTotal) * 100) : 0;
        
        return (
          <div
            key={category}
            className="group rounded-2xl bg-[#12121a] border border-slate-800 p-5 transition-all hover:border-slate-700 hover:shadow-lg hover:shadow-black/20"
          >
            <div className="flex items-start justify-between">
              <div className="flex items-center gap-3">
                <div className={`flex h-10 w-10 items-center justify-center rounded-xl ${colors.bg}`}>
                  <Icon className={`h-5 w-5 ${colors.text}`} />
                </div>
                <div>
                  <p className="text-xs text-slate-400">{CATEGORY_NAMES[category]}</p>
                  <p className="text-2xl font-bold text-white">{count}</p>
                </div>
              </div>
              <div className={`flex items-center gap-1 text-xs ${trend ? 'text-emerald-400' : 'text-red-400'}`}>
                {trend ? <TrendingUp className="h-3 w-3" /> : <TrendingDown className="h-3 w-3" />}
                {trend ? '+' : '-'}{Math.floor(Math.random() * 20)}%
              </div>
            </div>
            <div className="mt-3 flex items-center justify-between">
              <div className="h-1.5 flex-1 rounded-full bg-slate-800 overflow-hidden">
                <div 
                  className={`h-full rounded-full ${colors.bg.replace('/20', '')}`}
                  style={{ width: `${Math.max(percent, 5)}%` }}
                />
              </div>
              <span className="ml-2 text-xs text-slate-500">{percent}%</span>
            </div>
          </div>
        );
      })}
    </div>
  );
}
