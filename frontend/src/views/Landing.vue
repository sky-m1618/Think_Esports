<template>
  <div class="landing">
    <section class="hero">
      <div class="hero-bg"></div>
      <div class="container hero-inner">
        <span class="eyebrow">Season 1 · Registrations Open</span>
        <h1>Compete. Squad up. <br />Own the chicken dinner.</h1>

        <div class="hero-actions">
          <router-link to="/tournaments?status=OPEN_REGISTRATION" class="btn btn-accent">Browse Tournaments</router-link>
          <router-link to="/enter" class="btn btn-accent">Get Started</router-link>
        </div>
      </div>
    </section>

    <section class="section container">
      <div class="flex-between">
        <h2>Open Tournaments</h2>
        <router-link to="/tournaments?status=OPEN_REGISTRATION">View all &rarr;</router-link>
      </div>

      <div v-if="loadingTournaments" class="grid grid-3">
        <div v-for="i in 3" :key="i" class="card skeleton" style="height: 220px"></div>
      </div>
      <EmptyState
        v-else-if="!featured.length"
        emoji="🏆"
        title="No open tournaments"
        message="Check back soon — new tournaments are added regularly."
      />
      <div v-else class="grid grid-3">
        <TournamentCard v-for="t in featured" :key="t.id" :t="t" />
      </div>
    </section>

    <section class="section container">
      <h2>Live &amp; Upcoming Matches</h2>
      <div v-if="loadingTournaments" class="ticker skeleton" style="height: 60px"></div>
      <div v-else-if="liveMatches.length" class="ticker card">
        <div v-for="t in liveMatches" :key="t.id" class="ticker-item">
          <span class="live-dot"></span>
          <span>{{ t.title }}</span>
          <router-link :to="`/standings/${t.id}`" class="btn btn-sm btn-secondary">Standings</router-link>
        </div>
      </div>
      <EmptyState v-else emoji="📡" title="No live matches right now" message="Live tournaments will appear here." />
    </section>

    <section class="section container">
      <h2>Featured Maps</h2>

      <div class="grid grid-4">
        <!-- Map 1: Erangel -->
        <div class="card card-hover map-card">
          <img src="/maps/erangle.jpg" alt="Erangel Map" class="map-image" />
          <div class="map-overlay">
            <div class="map-tag">BGMI</div>
            <div class="map-name">ERANGEL</div>
          </div>
        </div>

        <!-- Map 2: Miramar -->
        <div class="card card-hover map-card">
          <img src="/maps/miramar.webp" alt="Miramar Map" class="map-image" />
          <div class="map-overlay">
            <div class="map-tag">BGMI</div>
            <div class="map-name">MIRAMAR</div>
          </div>
        </div>

        <!-- Map 3: Sanhok -->
        <div class="card card-hover map-card">
          <img src="/maps/sanhok.webp" alt="Sanhok Map" class="map-image" />
          <div class="map-overlay">
            <div class="map-tag">BGMI</div>
            <div class="map-name">SANHOK</div>
          </div>
        </div>

        <!-- Map 4: Vikendi -->
        <div class="card card-hover map-card">
          <img src="/maps/vikendi.webp" alt="Vikendi Map" class="map-image" />
          <div class="map-overlay">
            <div class="map-tag">BGMI</div>
            <div class="map-name">VIKENDI</div>
          </div>
        </div>
      </div>
    </section>

    <section class="section container cta-section">
      <div class="card cta-card">
        <h2>Ready to drop in?</h2>
        <p>Create your squad and book a slot in an upcoming tournament in minutes.</p>
        <router-link to="/enter" class="btn btn-accent">Join Now</router-link>
      </div>
    </section>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from "vue";
import client from "../api/client";
import TournamentCard from "../components/TournamentCard.vue";
import EmptyState from "../components/EmptyState.vue";

const tournaments = ref([]);
const loadingTournaments = ref(true);

const featured = computed(() => tournaments.value.slice(0, 3));
const liveMatches = computed(() => tournaments.value.filter((t) => t.status === "LIVE_MATCH"));

onMounted(async () => {
  try {
    const { data } = await client.get("/tournaments", { params: { status: "OPEN_REGISTRATION" } });
    tournaments.value = data;
  } finally {
    loadingTournaments.value = false;
  }
});
</script>

<style scoped>
.hero {
  position: relative;
  overflow: hidden;
  padding: 100px 0 90px;
}
.hero-bg {
  position: absolute;
  inset: 0;
  z-index: -1;
  background:
    radial-gradient(circle at 20% 20%, rgba(99, 102, 241, 0.18), transparent 45%),
    radial-gradient(circle at 80% 30%, rgba(20, 184, 166, 0.18), transparent 45%),
    radial-gradient(circle at 50% 90%, rgba(251, 113, 133, 0.14), transparent 50%),
    url('https://wallpapercave.com/wp/wp5568541.jpg');

  background-size: cover;
  background-position: center;
  background-repeat: no-repeat;
}


.hero-inner {
  max-width: 780px;
}

.hero-inner h1{
  color: white;
  text-shadow: 0 4px 12px rgba(0, 0, 0, 0.6)
}
.eyebrow {
  display: inline-block;
  background: rgba(251, 191, 36, 0.2);
  color: var(--color-accent);
  padding: 6px 14px;
  border-radius: var(--radius-full);
  font-size: 0.78rem;
  font-weight: 700;
  margin-bottom: 20px;
  border: 1px solid var(--color-accent);
}
.hero h1 {
  font-size: clamp(2rem, 5vw, 3.4rem);
  font-weight: 800;
}

.hero-actions {
  display: flex;
  gap: 14px;
  flex-wrap: wrap;
  margin-top: 12px;
}

.ticker {
  padding: 8px;
}
.ticker-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px 16px;
  font-weight: 600;
  color: var(--color-text-heading);
}
.map-card {
  position: relative;
  height: 180px;
  padding: 0 !important;
  overflow: hidden;
  border-radius: 8px;
  border: 1px solid rgba(255, 255, 255, 0.1);
}

.map-image {
  width: 100%;
  height: 100%;
  object-fit: cover;
  display: block;
  transition: transform 0.3s cubic-bezier(0.25, 0.8, 0.25, 1);
}

/* Elegant visual zoom on hover */
.card-hover:hover .map-image {
  transform: scale(1.08);
}

.map-overlay {
  position: absolute;
  bottom: 0;
  left: 0;
  right: 0;
  background: linear-gradient(transparent, rgba(0, 0, 0, 0.9));
  padding: 12px;
  display: flex;
  flex-direction: column;
  gap: 2px;
  pointer-events: none;
}

.map-tag {
  font-size: 0.7rem;
  font-weight: 800;
  color: var(--color-accent);
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

.map-name {
  font-size: 1rem;
  font-weight: 600;
  color: #ffffff;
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
  0%,
  100% {
    opacity: 1;
  }
  50% {
    opacity: 0.35;
  }
}

.cta-card {
  text-align: center;
  background: linear-gradient(135deg, rgba(251, 191, 36, 0.1), rgba(16, 185, 129, 0.1));
  border: 1px solid var(--color-accent);
  padding: 50px 24px;
}
</style>