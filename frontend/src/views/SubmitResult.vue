<template>
  <div class="container section">
    <h2>Submit Match Result</h2>
    <p class="mb-lg" v-if="tournament">Tournament: {{ tournament.title }}</p>

    <div v-if="loading" class="card skeleton" style="height: 200px"></div>
    <form v-else-if="tournament" @submit.prevent="submit" class="card">
      <div class="field">
        <label>Match</label>
        <select v-model="form.match_id" required>
          <option value="" disabled>Select match</option>
          <option v-for="m in tournament.matches" :key="m.id" :value="m.id">
            {{ m.match_name }} ({{ m.map_name }}) - {{ formatDate(m.match_date) }}
          </option>
        </select>
        <p v-if="errors.match_id" class="error-text">{{ errors.match_id }}</p>
      </div>

      <div class="field">
        <label>Placement Rank</label>
        <input v-model.number="form.placement_rank" type="number" min="1" max="100" placeholder="1" required />
        <p class="hint">Your squad's final placement (1 = Winner Winner Chicken Dinner)</p>
        <p v-if="errors.placement_rank" class="error-text">{{ errors.placement_rank }}</p>
      </div>

      <div class="field">
        <label>Finishes (Kills)</label>
        <input v-model.number="form.finishes" type="number" min="0" max="50" placeholder="0" required />
        <p class="hint">Total kills by your squad</p>
        <p v-if="errors.finishes" class="error-text">{{ errors.finishes }}</p>
      </div>

      <div class="field">
        <label>Screenshot URL (optional)</label>
        <input v-model="form.screenshot_url" type="url" placeholder="https://example.com/screenshot.png" />
        <p class="hint">Link to match result screenshot (Imgur, Discord, etc.)</p>
        <p v-if="errors.screenshot_url" class="error-text">{{ errors.screenshot_url }}</p>
      </div>

      <div class="points-preview" v-if="form.placement_rank || form.finishes">
        <h4>Points Preview</h4>
        <div class="points-breakdown">
          <div>
            <span>Placement Points</span>
            <strong>{{ placementPoints }}</strong>
          </div>
          <div>
            <span>Finish Points</span>
            <strong>{{ finishPoints }}</strong>
          </div>
          <div class="total">
            <span>Total</span>
            <strong>{{ totalPoints }}</strong>
          </div>
        </div>
      </div>

      <div class="form-actions">
        <button type="submit" class="btn btn-accent" :disabled="submitting">
          <span v-if="submitting" class="spinner"></span>
          <span v-else>Submit Result</span>
        </button>
        <router-link :to="`/tournaments/${tournament.id}`" class="btn btn-outline">Cancel</router-link>
      </div>
    </form>
    <EmptyState v-else emoji="🔍" title="Tournament not found" />
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from "vue";
import { useRoute, useRouter } from "vue-router";
import client from "../api/client";
import { usePlayerStore } from "../store/player";
import { useToastStore } from "../store/toast";
import EmptyState from "../components/EmptyState.vue";

const route = useRoute();
const router = useRouter();
const playerStore = usePlayerStore();
const toast = useToastStore();

const tournament = ref(null);
const loading = ref(true);
const submitting = ref(false);
const errors = ref({});

const form = ref({
  match_id: "",
  placement_rank: 1,
  finishes: 0,
  screenshot_url: "",
});

// Placement points table (matching backend)
const PLACEMENT_POINTS = {
  1: 15, 2: 12, 3: 10, 4: 8, 5: 6,
  6: 4, 7: 2, 8: 1,
};

const placementPoints = computed(() => PLACEMENT_POINTS[form.value.placement_rank] || 0);
const finishPoints = computed(() => form.value.finishes * 1);
const totalPoints = computed(() => placementPoints.value + finishPoints.value);

async function load() {
  try {
    const { data } = await client.get(`/tournaments/${route.params.tournamentId}`);
    tournament.value = data;
  } catch (e) {
    toast.error(e.friendlyMessage);
  } finally {
    loading.value = false;
  }
}

function validateForm() {
  errors.value = {};
  let valid = true;

  if (!form.value.match_id) {
    errors.value.match_id = "Please select a match";
    valid = false;
  }

  if (!form.value.placement_rank || form.value.placement_rank < 1) {
    errors.value.placement_rank = "Placement rank must be at least 1";
    valid = false;
  }

  if (form.value.finishes === undefined || form.value.finishes < 0) {
    errors.value.finishes = "Finishes must be 0 or more";
    valid = false;
  }

  if (form.value.screenshot_url && !/^https?:\/\//.test(form.value.screenshot_url)) {
    errors.value.screenshot_url = "Screenshot URL must start with http:// or https://";
    valid = false;
  }

  return valid;
}

async function submit() {
  if (!validateForm()) return;

  submitting.value = true;
  try {
    await client.post("/standings/submit", {
      tournament_id: route.params.tournamentId,
      match_id: form.value.match_id,
      placement_rank: form.value.placement_rank,
      finishes: form.value.finishes,
      screenshot_url: form.value.screenshot_url || null,
    });
    toast.success("Result submitted! Awaiting admin approval.");
    router.push(`/tournaments/${route.params.tournamentId}`);
  } catch (e) {
    toast.error(e.friendlyMessage);
  } finally {
    submitting.value = false;
  }
}

function formatDate(d) {
  return d
    ? new Date(d).toLocaleString(undefined, { day: "numeric", month: "short", year: "numeric", hour: "2-digit", minute: "2-digit" })
    : "TBA";
}

onMounted(async () => {
  if (playerStore.isLoggedIn) {
    await playerStore.fetchSquads();
  }
  await load();
});
</script>

<style scoped>
.points-preview {
  background: rgba(251, 191, 36, 0.1);
  border: 1px solid var(--color-accent);
  border-radius: var(--radius-md);
  padding: 16px;
  margin: 16px 0;
}
.points-breakdown {
  display: flex;
  flex-direction: column;
  gap: 8px;
}
.points-breakdown > div {
  display: flex;
  justify-content: space-between;
  padding: 4px 0;
}
.points-breakdown .total {
  border-top: 1px solid var(--color-border);
  margin-top: 4px;
  padding-top: 8px;
  font-size: 1.1rem;
}
.form-actions {
  display: flex;
  gap: 12px;
  flex-wrap: wrap;
  margin-top: 20px;
}
</style>