<template>
  <div class="container section">
    <div class="flex-between">
      <h2>{{ tournamentTitle }}</h2>
      <StatusBadge v-if="tournamentStatus" :status="tournamentStatus" />
    </div>

    <div v-if="loading" class="card skeleton" style="height: 320px"></div>
    <EmptyState v-else-if="!rows.length" emoji="📊" title="No results yet" message="Results will appear once matches are played and approved." />
    <div v-else class="card table-wrap">
      <table>
        <thead>
          <tr>
            <th>Rank</th>
            <th>Squad</th>
            <th>Matches</th>
            <th>WWCD</th>
            <th>Placement Pts</th>
            <th>Finish Pts</th>
            <th>Total Points</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="r in paginated" :key="r.team_id" :class="rankClass(r.rank)">
            <td>
              <span v-if="r.rank <= 3" class="medal">{{ ["🥇", "🥈", "🥉"][r.rank - 1] }}</span>
              <span v-else>{{ r.rank }}</span>
            </td>
            <td>
              <router-link :to="`/squads/${r.team_id}`">
                <strong>{{ r.squad_name }}</strong> <span class="tag-pill">{{ r.squad_tag }}</span>
              </router-link>
            </td>
            <td>{{ r.matches_played }}</td>
            <td>{{ r.wwcd }}</td>
            <td>{{ r.placement_pts }}</td>
            <td>{{ r.finish_pts }}</td>
            <td><strong>{{ r.total_pts }}</strong></td>
          </tr>
        </tbody>
      </table>
    </div>

    <div v-if="totalPages > 1" class="pagination">
      <button class="btn btn-sm btn-outline" :disabled="page === 1" @click="page--">Prev</button>
      <span>Page {{ page }} of {{ totalPages }}</span>
      <button class="btn btn-sm btn-outline" :disabled="page === totalPages" @click="page++">Next</button>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from "vue";
import { useRoute } from "vue-router";
import client from "../api/client";
import { useToastStore } from "../store/toast";
import EmptyState from "../components/EmptyState.vue";
import StatusBadge from "../components/StatusBadge.vue";

const route = useRoute();
const toast = useToastStore();
const rows = ref([]);
const loading = ref(true);
const tournamentTitle = ref("");
const tournamentStatus = ref("");
const page = ref(1);
const pageSize = 15;

const totalPages = computed(() => Math.max(1, Math.ceil(rows.value.length / pageSize)));
const paginated = computed(() => rows.value.slice((page.value - 1) * pageSize, page.value * pageSize));

function rankClass(rank) {
  if (rank === 1) return "rank-gold";
  if (rank === 2) return "rank-silver";
  if (rank === 3) return "rank-bronze";
  return "";
}

onMounted(async () => {
  try {
    const { data } = await client.get(`/standings/${route.params.tournamentId}`);
    tournamentTitle.value = data.tournament_title || "Leaderboard";
    tournamentStatus.value = "COMPLETED"; // Standings only shown for completed tournaments
    rows.value = data.standings || [];
  } catch (e) {
    toast.error(e.friendlyMessage);
  } finally {
    loading.value = false;
  }
});
</script>

<style scoped>
.table-wrap {
  overflow-x: auto;
  padding: 0;
}
table {
  width: 100%;
  border-collapse: collapse;
  min-width: 720px;
}
th,
td {
  text-align: left;
  padding: 14px 18px;
  font-size: 0.9rem;
  border-bottom: 1px solid var(--color-border);
}
th {
  color: var(--color-text-body);
  font-size: 0.75rem;
  text-transform: uppercase;
  letter-spacing: 0.03em;
}
.rank-gold {
  background: linear-gradient(90deg, #fef9c3, transparent);
}
.rank-silver {
  background: linear-gradient(90deg, #f1f5f9, transparent);
}
.rank-bronze {
  background: linear-gradient(90deg, #ffedd5, transparent);
}
.medal {
  font-size: 1.1rem;
}
.tag-pill {
  background: #eef2ff;
  color: var(--color-primary-dark);
  padding: 1px 8px;
  border-radius: var(--radius-full);
  font-size: 0.7rem;
  font-weight: 700;
}
.pagination {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 16px;
  margin-top: 24px;
  font-size: 0.9rem;
}
</style>