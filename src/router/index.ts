import { createRouter, createWebHistory } from 'vue-router'
import Home from '../views/Home.vue'
import License from '../views/License.vue'
import Settings from '../views/Settings.vue'
import ApiModule from '../views/modules/ApiModule.vue'
import ScriptsModule from '../views/modules/ScriptsModule.vue'
import RpaModule from '../views/modules/RpaModule.vue'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    {
      path: '/',
      name: 'home',
      component: Home,
      meta: { requiresAuth: true }
    },
    {
      path: '/license',
      name: 'license',
      component: License,
      meta: { requiresAuth: false } // 授权页面不需要验证
    },
    {
      path: '/settings',
      name: 'settings',
      component: Settings,
      meta: { requiresAuth: true }
    },
    {
      path: '/modules/api',
      name: 'api-module',
      component: ApiModule,
      meta: { requiresAuth: true }
    },
    {
      path: '/modules/scripts',
      name: 'scripts-module',
      component: ScriptsModule,
      meta: { requiresAuth: true }
    },
    {
      path: '/modules/rpa',
      name: 'rpa-module',
      component: RpaModule,
      meta: { requiresAuth: true }
    }
  ]
})

// 路由守卫 - 检查授权状态
router.beforeEach(async (to, from, next) => {
  // 如果不需要授权验证，直接通过
  if (!to.meta.requiresAuth) {
    next()
    return
  }
  
  try {
    // 检查授权状态
    const response = await fetch('http://localhost:5001/api/license/status')
    const data = await response.json()
    
    if (data.success && data.data.valid) {
      // 授权有效，允许访问
      next()
    } else {
      // 授权无效，重定向到授权页面
      next('/license')
    }
  } catch (error) {
    console.error('授权检查失败:', error)
    // 网络错误时重定向到授权页面
    next('/license')
  }
})

export default router 