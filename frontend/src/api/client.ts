import type { Client, Meta } from './types'

const BASE = '/api'

export class ApiError extends Error {
  readonly status: number

  constructor(status: number, message: string) {
    super(message)
    this.name = 'ApiError'
    this.status = status
  }
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${BASE}${path}`, {
    headers: { 'Content-Type': 'application/json' },
    ...init,
  })

  if (!response.ok) {
    let detail = response.statusText
    try {
      const body = (await response.json()) as { detail?: string }
      if (body?.detail) detail = body.detail
    } catch {
      // 后端没返回 JSON 时沿用 statusText
    }
    throw new ApiError(response.status, detail)
  }

  return (await response.json()) as T
}

const post = <T>(path: string) => request<T>(path, { method: 'POST' })

export const api = {
  meta: () => request<Meta>('/meta'),

  listClients: () => request<Client[]>('/clients'),
  getClient: (id: string) => request<Client>(`/clients/${id}`),

  analysis: (id: string) => post<Client>(`/clients/${id}/analysis`),
  outreach: (id: string) => post<Client>(`/clients/${id}/outreach`),
  proposal: (id: string) => post<Client>(`/clients/${id}/proposal`),
  delivery: (id: string) => post<Client>(`/clients/${id}/delivery`),
  review: (id: string) => post<Client>(`/clients/${id}/review`),
  runAll: (id: string) => post<Client>(`/clients/${id}/run-all`),

  reset: () => post<{ ok: boolean }>('/reset'),
}

/** 阶段顺序与后端 STAGE_ORDER 保持一致。 */
export const STAGE_ORDER: { key: string; label: string; short: string }[] = [
  { key: 'discovered', label: '发现', short: '发现' },
  { key: 'analyzed', label: '潜在客户分析', short: '分析' },
  { key: 'contacted', label: '潜在客户联系', short: '联系' },
  { key: 'proposed', label: '方案撰写', short: '方案' },
  { key: 'delivered', label: '执行交付', short: '交付' },
  { key: 'reviewed', label: '数据复盘', short: '复盘' },
]

export const DIMENSION_LABELS: Record<string, string> = {
  overseas_maturity: '出海成熟度',
  product_maturity: '产品成熟度',
  marketing_gap: '营销缺口',
  buying_power: '采购能力',
}

export function stageIndex(stage: string): number {
  const index = STAGE_ORDER.findIndex((item) => item.key === stage)
  return index < 0 ? 0 : index
}

/** 下一个待执行的环节；已全部完成返回 null。 */
export function nextStageKey(stage: string): string | null {
  const index = stageIndex(stage)
  const next = STAGE_ORDER[index + 1]
  return next ? next.key : null
}
