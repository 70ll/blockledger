import { ref } from 'vue'

const files = import.meta.glob<string>('../assets/minecraft/audio/menu*.{ogg,mp3}', {
  eager: true, query: '?url', import: 'default',
})
export const musicTracks = Object.keys(files).sort().map(key => files[key]!)
export const musicStatus = ref<'missing' | 'ready' | 'playing' | 'paused' | 'error'>(musicTracks.length ? 'ready' : 'missing')

/** Display-only audio controller. Never sends requests to financial APIs. */
export function createBackgroundMusic() {
  let audio: HTMLAudioElement | undefined
  let enabled = false
  let unlocked = false
  let index = 0
  let disposed = false
  function pause() {
    audio?.pause()
    if (audio && musicStatus.value !== 'error') musicStatus.value = 'paused'
  }
  function play() {
    if (disposed || !enabled || !unlocked || document.hidden || !musicTracks.length) return
    if (!audio) {
      audio = new Audio(musicTracks[index])
      audio.volume = .2
      audio.preload = 'none'
      audio.addEventListener('ended', next)
      audio.addEventListener('error', failed)
    }
    void audio.play().then(() => {
      if (disposed || !enabled || document.hidden) { pause(); return }
      musicStatus.value = 'playing'
    }).catch(error => {
      if (disposed) return
      musicStatus.value = error?.name === 'NotAllowedError' ? 'ready' : 'error'
    })
  }
  function next() {
    index = (index + 1) % musicTracks.length
    if (audio) audio.src = musicTracks[index]!
    play()
  }
  function failed() { musicStatus.value = 'error' }
  function unlock() { unlocked = true; play() }
  function visibility() { if (document.hidden) pause(); else play() }
  window.addEventListener('pointerdown', unlock)
  window.addEventListener('keydown', unlock)
  document.addEventListener('visibilitychange', visibility)
  return {
    setEnabled(value: boolean) { enabled = value; if (value) play(); else pause() },
    dispose() {
      disposed = true
      window.removeEventListener('pointerdown', unlock)
      window.removeEventListener('keydown', unlock)
      document.removeEventListener('visibilitychange', visibility)
      pause()
      if (audio) {
        audio.removeEventListener('ended', next)
        audio.removeEventListener('error', failed)
        audio.removeAttribute('src')
        audio.load()
      }
    },
  }
}
