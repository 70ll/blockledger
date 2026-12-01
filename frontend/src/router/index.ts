import { createRouter, createWebHistory } from 'vue-router'
import LedgerView from '@/views/LedgerView.vue'
import BookshelfView from '@/views/BookshelfView.vue'
import SavingsView from '@/views/SavingsView.vue'
import AchievementsView from '@/views/AchievementsView.vue'
import SettingsView from '@/views/SettingsView.vue'

// 统计页依赖 ECharts，按需加载，避免把图表库打进首屏包。
const StatisticsView = () => import('@/views/StatisticsView.vue')

export const navigation = [
  { path: '/ledger', label: '本月记账', component: LedgerView },
  { path: '/history', label: '往期账单', component: BookshelfView },
  { path: '/savings', label: '存钱罐', component: SavingsView },
  { path: '/statistics', label: '统计与图表', component: StatisticsView },
  { path: '/achievements', label: '成就', component: AchievementsView },
  { path: '/settings', label: '设置', component: SettingsView },
] as const

const router = createRouter({
  history: createWebHistory(),
  routes: [
    { path: '/', redirect: '/ledger' },
    ...navigation.map(({ path, label, component }) => ({
      path,
      name: path.slice(1),
      component,
      meta: { title: label },
    })),
  ],
  scrollBehavior: () => ({ top: 0 }),
})

export default router
