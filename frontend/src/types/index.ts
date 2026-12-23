export interface User {
  id: number
  name: string
  email: string
}

export type IncomeStability = 'stable' | 'moderately_stable' | 'unstable'
export type RiskTolerance = 'conservative' | 'moderate' | 'aggressive'
export type MaritalStatus = 'single' | 'married' | 'divorced' | 'widowed'
export type InvestmentCategory =
  | 'cash_savings' | 'emergency_fund' | 'fixed_deposit' | 'mutual_fund'
  | 'stocks' | 'ppf_epf' | 'gold' | 'other'
export type DebtType = 'home_loan' | 'car_loan' | 'education_loan' | 'credit_card' | 'other'
export type Priority = 'low' | 'medium' | 'high'
export type GoalType =
  | 'retirement' | 'house' | 'car' | 'child_education' | 'marriage'
  | 'vacation' | 'emergency_fund' | 'wealth_creation' | 'custom'

export interface InvestmentInput {
  category: InvestmentCategory
  amount: number
}

export interface DebtInput {
  debt_type: DebtType
  emi_amount: number
  outstanding_amount: number
  interest_rate: number
}

export interface RiskQuestionnaireAnswers {
  comfort_with_market_drops: number
  investment_time_horizon_years: number
  reaction_to_10pct_loss: 'sell' | 'hold' | 'buy_more'
  prior_investment_experience: 'none' | 'some' | 'experienced'
}

export interface FinancialProfileInput {
  marital_status: MaritalStatus
  dependents: number
  current_age: number
  retirement_age: number
  monthly_income: number
  additional_income: number
  income_stability: IncomeStability
  essential_expenses: number
  lifestyle_expenses: number
  investments: InvestmentInput[]
  current_emergency_fund: number
  debts: DebtInput[]
  risk_tolerance: RiskTolerance
  risk_questionnaire?: RiskQuestionnaireAnswers
}

export interface Goal {
  id: number
  goal_type: GoalType
  name: string
  target_amount: number
  target_date: string
  priority: Priority
}

export interface GoalInput {
  goal_type: GoalType
  name: string
  target_amount: number
  target_date: string
  priority: Priority
}

export interface PriorityAction {
  priority: 'Critical' | 'High' | 'Medium' | 'Low'
  rank: number
  title: string
  explanation: string
  recommended_action: string
}

export interface MarketNewsArticle {
  id: string
  headline: string
  summary: string
  source: string
  url: string
  published_at: string
  category: string
  related_sector: string
  sector?: string | null
  related_instruments: string[]
  sentiment: 'Very Positive' | 'Positive' | 'Neutral' | 'Negative' | 'Very Negative'
  sentiment_score: number
  discrete_score?: number
  confidence: number
  impact_level: 'Low' | 'Medium' | 'High' | 'Critical'
  importance_score: number
}

export interface SectorSentimentItem {
  sector_name: string
  sentiment_label: string
  sentiment_score: number
  article_count: number
  top_drivers: string[]
}

export interface MarketIndexItem {
  name: string
  symbol: string
  value: number
  change?: number
  change_pct: number
  trend?: 'up' | 'down' | 'flat'
}

export interface EconomicIndicatorItem {
  value: number
  unit: string
  period?: string
  status?: string
  target?: string
  stance?: string
  trend?: string
}

export interface TacticalInsight {
  type: string
  title: string
  recommendation: string
}

export interface PortfolioNewsImpactItem {
  headline: string
  source?: string
  affected_assets: string[]
  affected_sectors: string[]
  impact_direction: 'positive' | 'negative' | 'neutral'
  portfolio_relevance: 'High' | 'Medium' | 'Low'
  confidence: number
  explanation: string
}

export interface SentimentHistoryItem {
  date: string
  sentiment_score: number
  overall_sentiment: string
  market_regime: string
  market_risk_level: string
}

export interface MarketContext {
  market_regime: string
  overall_sentiment: string
  sentiment_score: number
  confidence: number
  market_risk_level: string
  positive_factors: string[]
  negative_factors: string[]
  major_risks?: string[]
  important_news: MarketNewsArticle[]
  investment_context: string[]
  economic_indicators?: Record<string, EconomicIndicatorItem>
  market_indices?: MarketIndexItem[]
  asset_class_sentiment?: Record<string, { sentiment_score: number; sentiment_label: string; sample_count: number }>
  sector_sentiment?: SectorSentimentItem[]
  is_live: boolean
  fallback_message?: string
  generated_at: string
}

