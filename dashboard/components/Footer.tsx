'use client';

import { Activity, Github, Twitter } from 'lucide-react';

export function Footer() {
  const currentYear = new Date().getFullYear();
  
  return (
    <footer className="border-t border-slate-800 bg-[#0a0a0f]">
      <div className="max-w-7xl mx-auto px-6 py-8">
        <div className="flex flex-col md:flex-row items-center justify-between gap-4">
          {/* Logo & Copyright */}
          <div className="flex items-center gap-3">
            <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-gradient-to-br from-indigo-500 to-violet-600">
              <Activity className="h-4 w-4 text-white" />
            </div>
            <div>
              <span className="font-semibold text-white">NewsPulse</span>
              <span className="text-slate-500 text-sm ml-2">© {currentYear}</span>
            </div>
          </div>

          {/* Links */}
          <div className="flex items-center gap-6 text-sm">
            <span className="text-slate-500">Powered by</span>
            <div className="flex items-center gap-4">
              <span className="text-slate-300">Supabase</span>
              <span className="text-slate-600">•</span>
              <span className="text-slate-300">Groq</span>
              <span className="text-slate-600">•</span>
              <span className="text-slate-300">Resend</span>
            </div>
          </div>

          {/* Social */}
          <div className="flex items-center gap-3">
            <a 
              href="#" 
              className="p-2 rounded-lg text-slate-400 hover:text-white hover:bg-slate-800 transition-all"
            >
              <Github className="h-4 w-4" />
            </a>
            <a 
              href="#" 
              className="p-2 rounded-lg text-slate-400 hover:text-white hover:bg-slate-800 transition-all"
            >
              <Twitter className="h-4 w-4" />
            </a>
          </div>
        </div>
      </div>
    </footer>
  );
}
