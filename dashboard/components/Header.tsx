'use client';

import { Search, Bell, Clock } from 'lucide-react';

export function Header() {
  const today = new Date().toLocaleDateString('en-US', { 
    weekday: 'long', 
    year: 'numeric', 
    month: 'long', 
    day: 'numeric' 
  });

  return (
    <header className="sticky top-0 z-30 bg-[#0a0a0f]/80 backdrop-blur-xl border-b border-slate-800/50">
      <div className="flex items-center justify-between h-16 px-6">
        {/* Left - Title & Date */}
        <div>
          <h1 className="text-xl font-bold text-white">NewsPulse</h1>
          <p className="text-xs text-slate-400">AI News Intelligence</p>
        </div>

        {/* Center - Search */}
        <div className="hidden md:flex flex-1 max-w-md mx-8">
          <div className="relative w-full">
            <Search className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-slate-400" />
            <input
              type="text"
              placeholder="Search articles, topics, sources..."
              className="w-full rounded-xl border border-slate-700 bg-slate-800/50 py-2.5 pl-10 pr-4 text-sm text-white placeholder-slate-400 focus:border-indigo-500 focus:outline-none focus:ring-1 focus:ring-indigo-500 transition-all"
            />
          </div>
        </div>

        {/* Right - Meta & Actions */}
        <div className="flex items-center gap-4">
          {/* Last Updated */}
          <div className="hidden sm:flex items-center gap-2 text-xs text-slate-400">
            <Clock className="h-3.5 w-3.5" />
            <span>Updated 2 min ago</span>
          </div>

          {/* Date Display */}
          <div className="hidden lg:block text-xs text-slate-400">
            {today}
          </div>

          {/* Notification */}
          <button className="relative p-2 rounded-xl text-slate-400 hover:bg-slate-800 hover:text-white transition-all">
            <Bell className="h-5 w-5" />
            <span className="absolute top-1.5 right-1.5 h-2 w-2 rounded-full bg-red-500" />
          </button>
        </div>
      </div>
    </header>
  );
}