export interface FinancialPlan {
  plan_id: number
  created_at: string
  generated_at: string
  assumptions: { inflation_rate: number; safe_withdrawal_rate: number; expected_annual_return: number }
  financial_summary: {
    total_monthly_income: number
    total_monthly_expenses: number
    total_monthly_emi: number
    monthly_surplus: number
    savings_rate: number
    total_current_investments: number
    debt_to_income_ratio: number
    debt_classification: string
  }
  emergency_fund_recommendation: {
    emergency_months: number
    emergency_fund_target: number
    current_emergency_fund: number
    emergency_fund_gap: number
    is_adequate: boolean
    recommendation_text: string
  }
  debt_recommendation: {
    debt_to_income_ratio: number
    classification: string
    total_monthly_emi: number
    high_interest_debt_present: boolean
    recommendation_text: string
  }
  retirement_recommendation: {
    current_age: number
    retirement_age: number
    years_remaining: number
    retirement_corpus_target: number
    current_projected_corpus: number
    retirement_gap: number
    monthly_sip_required: number
    retirement_readiness_percentage: number
    expected_annual_return: number
    recommendation_text: string
  }
  investment_allocation: {
    risk_tolerance: string
    monthly_investable_amount: number
    percentages: { equity: number; debt: number; gold: number; cash: number }
    monthly_amounts: { equity: number; debt: number; gold: number; cash: number }
    adjustments_applied: string[]
    recommendation_text: string
  }
  strategic_allocation?: {
    risk_tolerance: string
    monthly_investable_amount: number
    percentages: { equity: number; debt: number; gold: number; cash: number }
    monthly_amounts: { equity: number; debt: number; gold: number; cash: number }
    adjustments_applied: string[]
    recommendation_text: string
  }
  market_context?: {
    sentiment: string
    sentiment_score: number
    risk_level: string
    market_regime: string
    important_news: MarketNewsArticle[]
    positive_factors: string[]
    negative_factors: string[]
    economic_indicators?: Record<string, any>
    is_live?: boolean
  }
  tactical_insights?: TacticalInsight[]
  goal_recommendations: Array<{
    goal_id: number
    name: string
    goal_type: string
    priority: Priority
    years_remaining: number
    original_target_amount: number
    inflation_adjusted_target: number
    expected_annual_return: number
    required_monthly_sip: number
  }>
  goal_summary: { total_required_monthly_sip: number; required_sip_by_priority: Record<string, number> }
  financial_health_score: {
    financial_health_score: number
    financial_health_grade: string
    category_scores: Record<string, number>
    strengths: string[]
    weaknesses: string[]
    improvement_actions: string[]
  }
  funding_gap_analysis: {
    total_required_monthly_investment: number
    available_monthly_surplus: number
    funding_gap: number
    is_fully_funded: boolean
  }
  priority_actions: PriorityAction[]
  warnings: string[]
  positive_insights: string[]
  disclaimer: string
}

export interface SimulatorResult {
  baseline: {
    retirement_corpus_target: number
    current_projected_corpus: number
    retirement_gap: number
    monthly_sip_required: number
    retirement_readiness_percentage: number
  }
  scenario: {
    retirement_corpus_target: number
    current_projected_corpus: number
    retirement_gap: number
    monthly_sip_required: number
    retirement_readiness_percentage: number
  }
  additional_projected_wealth: number
  inputs_used: {
    monthly_income: number
    monthly_investment: number
    retirement_age: number
    expected_annual_return: number
    inflation_rate: number
  }
}

// ----------------------------------------------------
// Stock & Mutual Fund Analyzer Types
// ----------------------------------------------------

export interface StockRankingItem {
  rank: number
  previous_rank?: number | null
  rank_change: 'up' | 'down' | 'same' | 'new'
  rank_delta: number
  streak_days: number
  symbol: string
  name: string
  exchange: string
  sector: string
  market_cap_category: string
  current_price: number
  previous_close: number
  selected_period: string
  selected_period_return: number
  return_1d?: number
  return_1w?: number
  return_1m?: number
  return_6m?: number
  return_1y?: number
  cagr_3y?: number
  overall_performance_score: number
  momentum_score?: number
  fundamental_score?: number
  risk_score?: number
  risk_level: string
  volatility?: number
  sharpe_ratio?: number
  pe_ratio?: number
  pb_ratio?: number
  roe_pct?: number
  market_sentiment?: string
  why_ranked: string
}

export interface StockAnalysisData {
  symbol: string
  name: string
  exchange: string
  sector: string
  industry: string
  market_cap_category: string
  market_cap_cr: number
  current_price: number
  previous_close: number
  week_52_high: number
  week_52_low: number
  returns: {
    return_1d: number
    return_1w: number
    return_1m: number
    return_3m: number
    return_6m: number
    return_1y: number
    cagr_3y: number
    cagr_5y: number
  }
  scores: {
    overall_performance_score: number
    momentum_score: number
    fundamental_score: number
    risk_score: number
    risk_level: string
  }
  fundamentals: {
    pe_ratio: number
    pb_ratio: number
    eps: number
    roe_pct: number
    roce_pct: number
    debt_to_equity: number
    revenue_growth_pct: number
    profit_growth_pct: number
    dividend_yield_pct: number
    strengths: string[]
    watchpoints: string[]
  }
  technicals: {
    current_price: number
    sma_20?: number | null
    sma_50?: number | null
    sma_200?: number | null
    rsi_14: number
    bollinger?: { upper?: number | null; middle?: number | null; lower?: number | null }
    macd?: { macd_line?: number | null; signal_line?: number | null; histogram?: number | null }
    technical_stance: string
  }
  risk_metrics: {
    volatility_annualized: number
    max_drawdown_pct: number
    sharpe_ratio: number
    beta: number
    suitable_risk_profiles: string[]
  }
  market_sentiment: string
}

