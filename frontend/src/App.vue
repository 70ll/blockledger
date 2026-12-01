<script setup lang="ts">
import { onMounted, onBeforeUnmount, watch } from 'vue'
import { useSettingsStore } from './stores/settings'
import { createBackgroundMusic } from './services/backgroundMusic'
import { createUiSound } from './services/uiSound'
import BookLayout from './components/BookLayout.vue'
const settings = useSettingsStore()
let music: ReturnType<typeof createBackgroundMusic> | undefined
let uiSound: ReturnType<typeof createUiSound> | undefined
onMounted(() => { music = createBackgroundMusic(); music.setEnabled(settings.music); uiSound = createUiSound(() => settings.sound) })
watch(() => settings.music, enabled => music?.setEnabled(enabled))
watch(() => settings.sound, enabled => { if (!enabled) uiSound?.stop() })
onBeforeUnmount(() => { music?.dispose(); uiSound?.dispose() })
</script>

<template>
  <BookLayout />
</template>
