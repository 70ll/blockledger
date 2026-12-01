export interface HealthResponse { status: 'ok' }

// Available for a later connection indicator; the phase-one UI does not call it.
export async function getHealth(): Promise<HealthResponse> {
  const response = await fetch('/api/v1/health')
  if (!response.ok) throw new Error(`Health request failed: ${response.status}`)
  return response.json() as Promise<HealthResponse>
}
