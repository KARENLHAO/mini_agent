export class HttpError extends Error {
  status: number
  payload: unknown

  constructor(message: string, status: number, payload: unknown) {
    super(message)
    this.status = status
    this.payload = payload
  }
}

type RequestOptions = RequestInit & {
  timeoutMs?: number
}

export async function fetchJson<T>(
  url: string,
  options: RequestOptions = {}
): Promise<T> {
  const controller = new AbortController()
  const timeout = window.setTimeout(() => controller.abort(), options.timeoutMs ?? 15000)

  try {
    const response = await fetch(url, {
      ...options,
      signal: controller.signal,
      headers: {
        'Content-Type': 'application/json',
        ...(options.headers ?? {})
      }
    })

    const text = await response.text()
    const payload = text ? safeJsonParse(text) : null

    if (!response.ok) {
      const message =
        (payload as { message?: string })?.message ||
        response.statusText ||
        'Request failed'
      throw new HttpError(message, response.status, payload)
    }

    return (payload ?? {}) as T
  } finally {
    window.clearTimeout(timeout)
  }
}

export async function fetchForm<T>(
  url: string,
  form: FormData,
  options: RequestOptions = {}
): Promise<T> {
  const controller = new AbortController()
  const timeout = window.setTimeout(() => controller.abort(), options.timeoutMs ?? 30000)

  try {
    const response = await fetch(url, {
      ...options,
      method: options.method ?? 'POST',
      body: form,
      signal: controller.signal
    })

    const text = await response.text()
    const payload = text ? safeJsonParse(text) : null

    if (!response.ok) {
      const message =
        (payload as { message?: string })?.message ||
        response.statusText ||
        'Request failed'
      throw new HttpError(message, response.status, payload)
    }

    return (payload ?? {}) as T
  } finally {
    window.clearTimeout(timeout)
  }
}

function safeJsonParse(text: string) {
  try {
    return JSON.parse(text)
  } catch {
    return text
  }
}
