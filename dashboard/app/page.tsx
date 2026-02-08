'use client';

import { useState, useEffect, useCallback } from 'react';
import { Sidebar } from '@/components/Sidebar';
import { Header } from '@/components/Header';
import { StatCards } from '@/components/StatCards';
import { CategoryFilter } from '@/components/CategoryFilter';
import { ArticleList } from '@/components/ArticleList';
import { Footer } from '@/components/Footer';
import { Article } from '@/types/article';
import { AlertCircle } from 'lucide-react';

// Direct Supabase config for client-side fetching
const SUPABASE_URL = process.env.NEXT_PUBLIC_SUPABASE_URL || '';
const SUPABASE_KEY = process.env.NEXT_PUBLIC_SUPABASE_KEY || '';

async function fetchArticlesFromSupabase(hours: number = 168): Promise<Article[]> {
  const cutoffDate = new Date();
  cutoffDate.setHours(cutoffDate.getHours() - hours);
  
  const url = `${SUPABASE_URL}/rest/v1/articles?select=*&published_at=gte.${cutoffDate.toISOString()}&order=published_at.desc&limit=100`;
  
  const response = await fetch(url, {
    headers: {
      'apikey': SUPABASE_KEY,
      'Authorization': `Bearer ${SUPABASE_KEY}`,
    },
  });
  
  if (!response.ok) {
    throw new Error('Failed to fetch articles');
  }
  
  return response.json();
}

export default function Home() {
  const [articles, setArticles] = useState<Article[]>([]);
  const [filteredArticles, setFilteredArticles] = useState<Article[]>([]);
  const [stats, setStats] = useState({ total: 0, by_category: {} as Record<string, number> });
  const [selectedCategory, setSelectedCategory] = useState('all');
  const [selectedSource, setSelectedSource] = useState('all');
  const [timeRange, setTimeRange] = useState('168');
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const fetchData = useCallback(async () => {
    try {
      setIsLoading(true);
      setError(null);
      
      const hours = parseInt(timeRange, 10);
      const articlesData = await fetchArticlesFromSupabase(hours);
      setArticles(articlesData || []);
      
      // Calculate stats from articles (last 24h)
      const cutoff24h = new Date();
      cutoff24h.setHours(cutoff24h.getHours() - 24);
      const articles24h = articlesData.filter((a: Article) => new Date(a.published_at) >= cutoff24h);
      
      const by_category: Record<string, number> = {};
      articles24h.forEach((article: Article) => {
        by_category[article.category] = (by_category[article.category] || 0) + 1;
      });
      
      setStats({
        total: articles24h.length,
        by_category,
      });
    } catch (err) {
      setError(err instanceof Error ? err.message : 'An error occurred');
    } finally {
      setIsLoading(false);
    }
  }, [timeRange]);

  // Fetch on mount and when timeRange changes
  useEffect(() => {
    if (SUPABASE_URL && SUPABASE_KEY) {
      fetchData();
    } else {
      setError('Supabase configuration missing');
      setIsLoading(false);
    }
  }, [fetchData]);

  // Filter articles when selection changes
  useEffect(() => {
    let filtered = articles;
    
    if (selectedCategory !== 'all') {
      filtered = filtered.filter(a => a.category === selectedCategory);
    }
    
    if (selectedSource !== 'all') {
      filtered = filtered.filter(a => a.source === selectedSource);
    }
    
    setFilteredArticles(filtered);
  }, [articles, selectedCategory, selectedSource]);

  return (
    <div className="flex min-h-screen bg-[#0a0a0f]">
      <Sidebar />
      
      <div className="flex-1 lg:ml-64">
        <Header />
        
        <main className="flex-1 px-6 py-8">
          <div className="max-w-7xl mx-auto space-y-8">
            {/* Error Banner */}
            {error && (
              <div className="flex items-center gap-3 rounded-2xl border border-red-500/30 bg-red-500/10 px-4 py-3 text-red-400">
                <AlertCircle className="h-5 w-5" />
                <span className="text-sm">{error}</span>
              </div>
            )}
            
            {/* Stats Section */}
            <section>
              <StatCards 
                total={stats.total} 
                byCategory={stats.by_category} 
              />
            </section>
            
            {/* Filters Section */}
            <section>
              <CategoryFilter
                selectedCategory={selectedCategory}
                selectedSource={selectedSource}
                articles={articles}
                onCategoryChange={setSelectedCategory}
                onSourceChange={setSelectedSource}
                timeRange={timeRange}
                onTimeRangeChange={setTimeRange}
              />
            </section>
            
            {/* Articles Section */}
            <section>
              <ArticleList 
                articles={filteredArticles} 
                isLoading={isLoading}
                onRefresh={fetchData}
              />
            </section>
          </div>
        </main>
        
        <Footer />
      </div>
    </div>
  );
}
