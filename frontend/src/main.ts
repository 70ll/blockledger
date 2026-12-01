import { createApp } from 'vue'
import { createPinia } from 'pinia'
import App from './App.vue'
import router from './router'
import { useSettingsStore } from './stores/settings'
import './style.css'

const pinia = createPinia()
useSettingsStore(pinia).apply()

createApp(App).use(pinia).use(router).mount('#app')
