export interface Article {
  id: string;
  title: string;
  url: string;
  source: 'bens_bites' | 'techcrunch_ai' | 'reddit_ml' | 'reddit_ai' | 'reddit_singularity';
  published_at: string;
  summary: string | null;
  category: 'AI_ML' | 'Robotics' | 'Policy' | 'Research' | 'Business' | 'Other';
  score: number | null;
  fetched_at: string;
  is_emailed: boolean;
}

export interface ArticleStats {
  total: number;
  by_category: Record<string, number>;
  by_source: Record<string, number>;
}

export type Category = 'AI_ML' | 'Robotics' | 'Policy' | 'Research' | 'Business' | 'Other';

export const CATEGORY_COLORS: Record<Category, { bg: string; text: string; border: string }> = {
  AI_ML: { bg: 'bg-red-500/20', text: 'text-red-400', border: 'border-red-500/30' },
  Robotics: { bg: 'bg-blue-500/20', text: 'text-blue-400', border: 'border-blue-500/30' },
  Policy: { bg: 'bg-amber-500/20', text: 'text-amber-400', border: 'border-amber-500/30' },
  Research: { bg: 'bg-violet-500/20', text: 'text-violet-400', border: 'border-violet-500/30' },
  Business: { bg: 'bg-emerald-500/20', text: 'text-emerald-400', border: 'border-emerald-500/30' },
  Other: { bg: 'bg-slate-500/20', text: 'text-slate-400', border: 'border-slate-500/30' },
};

export const SOURCE_LABELS: Record<Article['source'], string> = {
  bens_bites: "Ben's Bites",
  techcrunch_ai: 'TechCrunch AI',
  reddit_ml: 'r/MachineLearning',
  reddit_ai: 'r/artificial',
  reddit_singularity: 'r/Singularity',
};
