<template>
  <div class="container section">
    <div v-if="loading" class="card skeleton" style="height: 320px"></div>
    <div v-else-if="!tournament" class="empty-state">
      <div class="emoji">🔍</div>
      <h3>Tournament not found</h3>
    </div>
    <template v-else>
      <div class="card detail-hero">
        <div class="flex-between">
          <StatusBadge :status="tournament.status" />
          <router-link :to="`/standings/${tournament.id}`" class="btn btn-sm btn-secondary">View Standings</router-link>
        </div>
        <h2>{{ tournament.title }}</h2>
        <p>{{ tournament.description }}</p>

        <div class="stat-grid">
          <div>
            <span class="label">Map</span>
            <span class="value">{{ tournament.map_name }}</span>
          </div>
          <div>
            <span class="label">Max Squads</span>
            <span class="value">{{ tournament.max_slots }}</span>
          </div>
          <div>
            <span class="label">Booked</span>
            <span class="value">{{ tournament.booked_slots }}</span>
          </div>
          <div>
            <span class="label">Starts</span>
            <span class="value">{{ formatDate(tournament.start_time) }}</span>
          </div>
        </div>

        <!-- Lobby / Room Credentials Section -->
        <div class="lobby-section" v-if="lobbyData">
          <h4>Lobby Info</h4>
          <div class="lobby-grid">
            <div class="lobby-item">
              <span class="label">Status</span>
              <span class="value">{{ lobbyStatus }}</span>
            </div>
            <div class="lobby-item" v-if="lobbyData.room_id">
              <span class="label">Room ID</span>
              <span class="value room-id">{{ lobbyData.room_id }}</span>
            </div>
            <div class="lobby-item" v-if="lobbyData.room_password">
              <span class="label">Password</span>
              <span class="value room-id">{{ lobbyData.room_password }}</span>
            </div>
            <div class="lobby-item" v-if="lobbyData.slot_number">
              <span class="label">Your Slot</span>
              <span class="value">#{{ lobbyData.slot_number }}</span>
            </div>
            <div class="lobby-item" v-if="lobbyData.room_reveals_at">
              <span class="label">Room Opens</span>
              <span class="value">{{ formatDateTime(lobbyData.room_reveals_at) }}</span>
            </div>
          </div>
        </div>

        <!-- Registration / Booking Section -->
        <div class="register-box" v-if="tournament.status === 'OPEN_REGISTRATION' && !hasBooking">
          <template v-if="!playerStore.isLoggedIn">
            <router-link to="/enter" class="btn btn-accent">Sign in to Book Slot</router-link>
          </template>
          <template v-else-if="!playerStore.squads.length">
            <p class="mb-0">You need a squad to book a slot.</p>
            <router-link to="/squads/create" class="btn btn-accent">Create Squad</router-link>
          </template>
          <template v-else>
            <p class="mb-0">Select your squad to book a slot:</p>
            <select v-model="selectedSquadId" class="team-select">
              <option value="" disabled>Select a squad you lead</option>
              <option v-for="s in playerStore.squads" :key="s.id" :value="s.id">{{ s.name }} ({{ s.tag }})</option>
            </select>
            <button class="btn btn-accent" :disabled="!selectedSquadId || booking" @click="bookSlot">
              <span v-if="booking" class="spinner"></span>
              <span v-else>Book Slot</span>
            </button>
          </template>
        </div>

        <!-- Cancel Booking -->
        <div class="register-box" v-if="hasBooking && tournament.status === 'OPEN_REGISTRATION'">
          <p class="mb-0">You have a confirmed booking (Slot #{{ myBooking?.slot_number }}).</p>
          <button class="btn btn-outline" @click="cancelBooking">Cancel Booking</button>
        </div>

        <!-- Live Match Info -->
        <div class="register-box" v-if="tournament.status === 'LIVE_MATCH' && lobbyData?.room_id">
          <div class="live-match-banner">
            <span class="live-dot"></span>
            <strong>MATCH LIVE</strong> - Room credentials are visible above
          </div>
        </div>

        <!-- Pending Audit -->
        <div class="register-box" v-if="tournament.status === 'PENDING_AUDIT' && hasBooking && isSquadLeader">
          <p class="mb-0">Submit your match results:</p>
          <router-link :to="`/submit-result/${tournament.id}`" class="btn btn-accent">Submit Results</router-link>
        </div>
      </div>

      <section class="section">
        <h3>Registered Squads ({{ tournament.booked_slots }})</h3>
        <EmptyState v-if="!tournament.bookings?.length" emoji="👥" title="No squads registered yet" />
        <div v-else class="grid grid-3">
          <div v-for="b in tournament.bookings" :key="b.id" class="card reg-card">
            <router-link :to="`/squads/${b.squad_id}`"><strong>{{ b.squad?.name }}</strong></router-link>
            <span class="tag-pill">{{ b.squad?.tag }}</span>
            <span class="badge badge-{{ b.payment_status }}">{{ b.payment_status }}</span>
            <div class="slot-num">Slot #{{ b.slot_number }}</div>
          </div>
        </div>
      </section>

      <section class="section" v-if="tournament.matches?.length">
        <h3>Matches</h3>
        <div class="match-list">
          <div v-for="m in tournament.matches" :key="m.id" class="card match-row">
            <div>
              <strong>{{ m.match_name }}</strong>
              <p class="mb-0" style="font-size: 0.82rem">{{ m.map_name }} &middot; {{ formatDate(m.match_date) }}</p>
            </div>
            <StatusBadge :status="m.status === 'live' ? 'ongoing' : m.status === 'scheduled' ? 'upcoming' : 'completed'" />
          </div>
        </div>
      </section>

      <section class="section" v-if="tournament.rules">
        <h3>Rules</h3>
        <div class="card">
          <p class="mb-0" style="white-space: pre-wrap">{{ tournament.rules }}</p>
        </div>
      </section>
    </template>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, watch } from "vue";
