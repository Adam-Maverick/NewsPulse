'use client';

import { Category, CATEGORY_COLORS, Article } from '@/types/article';
import { cn } from '@/lib/utils';
import { 
  Zap, 
  Bot, 
  Scale, 
  FlaskConical, 
  Briefcase, 
  HelpCircle,
  Layers,
  X
} from 'lucide-react';

interface CategoryFilterProps {
  selectedCategory: string;
  selectedSource: string;
  articles: Article[];
  onCategoryChange: (category: string) => void;
  onSourceChange: (source: string) => void;
  timeRange: string;
  onTimeRangeChange: (range: string) => void;
}

const CATEGORY_ICONS: Record<string, typeof Zap> = {
  all: Layers,
  AI_ML: Zap,
  Robotics: Bot,
  Policy: Scale,
  Research: FlaskConical,
  Business: Briefcase,
  Other: HelpCircle,
};

const CATEGORIES: { value: string; label: string }[] = [
  { value: 'all', label: 'All' },
  { value: 'AI_ML', label: 'AI / ML' },
  { value: 'Robotics', label: 'Robotics' },
  { value: 'Policy', label: 'Policy' },
  { value: 'Research', label: 'Research' },
  { value: 'Business', label: 'Business' },
  { value: 'Other', label: 'Other' },
];

const SOURCES: { value: string; label: string }[] = [
  { value: 'all', label: 'All Sources' },
  { value: 'bens_bites', label: "Ben's Bites" },
  { value: 'techcrunch_ai', label: 'TechCrunch AI' },
  { value: 'reddit_ml', label: 'r/MachineLearning' },
  { value: 'reddit_ai', label: 'r/artificial' },
  { value: 'reddit_singularity', label: 'r/Singularity' },
];

const TIME_RANGES = [
  { value: '24', label: '24h' },
  { value: '168', label: '7d' },
  { value: '720', label: '30d' },
];

export function CategoryFilter({
  selectedCategory,
  selectedSource,
  articles,
  onCategoryChange,
  onSourceChange,
  timeRange,
  onTimeRangeChange,
}: CategoryFilterProps) {
  // Calculate counts for each category
  const getCategoryCount = (category: string) => {
    if (category === 'all') return articles.length;
    return articles.filter(a => a.category === category).length;
  };

  const hasActiveFilters = selectedCategory !== 'all' || selectedSource !== 'all';

  const clearFilters = () => {
    onCategoryChange('all');
    onSourceChange('all');
  };

  return (
    <div className="space-y-4">
      {/* Top Row: Category Pills + Time Range */}
      <div className="flex flex-col lg:flex-row lg:items-center lg:justify-between gap-4">
        {/* Category Pills */}
        <div className="flex flex-wrap gap-2">
          {CATEGORIES.map((cat) => {
            const isSelected = selectedCategory === cat.value;
            const Icon = CATEGORY_ICONS[cat.value];
            const count = getCategoryCount(cat.value);
            const colors = cat.value === 'all' 
              ? { bg: 'bg-indigo-600', text: 'text-white', border: 'border-indigo-600' }
              : CATEGORY_COLORS[cat.value as Category] || CATEGORY_COLORS.Other;
            
            return (
              <button
                key={cat.value}
                onClick={() => onCategoryChange(cat.value)}
                className={cn(
                  "flex items-center gap-2 px-3 py-2 rounded-xl text-sm font-medium transition-all",
                  isSelected
                    ? `${colors.bg} ${colors.text} border ${colors.border}`
                    : 'bg-[#12121a] border border-slate-800 text-slate-400 hover:border-slate-700 hover:text-white'
                )}
              >
                <Icon className="h-4 w-4" />
                <span>{cat.label}</span>
                <span className={cn(
                  "px-1.5 py-0.5 rounded-md text-xs",
                  isSelected ? "bg-white/20" : "bg-slate-800 text-slate-500"
                )}>
                  {count}
                </span>
              </button>
            );
          })}
        </div>

        {/* Time Range Selector */}
        <div className="flex items-center gap-2 bg-[#12121a] rounded-xl p-1 border border-slate-800">
          {TIME_RANGES.map((range) => (
            <button
              key={range.value}
              onClick={() => onTimeRangeChange(range.value)}
              className={cn(
                "px-3 py-1.5 rounded-lg text-sm font-medium transition-all",
                timeRange === range.value
                  ? "bg-indigo-600 text-white"
                  : "text-slate-400 hover:text-white"
              )}
            >
              {range.label}
            </button>
          ))}
        </div>
      </div>

      {/* Bottom Row: Source Filter + Clear */}
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-3">
          <span className="text-sm text-slate-500">Source:</span>
          <select
            value={selectedSource}
            onChange={(e) => onSourceChange(e.target.value)}
            className="bg-[#12121a] border border-slate-800 rounded-xl px-4 py-2 text-sm text-white focus:border-indigo-500 focus:outline-none"
          >
            {SOURCES.map((source) => (
              <option key={source.value} value={source.value}>
                {source.label}
              </option>
            ))}
          </select>
        </div>

        {/* Clear Filters */}
        {hasActiveFilters && (
          <button
            onClick={clearFilters}
            className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-sm text-slate-400 hover:text-white hover:bg-slate-800 transition-all"
          >
            <X className="h-4 w-4" />
            Clear filters
          </button>
        )}
      </div>
    </div>
  );
}
