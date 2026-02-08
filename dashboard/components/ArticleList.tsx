'use client';

import { Article } from '@/types/article';
import { ArticleCard } from './ArticleCard';
import { FileX, RefreshCw, Newspaper } from 'lucide-react';

interface ArticleListProps {
  articles: Article[];
  isLoading?: boolean;
  onRefresh?: () => void;
}

// Group articles by date
function groupByDate(articles: Article[]) {
  const groups: Record<string, Article[]> = {};
  
  articles.forEach(article => {
    const date = new Date(article.published_at);
    const now = new Date();
    const diffDays = Math.floor((now.getTime() - date.getTime()) / (1000 * 60 * 60 * 24));
    
    let groupKey: string;
    if (diffDays === 0) groupKey = 'Today';
    else if (diffDays === 1) groupKey = 'Yesterday';
    else if (diffDays < 7) groupKey = 'This Week';
    else groupKey = 'Earlier';
    
    if (!groups[groupKey]) groups[groupKey] = [];
    groups[groupKey].push(article);
  });
  
  // Order: Today, Yesterday, This Week, Earlier
  const orderedKeys = ['Today', 'Yesterday', 'This Week', 'Earlier'];
  return orderedKeys
    .filter(key => groups[key] && groups[key].length > 0)
    .map(key => ({ label: key, articles: groups[key] }));
}

export function ArticleList({ articles, isLoading, onRefresh }: ArticleListProps) {
  if (isLoading) {
    return (
      <div className="space-y-6">
        {[...Array(3)].map((_, i) => (
          <div key={i} className="space-y-3">
            <div className="h-6 w-24 rounded-lg bg-slate-800 animate-pulse" />
            {[...Array(2)].map((_, j) => (
              <div
                key={j}
                className="rounded-2xl bg-[#12121a] border border-slate-800 p-5 animate-pulse"
              >
                <div className="flex gap-4">
                  <div className="h-12 w-12 rounded-xl bg-slate-800" />
                  <div className="flex-1 space-y-3">
                    <div className="h-5 w-3/4 rounded bg-slate-800" />
                    <div className="h-4 w-1/2 rounded bg-slate-800" />
                    <div className="h-4 w-full rounded bg-slate-800" />
                  </div>
                </div>
              </div>
            ))}
          </div>
        ))}
      </div>
    );
  }

  if (articles.length === 0) {
    return (
      <div className="flex flex-col items-center justify-center rounded-2xl bg-[#12121a] border border-slate-800 py-20">
        <div className="flex h-20 w-20 items-center justify-center rounded-full bg-slate-800 mb-6">
          <FileX className="h-10 w-10 text-slate-500" />
        </div>
        <h3 className="text-xl font-semibold text-white mb-2">No articles found</h3>
        <p className="text-sm text-slate-400 text-center max-w-md mb-6">
          Try adjusting your filters or run the fetch script to collect new articles.
        </p>
        {onRefresh && (
          <button
            onClick={onRefresh}
            className="flex items-center gap-2 px-4 py-2 rounded-xl bg-indigo-600 hover:bg-indigo-500 text-white text-sm font-medium transition-all"
          >
            <RefreshCw className="h-4 w-4" />
            Refresh
          </button>
        )}
      </div>
    );
  }

  const grouped = groupByDate(articles);

  return (
    <div className="space-y-8">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-3">
          <Newspaper className="h-5 w-5 text-indigo-400" />
          <h2 className="text-lg font-semibold text-white">Latest Articles</h2>
          <span className="px-2 py-0.5 rounded-lg bg-indigo-600/20 text-indigo-400 text-sm font-medium">
            {articles.length}
          </span>
        </div>
        {onRefresh && (
          <button
            onClick={onRefresh}
            className="flex items-center gap-2 px-3 py-1.5 rounded-lg text-sm text-slate-400 hover:text-white hover:bg-slate-800 transition-all"
          >
            <RefreshCw className="h-4 w-4" />
            Refresh
          </button>
        )}
      </div>

      {/* Grouped Articles */}
      {grouped.map((group) => (
        <div key={group.label} className="space-y-4">
          <h3 className="text-sm font-medium text-slate-500 uppercase tracking-wider flex items-center gap-2">
            <span className="w-2 h-2 rounded-full bg-indigo-500" />
            {group.label}
            <span className="text-slate-600">({group.articles.length})</span>
          </h3>
          <div className="space-y-4">
            {group.articles.map((article) => (
              <ArticleCard key={article.id} article={article} />
            ))}
          </div>
        </div>
      ))}
    </div>
  );
}
