/**
 * 与后端 app/schemas/client.py 一一对应的类型。
 * 约定：后端改了 schema，这里必须同步改，否则前端会静默拿到 undefined。
 */

export type Stage =
  | 'discovered'
  | 'analyzed'
  | 'contacted'
  | 'proposed'
  | 'delivered'
  | 'reviewed'

export type IcpDimensionKey =
  | 'overseas_maturity'
  | 'product_maturity'
  | 'marketing_gap'
  | 'buying_power'

export type IcpGrade = 'A' | 'B' | 'C'

export interface IcpSignal {
  code: string
  dimension: IcpDimensionKey
  label: string
  evidence: string
  mode: 'floor' | 'cap'
  target: number
}

export interface IcpBreakdown {
  overseas_maturity: number
  product_maturity: number
  marketing_gap: number
  buying_power: number
}

export interface Icp {
  score: number
  grade: IcpGrade
  breakdown: IcpBreakdown
  signals: IcpSignal[]
  verdict: string
  reasons: string[]
}

export interface OutreachMessage {
  channel: 'email' | 'linkedin'
  subject: string | null
  body: string
  hook: string | null
}

export interface FollowUpStep {
  day: number
  channel: string
  body: string
  goal: string
}

export interface Outreach {
  primary: OutreachMessage
  short: OutreachMessage
  followups: FollowUpStep[]
  basis_note: string
}

export interface ProposalModule {
  name: string
  pain: string
  scope: string
  duration_weeks: number
}

export interface PricingLine {
  label: string
  qty: number
  unit_price: number
  amount: number
}

export interface Pricing {
  lines: PricingLine[]
  subtotal: number
  discount: number
  total: number
  currency: string
}

export interface Proposal {
  title: string
  summary: string
  modules: ProposalModule[]
  pricing: Pricing
  timeline_weeks: number
}

export interface DeliveryTask {
  id: string
  phase: string
  title: string
  owner: string
  deliverable: string
  acceptance: string
  due_day: number
}

export interface DeliverySample {
  title: string
  kind: string
  content: string
}

export interface Delivery {
  tasks: DeliveryTask[]
  samples: DeliverySample[]
}

export interface CampaignMetrics {
  impressions: number
  clicks: number
  leads: number
  spend: number
  ctr: number
  lead_rate: number
  cpl: number
  cac: number
  roas: number
}

export interface Review {
  raw: Record<string, number>
  metrics: CampaignMetrics
  findings: string[]
  next_actions: string[]
}

export interface Client {
  id: string
  company: string
  domain: string
  industry: string
  hq: string
  one_liner: string
  stage: Stage
  icp: Icp | null
  outreach: Outreach | null
  proposal: Proposal | null
  delivery: Delivery | null
  review: Review | null
}

export interface Meta {
  app: string
  version: string
  mode: string
  stages: { key: Stage; label: string }[]
  dimensions: { key: IcpDimensionKey; label: string }[]
  stages_required: string[]
}
