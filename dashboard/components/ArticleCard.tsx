'use client';

import { useState } from 'react';
import { Article, CATEGORY_COLORS, SOURCE_LABELS } from '@/types/article';
import { formatRelativeTime, truncateText } from '@/lib/utils';
import { 
  ExternalLink, 
  Clock, 
  Hash, 
  Share2, 
  Bookmark,
  Check,
  ChevronDown,
  ChevronUp
} from 'lucide-react';

interface ArticleCardProps {
  article: Article;
}

// Source icon/favicon mapping
const SOURCE_ICONS: Record<string, string> = {
  bens_bites: '📰',
  techcrunch_ai: '⚡',
  reddit_ml: '🤖',
  reddit_ai: '🧠',
  reddit_singularity: '🔮',
};

export function ArticleCard({ article }: ArticleCardProps) {
  const colors = CATEGORY_COLORS[article.category];
  const sourceLabel = SOURCE_LABELS[article.source];
  const sourceIcon = SOURCE_ICONS[article.source];
  const [bookmarked, setBookmarked] = useState(false);
  const [copied, setCopied] = useState(false);
  const [expanded, setExpanded] = useState(false);

  const handleShare = async () => {
    try {
      await navigator.clipboard.writeText(article.url);
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    } catch (err) {
      console.error('Failed to copy:', err);
    }
  };

  // Estimate reading time
  const wordCount = article.summary?.split(' ').length || 0;
  const readingTime = Math.max(1, Math.ceil(wordCount / 200));

  return (
    <article className="group rounded-2xl bg-[#12121a] border border-slate-800 p-5 transition-all hover:border-slate-700 hover:shadow-lg hover:shadow-black/20">
      <div className="flex gap-4">
        {/* Source Icon/Thumbnail */}
        <div className="hidden sm:flex flex-col items-center gap-2">
          <div className="flex h-12 w-12 items-center justify-center rounded-xl bg-slate-800 text-2xl">
            {sourceIcon}
          </div>
          <span className={`px-2 py-0.5 rounded-full text-[10px] font-semibold uppercase tracking-wider ${colors.bg} ${colors.text}`}>
            {article.category.replace('_', '/')}
          </span>
        </div>

        {/* Content */}
        <div className="flex-1 min-w-0">
          {/* Top Row: Category Badge (mobile) + Time */}
          <div className="flex items-center justify-between mb-2 sm:hidden">
            <span className={`px-2 py-0.5 rounded-full text-[10px] font-semibold uppercase tracking-wider ${colors.bg} ${colors.text}`}>
              {article.category.replace('_', '/')}
            </span>
            <span className="flex items-center gap-1 text-xs text-slate-500">
              <Clock className="h-3 w-3" />
              {formatRelativeTime(article.published_at)}
            </span>
          </div>

          {/* Title */}
          <h3 className="text-lg font-semibold leading-snug text-white group-hover:text-indigo-400 transition-colors mb-2">
            <a
              href={article.url}
              target="_blank"
              rel="noopener noreferrer"
              className="hover:underline"
            >
              {article.title}
            </a>
          </h3>

          {/* Metadata Row */}
          <div className="flex flex-wrap items-center gap-3 text-xs text-slate-400 mb-3">
            <span className="flex items-center gap-1.5">
              <span className="font-medium text-slate-300">{sourceLabel}</span>
            </span>
            <span className="text-slate-600">•</span>
            <span className="hidden sm:flex items-center gap-1">
              <Clock className="h-3 w-3" />
              {formatRelativeTime(article.published_at)}
            </span>
            <span className="text-slate-600">•</span>
            <span>{readingTime} min read</span>
          </div>

          {/* Summary */}
          {article.summary && (
            <div className="mb-4">
              <p className={`text-sm leading-relaxed text-slate-400 ${expanded ? '' : 'line-clamp-2'}`}>
                {article.summary}
              </p>
              {article.summary.length > 120 && (
                <button
                  onClick={() => setExpanded(!expanded)}
                  className="mt-1 flex items-center gap-1 text-xs text-indigo-400 hover:text-indigo-300 transition-colors"
                >
                  {expanded ? (
                    <>Show less <ChevronUp className="h-3 w-3" /></>
                  ) : (
                    <>Read more <ChevronDown className="h-3 w-3" /></>
                  )}
                </button>
              )}
            </div>
          )}

          {/* Action Buttons */}
          <div className="flex items-center gap-2">
            <a
              href={article.url}
              target="_blank"
              rel="noopener noreferrer"
              className="inline-flex items-center gap-2 px-4 py-2 rounded-xl bg-indigo-600 hover:bg-indigo-500 text-white text-sm font-medium transition-all"
            >
              Read Article
              <ExternalLink className="h-4 w-4" />
            </a>

            <button
              onClick={handleShare}
              className="p-2 rounded-xl text-slate-400 hover:text-white hover:bg-slate-800 transition-all"
              title="Copy link"
            >
              {copied ? <Check className="h-4 w-4 text-emerald-400" /> : <Share2 className="h-4 w-4" />}
            </button>

            <button
              onClick={() => setBookmarked(!bookmarked)}
              className={`p-2 rounded-xl transition-all ${
                bookmarked 
                  ? 'text-amber-400 bg-amber-400/10' 
                  : 'text-slate-400 hover:text-white hover:bg-slate-800'
              }`}
              title={bookmarked ? 'Remove bookmark' : 'Add bookmark'}
            >
              <Bookmark className={`h-4 w-4 ${bookmarked ? 'fill-current' : ''}`} />
            </button>
          </div>
        </div>
      </div>
    </article>
  );
}
