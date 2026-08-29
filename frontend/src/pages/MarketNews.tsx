import React, { useEffect, useState } from 'react'
import AppLayout from '../components/AppLayout'
import { marketIntelligenceApi } from '../services/api'
import type { MarketNewsArticle } from '../types'

export default function MarketNews() {
  const [articles, setArticles] = useState<MarketNewsArticle[]>([])
  const [categories, setCategories] = useState<string[]>([])
  const [sectors, setSectors] = useState<string[]>([])
  const [loading, setLoading] = useState(true)
  const [personalizedMode, setPersonalizedMode] = useState(false)

  // Filter States
  const [selectedCategory, setSelectedCategory] = useState('All')
  const [selectedSector, setSelectedSector] = useState('All')
  const [selectedSentiment, setSelectedSentiment] = useState('All')
  const [selectedImportance, setSelectedImportance] = useState('All')
  const [searchQuery, setSearchQuery] = useState('')

  const fetchNews = async () => {
    try {
      setLoading(true)
      if (personalizedMode) {
        const res = await marketIntelligenceApi.getPersonalizedNews(25)
        setArticles(res.personalized_articles || [])
      } else {
        const params: any = {}
        if (selectedCategory !== 'All') params.category = selectedCategory
        if (selectedSector !== 'All') params.sector = selectedSector
        if (selectedSentiment !== 'All') params.sentiment = selectedSentiment
        if (searchQuery.trim()) params.search = searchQuery.trim()
        if (selectedImportance === 'Critical') params.importance_min = 81
        else if (selectedImportance === 'High') params.importance_min = 61
        else if (selectedImportance === 'Medium') params.importance_min = 31

        const res = await marketIntelligenceApi.getNews(params)
        setArticles(res.articles || [])
        if (res.available_categories) setCategories(res.available_categories)
        if (res.available_sectors) setSectors(res.available_sectors)
      }
    } catch (err) {
      console.error('Failed to fetch news:', err)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    fetchNews()
  }, [selectedCategory, selectedSector, selectedSentiment, selectedImportance, personalizedMode])

  const handleSearchSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    fetchNews()
  }

  const getSentimentBadge = (sentiment: string) => {
    if (sentiment === 'Very Positive') {
      return 'bg-emerald-100 text-emerald-800 dark:bg-emerald-950 dark:text-emerald-300 border-emerald-200 dark:border-emerald-800'
    }
    if (sentiment === 'Positive') {
      return 'bg-emerald-50 text-emerald-700 dark:bg-emerald-950/60 dark:text-emerald-400 border-emerald-200/60'
    }
    if (sentiment === 'Very Negative') {
      return 'bg-rose-100 text-rose-800 dark:bg-rose-950 dark:text-rose-300 border-rose-200 dark:border-rose-800'
    }
    if (sentiment === 'Negative') {
      return 'bg-rose-50 text-rose-700 dark:bg-rose-950/60 dark:text-rose-400 border-rose-200/60'
    }
    return 'bg-slate-100 text-slate-700 dark:bg-ink-700 dark:text-slate-300 border-slate-200 dark:border-ink-600'
  }

  const getImportanceBadge = (level: string, score: number) => {
    if (level === 'Critical' || score >= 81) {
      return 'bg-red-500 text-white'
    }
    if (level === 'High' || score >= 61) {
      return 'bg-amber-500 text-white'
    }
    if (level === 'Medium' || score >= 31) {
      return 'bg-blue-500 text-white'
    }
    return 'bg-slate-400 text-white'
  }

  const formatRelativeTime = (isoString?: string) => {
    if (!isoString) return 'Recent'
    try {
      const dt = new Date(isoString)
      const diffMinutes = Math.floor((Date.now() - dt.getTime()) / (1000 * 60))
      if (diffMinutes < 60) return `${Math.max(1, diffMinutes)}m ago`
      const diffHours = Math.floor(diffMinutes / 60)
      if (diffHours < 24) return `${diffHours}h ago`
      const diffDays = Math.floor(diffHours / 24)
      return `${diffDays}d ago`
    } catch {
      return 'Recent'
    }
  }

  return (
    <AppLayout>
      <div className="space-y-6">
        {/* Header */}
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
          <div>
            <h1 className="text-2xl font-bold tracking-tight text-slate-900 dark:text-white">
              Real-Time Market News Feed
            </h1>
            <p className="text-sm text-slate-500 dark:text-slate-400 mt-1">
              Curated financial news classified by macroeconomic category, sector, sentiment, and importance.
            </p>
          </div>

          <div className="flex items-center gap-3">
            <button
              onClick={() => setPersonalizedMode(!personalizedMode)}
              className={`px-4 py-2 text-sm font-semibold rounded-xl transition flex items-center gap-2 border ${
                personalizedMode
                  ? 'bg-brand-600 text-white border-brand-600 shadow-md shadow-brand-500/20'
                  : 'bg-white dark:bg-ink-800 text-slate-700 dark:text-slate-200 border-slate-200 dark:border-ink-700 hover:bg-slate-50'
              }`}
            >
              <span>{personalizedMode ? '⭐' : '✨'}</span>
              {personalizedMode ? 'Showing: My Portfolio News' : 'Filter: For My Portfolio'}
            </button>
          </div>
        </div>

        {/* Filter Controls Bar */}
        <div className="card p-4 space-y-3">
          {/* Search bar */}
          <form onSubmit={handleSearchSubmit} className="flex gap-2">
            <div className="relative flex-1">
              <span className="absolute left-3 top-2.5 text-slate-400">🔍</span>
              <input
                type="text"
                placeholder="Search headlines, keywords, companies, or instruments (e.g., RBI, Nifty, Banking, Gold)..."
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                className="input pl-9 text-sm"
              />
            </div>
            <button type="submit" className="btn-primary px-5 text-sm">
              Search
            </button>
            {(searchQuery || selectedCategory !== 'All' || selectedSector !== 'All' || selectedSentiment !== 'All' || selectedImportance !== 'All') && (
              <button
                type="button"
                onClick={() => {
                  setSearchQuery('')
                  setSelectedCategory('All')
                  setSelectedSector('All')
                  setSelectedSentiment('All')
                  setSelectedImportance('All')
                  setPersonalizedMode(false)
                }}
                className="btn-secondary text-sm px-3"
              >
                Reset
              </button>
            )}
          </form>

          {/* Category & Sector Pills */}
          <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-4 gap-3 pt-2">
            <div>
              <label className="block text-xs font-semibold text-slate-500 dark:text-slate-400 mb-1">
                Category
              </label>
              <select
                value={selectedCategory}
                onChange={(e) => setSelectedCategory(e.target.value)}
                className="input text-xs py-1.5"
                disabled={personalizedMode}
              >
                <option value="All">All Categories</option>
                {categories.map((c) => (
                  <option key={c} value={c}>
                    {c}
                  </option>
                ))}
              </select>
            </div>

            <div>
              <label className="block text-xs font-semibold text-slate-500 dark:text-slate-400 mb-1">
                Sector
              </label>
              <select
                value={selectedSector}
                onChange={(e) => setSelectedSector(e.target.value)}
                className="input text-xs py-1.5"
                disabled={personalizedMode}
              >
                <option value="All">All Sectors</option>
                {sectors.map((s) => (
                  <option key={s} value={s}>
                    {s}
                  </option>
                ))}
              </select>
            </div>

            <div>
              <label className="block text-xs font-semibold text-slate-500 dark:text-slate-400 mb-1">
                Sentiment
              </label>
              <select
                value={selectedSentiment}
                onChange={(e) => setSelectedSentiment(e.target.value)}
                className="input text-xs py-1.5"
                disabled={personalizedMode}
              >
                <option value="All">All Sentiments</option>
                <option value="Very Positive">Very Positive (+1.0)</option>
                <option value="Positive">Positive (+0.5)</option>
                <option value="Neutral">Neutral (0.0)</option>
                <option value="Negative">Negative (-0.5)</option>
                <option value="Very Negative">Very Negative (-1.0)</option>
              </select>
            </div>

            <div>
              <label className="block text-xs font-semibold text-slate-500 dark:text-slate-400 mb-1">
                Importance
              </label>
              <select
                value={selectedImportance}
                onChange={(e) => setSelectedImportance(e.target.value)}
                className="input text-xs py-1.5"
                disabled={personalizedMode}
              >
                <option value="All">All Impact Levels</option>
                <option value="Critical">Critical Impact (81-100)</option>
                <option value="High">High Impact (61-80)</option>
                <option value="Medium">Medium Impact (31-60)</option>
              </select>
            </div>
          </div>
        </div>

        {/* Articles List */}
        {loading ? (
          <div className="card p-12 text-center text-slate-500">
            <div className="inline-block animate-spin text-2xl mb-3">🔄</div>
            <p className="text-sm font-medium">Fetching real-time market news and analyzing financial sentiment...</p>
          </div>
        ) : articles.length === 0 ? (
          <div className="card p-12 text-center text-slate-500">
            <p className="text-base font-semibold text-slate-700 dark:text-slate-300">No news articles match your filter criteria.</p>
            <p className="text-xs text-slate-400 mt-1">Try selecting different categories or resetting filters.</p>
          </div>
        ) : (
          <div className="space-y-4">
            <div className="text-xs text-slate-500 dark:text-slate-400 px-1 flex justify-between items-center">
              <span>Showing <strong>{articles.length}</strong> verified articles</span>
              <span>Sorted by importance & recency</span>
            </div>

            <div className="grid grid-cols-1 gap-4">
              {articles.map((article) => (
                <article
                  key={article.id}
                  className="card p-5 hover:border-slate-300 dark:hover:border-ink-600 transition space-y-3"
                >
                  <div className="flex flex-wrap items-center justify-between gap-2">
                    <div className="flex items-center gap-2 flex-wrap">
                      <span className="px-2.5 py-0.5 rounded-md text-xs font-bold bg-brand-50 dark:bg-brand-950 text-brand-700 dark:text-brand-300 border border-brand-200 dark:border-brand-900">
                        {article.category}
                      </span>
                      {article.sector && (
                        <span className="px-2 py-0.5 rounded-md text-xs font-semibold bg-slate-100 dark:bg-ink-700 text-slate-700 dark:text-slate-300">
                          {article.sector}
                        </span>
                      )}
                      <span className={`px-2.5 py-0.5 rounded-md text-xs font-bold border ${getSentimentBadge(article.sentiment)}`}>
                        {article.sentiment} ({article.sentiment_score > 0 ? `+${article.sentiment_score.toFixed(2)}` : article.sentiment_score.toFixed(2)})
                      </span>
                    </div>

                    <div className="flex items-center gap-2">
                      <span className={`px-2 py-0.5 rounded text-[11px] font-bold ${getImportanceBadge(article.impact_level, article.importance_score)}`}>
                        {article.impact_level} ({article.importance_score}/100)
                      </span>
                      <span className="text-xs text-slate-400">
                        {formatRelativeTime(article.published_at)}
                      </span>
                    </div>
                  </div>

                  <div>
                    <h2 className="text-base font-bold text-slate-900 dark:text-white leading-snug">
                      {article.headline}
                    </h2>
                    <p className="text-xs text-slate-600 dark:text-slate-300 mt-2 leading-relaxed">
                      {article.summary}
                    </p>
                  </div>

                  <div className="flex flex-wrap items-center justify-between gap-2 pt-2 border-t border-slate-100 dark:border-ink-700 text-xs">
                    <div className="flex items-center gap-1.5 text-slate-400 flex-wrap">
                      <span>Source: <strong className="text-slate-600 dark:text-slate-300">{article.source}</strong></span>
                      {article.related_instruments && article.related_instruments.length > 0 && (
                        <>
                          <span>•</span>
                          <span>Instruments:</span>
                          {article.related_instruments.map((inst) => (
                            <span key={inst} className="bg-slate-100 dark:bg-ink-700 px-1.5 py-0.5 rounded text-[10px] text-slate-600 dark:text-slate-300">
                              {inst}
                            </span>
                          ))}
                        </>
                      )}
                    </div>

                    {article.url && (
                      <a
                        href={article.url}
                        target="_blank"
                        rel="noopener noreferrer"
                        className="text-xs font-semibold text-brand-600 dark:text-brand-400 hover:underline inline-flex items-center gap-1"
                      >
                        Read official article ↗
                      </a>
                    )}
                  </div>
                </article>
              ))}
            </div>
          </div>
        )}
      </div>
    </AppLayout>
  )
}