export interface StockHistoryPoint {
  date: string
  open: number
  high: number
  low: number
  close: number
  volume: number
}

export interface MutualFundRankingItem {
  rank: number
  previous_rank?: number | null
  rank_change: 'up' | 'down' | 'same' | 'new'
  rank_delta: number
  streak_days: number
  scheme_code: string
  scheme_name: string
  fund_house: string
  category: string
  sub_category?: string
  plan_type: string
  option_type: string
  current_nav: number
  nav_date: string
  aum_cr: number
  expense_ratio: number
  benchmark: string
  risk_level: string
  selected_period: string
  return_1m?: number
  return_3m?: number
  return_6m?: number
  return_1y?: number
  cagr_3y?: number
  cagr_5y?: number
  volatility?: number
  max_drawdown?: number
  sharpe_ratio?: number
  alpha?: number
  beta?: number
  consistency_score: number
  overall_performance_score: number
  why_ranked: string
}

export interface MutualFundComparisonItem {
  scheme_code: string
  scheme_name: string
  fund_house: string
  category: string
  plan_type: string
  current_nav: number
  aum_cr: number
  expense_ratio: number
  benchmark: string
  risk_level: string
  return_1m: number
  return_6m: number
  return_1y: number
  cagr_3y: number
  cagr_5y: number
  volatility: number
  max_drawdown: number
  sharpe_ratio: number
  alpha: number
  beta: number
  consistency_score: number
  overall_performance_score: number
}

export interface SectorPerformanceItem {
  sector_name: string
  stock_count: number
  top_constituents: string[]
  average_return_1d: number
  average_return_1m: number
  average_return_1y: number
  sector_strength_score: number
}

export interface PersonalizedMarketAnalysis {
  user_profile_context: {
    risk_tolerance: string
    current_age: number
  }
  market_top_performers: {
    top_stocks: StockRankingItem[]
    top_funds: MutualFundRankingItem[]
  }
  suitable_opportunities_for_user: {
    stocks: Array<{
      symbol: string
      name: string
      sector: string
      current_price: number
      return_1y: number
      market_performance_score: number
      user_suitability_score: number
      suitability_label: string
      risk_level: string
      reason: string
    }>
    mutual_funds: Array<{
      scheme_code: string
      scheme_name: string
      category: string
      current_nav: number
      cagr_3y: number
      consistency_score: number
      market_performance_score: number
      user_suitability_score: number
      suitability_label: string
      expense_ratio: number
      reason: string
    }>
  }
  disclaimer: string
}

// ----------------------------------------------------
// Model Accuracy & Metrics Types
// ----------------------------------------------------

export interface ModelMetricDetails {
  accuracy?: number
  precision?: number
  recall?: number
  f1_score?: number
  total_predictions?: number
  correct_predictions?: number
  confusion_matrix?: {
    true_positive: number
    false_positive: number
    true_negative: number
    false_negative: number
  }
  prediction_accuracy?: number
  top_5_hit_rate?: number
  benchmark_outperformance_rate?: number
  average_actual_return?: number
  average_fund_return?: number
  average_benchmark_return?: number
  mae?: number
  rmse?: number
  sharpe_ratio?: number
  max_drawdown?: number
  user_feedback_validation_rate?: number
  total_evaluations?: number
  total_feedback_responses?: number
  positive_feedback_rate?: number
  negative_feedback_rate?: number
  average_user_rating?: number
  risk_mismatch_rate?: number
  recommendation_acceptance_rate?: number
  total_explanations?: number
  numerically_valid?: number
  numerical_consistency_rate?: number
  validation_failures?: number
  unsupported_claims_count?: number
  sample_size: number
  evaluation_horizon_days?: number
  last_evaluated: string
}

export interface ModelEntry {
  model_name: string
  model_version: string
  metric_label: string
  current_metrics: ModelMetricDetails
  history: Array<{
    date: string
    [key: string]: any
  }>
}

export interface ModelMetricsSummary {
  last_updated: string
  metadata: {
    system: string
    version: string
    timezone: string
    evaluation_schedule: string
  }
  models: {
    news_sentiment_model: ModelEntry
    stock_ranking_model: ModelEntry
    mutual_fund_ranking_model: ModelEntry
    user_suitability_model: ModelEntry
    ai_explanation_model: ModelEntry
  }
}
