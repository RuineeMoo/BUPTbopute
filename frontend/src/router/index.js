import { createRouter, createWebHashHistory } from "vue-router";
import store from "../store";

const routes = [
  {
    path: "/",
    name: "Home",
    component: () => import("../views/login/LoginView.vue"),
    meta: { requiresAuth: false }
  },
  {
    path: "/login",
    name: "Login",
    component: () => import("../views/login/LoginView.vue"),
    meta: { requiresAuth: false }
  },
  {
    path: "/reception",
    name: "Reception",
    component: () => import("../views/reception_board/RecpBoardView.vue"),
    meta: { requiresAuth: true }
  },
  {
    path: "/acmanager",
    name: "Acmanager",
    component: () => import("../views/ac_manager/ac_manager.vue"),
    meta: { requiresAuth: false }
  },
  {
    path: "/client",
    name: "Client",
    component: () => import("../views/client_panel/client_panel.vue"),
    props: true,
    meta: { requiresAuth: true }
  },
];

const router = createRouter({
  history: createWebHashHistory(),
  routes,
});

router.beforeEach((to, from, next) => {
  if (to.matched.some(record => record.meta.requiresAuth)) {
    if (!store.getters.isLoggedIn && !localStorage.getItem('user')) {
      next({ path: '/login',
            query: { redirect: to.fullPath } });
    } else {
      next();
    }
  } else {
    next();
  }
});

export default router;