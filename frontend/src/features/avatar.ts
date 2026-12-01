/** User-provided atlas crops; no generated replacement artwork. */
export const AVATARS = [
  [25, 180, 220, 232], [260, 180, 220, 232], [491, 180, 222, 232],
  [724, 180, 214, 232], [947, 180, 225, 232], [1180, 178, 222, 237],
  [1408, 177, 221, 237], [1647, 180, 220, 238],
  [158, 437, 230, 300], [414, 477, 232, 253], [672, 477, 238, 250],
  [938, 477, 235, 250], [1195, 477, 237, 250], [1456, 477, 251, 250],
] as const

const sessionChoices = new Map<number, number>()
export function avatarForUser(id: number): number {
  if (sessionChoices.has(id)) return sessionChoices.get(id)!
  const key = `blockledger.avatar.v1.${id}`
  try {
    const saved = localStorage.getItem(key)
    if (saved !== null && /^\d+$/.test(saved) && Number(saved) < AVATARS.length) {
      sessionChoices.set(id, Number(saved))
      return Number(saved)
    }
  } catch { /* Storage disabled: keep the choice for this session. */ }
  const choice = Math.floor(Math.random() * AVATARS.length)
  sessionChoices.set(id, choice)
  try { localStorage.setItem(key, String(choice)) } catch { /* Optional persistence. */ }
  return choice
}
