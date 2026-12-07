<template>
  <div class="container section">
    <div class="dash-header card">
      <div>
        <h2>Welcome back, {{ playerStore.player?.username || playerStore.player?.player_name }} 👋</h2>
        <p class="mb-0">{{ playerStore.player?.email || playerStore.player?.phone_number }}</p>
      </div>
      <div class="dash-stats">
        <div>
          <span class="stat-value">{{ playerStore.squads.length }}</span>
          <span class="stat-label">Squads</span>
        </div>
        <div>
          <span class="stat-value">{{ playerStore.bookings.length }}</span>
          <span class="stat-label">Bookings</span>
        </div>
      </div>
    </div>

    <div class="quick-actions">
      <router-link to="/squads/create" class="btn btn-accent">+ Create Squad</router-link>
      <router-link to="/tournaments?status=OPEN_REGISTRATION" class="btn btn-outline">Browse Open Tournaments</router-link>
    </div>

    <section class="section">
      <div class="flex-between">
        <h3>My Squads</h3>
        <router-link v-if="!playerStore.squads.length" to="/squads/create" class="btn btn-sm btn-accent">Create Squad</router-link>
      </div>
      <div v-if="loading" class="grid grid-3">
        <div v-for="i in 2" :key="i" class="card skeleton" style="height: 140px"></div>
      </div>
      <EmptyState
        v-else-if="!playerStore.squads.length"
        emoji="🛡️"
        title="No squads yet"
        message="Create a squad to start booking tournament slots."
      >
        <router-link to="/squads/create" class="btn btn-primary" style="margin-top: 12px">Create Squad</router-link>
      </EmptyState>
      <div v-else class="grid grid-3">
        <router-link v-for="squad in playerStore.squads" :key="squad.id" :to="`/squads/${squad.id}`" class="card card-hover">
          <div class="flex-between">
            <strong>{{ squad.name }}</strong>
            <span class="tag-pill">{{ squad.tag }}</span>
          </div>
          <p class="mb-0" style="margin-top: 8px; font-size: 0.85rem">{{ squad.players?.length || squad.member_count }} / 5 players</p>
          <div v-if="squad.leader_id === playerStore.player?.id" class="badge badge-success" style="margin-top: 8px; font-size: 0.7rem">Leader</div>
        </router-link>
      </div>
    </section>

    <section class="section">
      <h3>My Bookings</h3>
      <div v-if="loading" class="card skeleton" style="height: 100px"></div>
      <EmptyState
        v-else-if="!playerStore.bookings.length"
        emoji="📝"
        title="No bookings yet"
        message="Book a slot for your squad in an upcoming tournament."
      />
      <div v-else class="reg-list">
        <div v-for="b in playerStore.bookings" :key="b.id" class="card reg-row">
          <div>
            <strong>{{ b.squad?.name }}</strong>
            <p class="mb-0" style="font-size: 0.82rem">{{ b.tournament?.title }} · Slot #{{ b.slot_number }}</p>
            <p class="mb-0" style="font-size: 0.75rem; color: var(--color-text-muted)">Booked {{ formatDate(b.created_at) }}</p>
          </div>
          <div style="display: flex; flex-direction: column; align-items: flex-end; gap: 4px">
            <span class="badge" :class="`badge-${b.payment_status}`">{{ b.payment_status }}</span>
            <span class="badge" :class="statusBadgeClass(b.tournament?.status)">{{ formatStatus(b.tournament?.status) }}</span>
          </div>
        </div>
      </div>
    </section>
  </div>
</template>

<script setup>
import { ref, onMounted } from "vue";
import { usePlayerStore } from "../store/player";
import { useToastStore } from "../store/toast";
import EmptyState from "../components/EmptyState.vue";

const playerStore = usePlayerStore();
const toast = useToastStore();
const loading = ref(true);

function formatDate(d) {
  return d ? new Date(d).toLocaleDateString(undefined, { day: "numeric", month: "short" }) : "";
}

function formatStatus(status) {
  const map = {
    'OPEN_REGISTRATION': 'Open',
    'LOCKED': 'Locked',
    'LIVE_MATCH': 'Live',
    'PENDING_AUDIT': 'Pending',
    'COMPLETED': 'Completed',
    'DRAFT': 'Draft',
  };
  return map[status] || status;
}

function statusBadgeClass(status) {
  const map = {
    'OPEN_REGISTRATION': 'badge-info',
    'LOCKED': 'badge-warning',
    'LIVE_MATCH': 'badge-success',
    'PENDING_AUDIT': 'badge-warning',
    'COMPLETED': 'badge-default',
    'DRAFT': 'badge-default',
  };
  return map[status] || 'badge-default';
}

onMounted(async () => {
  try {
    await playerStore.fetchMe();
    await playerStore.fetchSquads();
    await playerStore.fetchBookings();
  } catch (e) {
    toast.error(e.friendlyMessage);
  } finally {
    loading.value = false;
  }
});
</script>

<style scoped>
.dash-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  flex-wrap: wrap;
  gap: 16px;
}
.dash-stats {
  display: flex;
  gap: 28px;
}
.stat-value {
  display: block;
  font-size: 1.6rem;
  font-weight: 800;
  color: var(--color-accent);
  text-align: center;
}
.stat-label {
  display: block;
  font-size: 0.78rem;
  color: var(--color-text-body);
  text-align: center;
}
.quick-actions {
  display: flex;
  gap: 14px;
  margin-top: 24px;
  flex-wrap: wrap;
}
.tag-pill {
  background: #eef2ff;
  color: var(--color-primary-dark);
  padding: 2px 10px;
  border-radius: var(--radius-full);
  font-size: 0.72rem;
  font-weight: 700;
}
.reg-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}
.reg-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  flex-wrap: wrap;
  gap: 12px;
}
</style>