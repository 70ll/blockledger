import selectSound from '@/assets/minecraft/audio/ui-button-click.ogg'

/** One delegated listener survives route changes; native clicks include keyboard activation. */
export function createUiSound(isEnabled: () => boolean) {
  const voices: HTMLAudioElement[] = []
  let lastPlayed = -Infinity
  let cursor = 0
  function play() {
    if (!isEnabled() || document.hidden || performance.now() - lastPlayed < 65) return
    lastPlayed = performance.now()
    const index = cursor++ % 3
    const audio = voices[index] ?? new Audio(selectSound)
    voices[index] = audio
    audio.volume = .15
    audio.currentTime = 0
    void audio.play().catch(() => { /* Audio restrictions must not interrupt UI actions. */ })
  }
  function onClick(event: MouseEvent) {
    if (!(event.target instanceof Element)) return
    const target = event.target.closest('button, a[href], [role="tab"], [role="switch"], input[type="checkbox"], input[type="radio"]')
    if (!target || target.matches(':disabled, [aria-disabled="true"]') || target.closest('[inert]')) return
    play()
  }
  function onChange(event: Event) {
    if (event.target instanceof HTMLSelectElement && !event.target.disabled) play()
  }
  document.addEventListener('click', onClick)
  document.addEventListener('change', onChange)
  return {
    stop() { voices.forEach(audio => { audio.pause(); audio.currentTime = 0 }) },
    dispose() {
      document.removeEventListener('click', onClick)
      document.removeEventListener('change', onChange)
      voices.forEach(audio => { audio.pause(); audio.removeAttribute('src'); audio.load() })
    },
  }
}