import { useRoute } from "vue-router";
import client from "../api/client";
import { usePlayerStore } from "../store/player";
import { useToastStore } from "../store/toast";
import StatusBadge from "../components/StatusBadge.vue";
import EmptyState from "../components/EmptyState.vue";

const route = useRoute();
const playerStore = usePlayerStore();
const toast = useToastStore();

const tournament = ref(null);
const loading = ref(true);
const lobbyData = ref(null);
const selectedSquadId = ref("");
const booking = ref(false);
const cancelling = ref(false);

const hasBooking = computed(() => {
  if (!playerStore.isLoggedIn || !tournament.value?.bookings) return false;
  const squadIds = playerStore.squads.map(s => s.id);
  return tournament.value.bookings.some(b => squadIds.includes(b.squad_id));
});

const myBooking = computed(() => {
  if (!tournament.value?.bookings) return null;
  const squadIds = playerStore.squads.map(s => s.id);
  return tournament.value.bookings.find(b => squadIds.includes(b.squad_id));
});

const isSquadLeader = computed(() => {
  if (!playerStore.player) return false;
  return playerStore.squads.some(s => s.leader_id === playerStore.player.id);
});

const lobbyStatus = computed(() => {
  if (!lobbyData.value) return "Loading...";
  if (lobbyData.value.room_id) return "Room credentials available";
  if (lobbyData.value.room_reveals_at) return "Room opens 15 min before match";
  return "Not yet available";
});

function formatDate(d) {
  return d
    ? new Date(d).toLocaleString(undefined, { day: "numeric", month: "short", year: "numeric", hour: "2-digit", minute: "2-digit" })
    : "TBA";
}

function formatDateTime(d) {
  return d
    ? new Date(d).toLocaleString(undefined, { day: "numeric", month: "short", year: "numeric", hour: "2-digit", minute: "2-digit" })
    : "TBA";
}

