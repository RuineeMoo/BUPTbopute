import { createStore } from 'vuex';

export default createStore({
    state: {
        isLoggedIn: false
    },
    mutations: {
        login(state) {
        state.isLoggedIn = true;
        },
        logout(state) {
        state.isLoggedIn = false;
        },
        setLogin(state, user) {
            state.isLoggedIn = true;
            state.user = user;
        },
    },
    actions: {
        login({ commit }) {
        commit('login');
        },
        logout({ commit }) {
        commit('logout');
        }
    },
    getters: {
        isLoggedIn: state => state.isLoggedIn
    }
});