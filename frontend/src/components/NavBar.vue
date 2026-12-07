<template>
  <header class="navbar">
    <div class="container navbar-inner">
      <router-link to="/" class="navbar-brand">
        <span>Think</span><span class="accent">Esports</span>
      </router-link>

      <nav class="navbar-links">
        <router-link to="/tournaments" class="navbar-link" :class="{ active: isActive('tournaments') }">Tournaments</router-link>
        <router-link v-if="playerStore.isLoggedIn" to="/dashboard" class="navbar-link" :class="{ active: isActive('dashboard') }">Dashboard</router-link>
        <router-link v-if="playerStore.isLoggedIn" to="/squads/create" class="navbar-link" :class="{ active: isActive('squad-create') }">Create Squad</router-link>
      </nav>

      <div class="navbar-actions">
        <button v-if="playerStore.isLoggedIn" class="btn btn-outline btn-sm" @click="handleLogout">Sign Out</button>
        <router-link v-else to="/enter" class="btn btn-accent btn-sm">Sign In</router-link>
      </div>
    </div>
  </header>

  <!-- Mobile Bottom Tab Bar -->
  <nav class="mobile-tabs" v-show="playerStore.isLoggedIn">
    <router-link to="/tournaments" class="mobile-tab" :class="{ active: isActive('tournaments') }">
      <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke-width="1.5" stroke="currentColor"><path stroke-linecap="round" stroke-linejoin="round" d="M3.75 3v11.25A2.25 2.25 0 006 16.5h2.25M3.75 3h-1.5m1.5 0h16.5m-16.5 0a2.25 2.25 0 00-2.25 2.25v11.25c0 1.24.996 2.25 2.25 2.25h11.25a2.25 2.25 0 002.25-2.25V6.75A2.25 2.25 0 0018.75 4.5m-15 0l3-3m0 0l-.879-.879m1.279 1.279l10.586 10.586m0 0l.879-.879m-.879 .879L9.593 9.593" /></svg>
      <span>Tournaments</span>
    </router-link>
    <router-link to="/dashboard" class="mobile-tab" :class="{ active: isActive('dashboard') }">
      <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke-width="1.5" stroke="currentColor"><path stroke-linecap="round" stroke-linejoin="round" d="M3.75 3v11.25A2.25 2.25 0 006 16.5h2.25M3.75 3h-1.5m1.5 0h16.5m-16.5 0a2.25 2.25 0 00-2.25 2.25v11.25c0 1.24.996 2.25 2.25 2.25h11.25a2.25 2.25 0 002.25-2.25V6.75A2.25 2.25 0 0018.75 4.5m-15 0l3-3m0 0l-.879-.879m1.279 1.279l10.586 10.586m0 0l.879-.879m-.879 .879L9.593 9.593" /></svg>
      <span>Dashboard</span>
    </router-link>
    <router-link to="/squads/create" class="mobile-tab" :class="{ active: isActive('squad-create') }">
      <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke-width="1.5" stroke="currentColor"><path stroke-linecap="round" stroke-linejoin="round" d="M18 7.5v3m0 0v3m0-3h3m-3 0h-3m-2.25-4.125a3.375 3.375 0 11-6.75 0 3.375 3.375 0 016.75 0zM3 19.235v-.11a6.375 6.375 0 0112.75 0v.109A12.318 12.318 0 019.374 21c-2.331 0-4.512-.645-6.374-1.766z" /></svg>
      <span>Create Squad</span>
    </router-link>
    <a href="/enter" class="mobile-tab" v-if="!playerStore.isLoggedIn">
      <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke-width="1.5" stroke="currentColor"><path stroke-linecap="round" stroke-linejoin="round" d="M15.75 9a4.5 4.5 0 00-9 0v2.435c0 1.959 1.71 3.572 3.874 3.897a9.974 9.974 0 007.252 0c2.165-.325 3.874-1.938 3.874-3.897V9z" /></svg>
      <span>Sign In</span>
    </a>
  </nav>
</template>

<script setup>
import { computed } from "vue";
import { useRoute, useRouter } from "vue-router";
import { usePlayerStore } from "../store/player";
import { useToastStore } from "../store/toast";

const route = useRoute();
const router = useRouter();
const playerStore = usePlayerStore();
const toast = useToastStore();

function isActive(routeName) {
  return route.matched.some(m => m.name === routeName);
}

function handleLogout() {
  playerStore.logout();
  toast.success("Signed out successfully");
  router.push("/");
}
</script>

<style scoped>
/* Uses global .navbar, .mobile-tabs styles from main.css */
.navbar-brand {
  font-family: var(--font-heading);
  font-size: 1.25rem;
  font-weight: 800;
  color: var(--color-text-heading);
  text-decoration: none;
}

.navbar-brand .accent {
  color: var(--color-accent);
}

.navbar-links {
  display: flex;
  align-items: center;
  gap: 8px;
}

.navbar-link {
  padding: 8px 16px;
  border-radius: var(--radius-md);
  font-weight: 500;
  color: var(--color-text-body);
  transition: color var(--transition), background var(--transition);
}

.navbar-link:hover,
.navbar-link.active {
  color: var(--color-accent);
  background: rgba(245, 158, 11, 0.1);
}

.navbar-actions {
  display: flex;
  align-items: center;
  gap: 12px;
}
</style>