async function load() {
  loading.value = true;
  try {
    const { data } = await client.get(`/tournaments/${route.params.id}`);
    tournament.value = data;

    // Load lobby data if logged in
    if (playerStore.isLoggedIn) {
      await loadLobby();
    }
  } catch (e) {
    toast.error(e.friendlyMessage);
  } finally {
    loading.value = false;
  }
}

async function loadLobby() {
  try {
    const { data } = await client.get(`/tournaments/${route.params.id}/lobby`);
    lobbyData.value = data;
  } catch (e) {
    // Silent fail for lobby
  }
}

async function bookSlot() {
  booking.value = true;
  try {
    await client.post(`/slots/book`, { tournament_id: route.params.id, squad_id: selectedSquadId.value });
    toast.success("Slot booked successfully!");
    await load();
  } catch (e) {
    toast.error(e.friendlyMessage);
  } finally {
    booking.value = false;
  }
}

async function cancelBooking() {
  if (!myBooking.value) return;
  cancelling.value = true;
  try {
    await client.delete(`/slots/${myBooking.value.id}`);
    toast.success("Booking cancelled");
    await load();
  } catch (e) {
    toast.error(e.friendlyMessage);
  } finally {
    cancelling.value = false;
  }
}

onMounted(async () => {
  await load();
  if (playerStore.isLoggedIn) {
    try {
      await playerStore.fetchSquads();
      await playerStore.fetchBookings();
    } catch {
      /* not fatal */
    }
  }
});

// Reload lobby when tournament status changes
watch(() => tournament.value?.status, () => {
  if (playerStore.isLoggedIn) loadLobby();
});
</script>

<style scoped>
.detail-hero h2 {
  margin-top: 14px;
}
.stat-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 16px;
  margin: 20px 0;
}
.stat-grid .label {
  display: block;
  font-size: 0.72rem;
  text-transform: uppercase;
  color: var(--color-text-body);
}
.stat-grid .value {
  display: block;
  font-weight: 700;
  font-size: 1.1rem;
  color: var(--color-text-heading);
}
@media (max-width: 640px) {
  .stat-grid {
    grid-template-columns: repeat(2, 1fr);
  }
}
.register-box {
  display: flex;
  align-items: center;
  gap: 12px;
  flex-wrap: wrap;
  padding-top: 16px;
  border-top: 1px solid var(--color-border);
}
.team-select {
  min-height: 44px;
  border-radius: var(--radius-md);
  border: 1.5px solid var(--color-border);
  padding: 0 12px;
}
.reg-card {
  display: flex;
  flex-direction: column;
  gap: 8px;
}
.reg-card .tag-pill {
  align-self: flex-start;
}
.slot-num {
  font-size: 0.8rem;
  color: var(--color-text-body);
}
.match-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}
.match-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.lobby-section {
  margin-top: 20px;
  padding-top: 16px;
  border-top: 1px solid var(--color-border);
}
.lobby-section h4 {
  margin-bottom: 12px;
  font-size: 1rem;
}
.lobby-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
  gap: 12px;
}
.lobby-item {
  display: flex;
  flex-direction: column;
  gap: 4px;
}
.lobby-item .label {
  font-size: 0.7rem;
  text-transform: uppercase;
  color: var(--color-text-body);
}
.lobby-item .value {
  font-weight: 600;
}
.room-id {
  font-family: monospace;
  background: rgba(0,0,0,0.3);
  padding: 4px 8px;
  border-radius: var(--radius-sm);
}
.live-match-banner {
  display: flex;
  align-items: center;
  gap: 8px;
  background: linear-gradient(90deg, rgba(16, 185, 129, 0.2), transparent);
  padding: 12px 16px;
  border-radius: var(--radius-md);
  border: 1px solid var(--color-success);
  color: var(--color-success);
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