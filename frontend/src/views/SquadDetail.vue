<template>
  <div class="container section">
    <div v-if="loading" class="card skeleton" style="height: 200px"></div>
    <div v-else-if="!squad" class="empty-state">
      <div class="emoji">🔍</div>
      <h3>Squad not found</h3>
    </div>
    <template v-else>
      <div class="card">
        <div class="flex-between" style="margin-bottom: 20px">
          <div>
            <h2>{{ squad.name }}</h2>
            <span class="tag-pill">{{ squad.tag }}</span>
          </div>
          <div v-if="isLeader" class="flex-between" style="gap: 10px">
            <router-link :to="`/squads/${squad.id}/edit`" class="btn btn-outline">Edit</router-link>
            <button class="btn btn-danger" @click="deleteSquad">Delete</button>
          </div>
        </div>

        <div v-if="squad.logo_url" style="margin-bottom: 20px">
          <img :src="squad.logo_url" alt="{{ squad.name }} logo" style="max-width: 150px; border-radius: var(--radius-md)" />
        </div>

        <h3>Members</h3>
        <div class="grid grid-2" style="margin-top: 10px">
          <div v-for="m in squad.players" :key="m.id" class="card member-card">
            <div class="flex-between">
              <strong>{{ m.ign }}</strong>
              <span v-if="m.is_sub" class="badge badge-warning">Sub</span>
            </div>
            <p class="mb-0" style="font-size: 0.85rem; color: var(--color-text-body)">
              UID: {{ m.bgmi_uid }}
            </p>
            <p class="mb-0" style="font-size: 0.8rem; color: var(--color-text-muted)">
              Role: {{ m.role }}
            </p>
            <div v-if="m.id === squad.leader_id" class="badge badge-success" style="margin-top: 8px; font-size: 0.7rem">Leader</div>
          </div>
        </div>

        <div v-if="squad.bookings?.length" class="section">
          <h3>Tournament Bookings</h3>
          <div class="grid grid-3">
            <div v-for="b in squad.bookings" :key="b.id" class="card reg-card">
              <router-link :to="`/tournaments/${b.tournament_id}`"><strong>{{ b.tournament?.title }}</strong></router-link>
              <span class="tag-pill">{{ b.tournament?.map_name }}</span>
              <span class="badge badge-{{ b.payment_status }}">{{ b.payment_status }}</span>
              <div class="slot-num">Slot #{{ b.slot_number }}</div>
              <div v-if="b.tournament?.status === 'LIVE_MATCH'" class="live-match-banner">
                <span class="live-dot"></span> LIVE
              </div>
            </div>
          </div>
        </div>
      </div>
    </template>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from "vue";
import { useRoute, useRouter } from "vue-router";
import client from "../api/client";
import { usePlayerStore } from "../store/player";
import { useToastStore } from "../store/toast";

const route = useRoute();
const router = useRouter();
const playerStore = usePlayerStore();
const toast = useToastStore();

const squad = ref(null);
const loading = ref(true);

const isLeader = computed(() => {
  return playerStore.player && squad.value?.leader_id === playerStore.player.id;
});

async function load() {
  try {
    const { data } = await client.get(`/squads/${route.params.id}`);
    squad.value = data;
  } catch (e) {
    toast.error(e.friendlyMessage);
  } finally {
    loading.value = false;
  }
}

async function deleteSquad() {
  if (!confirm("Are you sure you want to delete this squad?")) return;
  try {
    await client.delete(`/squads/${route.params.id}`);
    toast.success("Squad deleted");
    router.push("/dashboard");
  } catch (e) {
    toast.error(e.friendlyMessage);
  }
}

onMounted(load);
</script>

<style scoped>
.member-card {
  padding: 16px;
}
.tag-pill {
  background: #eef2ff;
  color: var(--color-primary-dark);
  padding: 2px 10px;
  border-radius: var(--radius-full);
  font-size: 0.72rem;
  font-weight: 700;
}
.reg-card {
  display: flex;
  flex-direction: column;
  gap: 8px;
}
.slot-num {
  font-size: 0.8rem;
  color: var(--color-text-body);
}
.live-match-banner {
  display: flex;
  align-items: center;
  gap: 8px;
  background: linear-gradient(90deg, rgba(16, 185, 129, 0.2), transparent);
  padding: 8px 12px;
  border-radius: var(--radius-md);
  border: 1px solid var(--color-success);
  color: var(--color-success);
  font-size: 0.8rem;
}
.live-dot {
  width: 9px;
  height: 9px;
  border-radius: 50%;
  background: var(--color-success);
  animation: pulse 1.4s ease infinite;
  flex-shrink: 0;
}
@keyframes pulse {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.35; }
}
</style>