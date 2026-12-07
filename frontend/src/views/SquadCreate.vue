<template>
  <div class="container section">
    <h2>Create Squad</h2>
    <p class="mb-lg">Create your squad and add players. Minimum 4 players required to join tournaments.</p>

    <div v-if="loading" class="card skeleton" style="height: 200px"></div>
    <form v-else @submit.prevent="submit" class="card">
      <div class="field">
        <label>Squad Name</label>
        <input v-model="form.name" type="text" placeholder="Enter squad name" maxlength="80" required />
        <p v-if="errors.name" class="error-text">{{ errors.name }}</p>
      </div>

      <div class="field">
        <label>Squad Tag</label>
        <input v-model="form.tag" type="text" placeholder="TAG" maxlength="4" style="text-transform: uppercase" required />
        <p class="hint">3-4 alphanumeric characters (e.g., TSM, GOD, 4AM)</p>
        <p v-if="errors.tag" class="error-text">{{ errors.tag }}</p>
      </div>

      <div class="field">
        <label>Logo URL (optional)</label>
        <input v-model="form.logo_url" type="url" placeholder="https://example.com/logo.png" />
      </div>

      <h4 style="margin: 20px 0 10px">Players (4-5 required)</h4>
      <p class="hint mb-md">Add 4-5 players including yourself. Each needs a valid BGMI UID (9-12 digits).</p>

      <div class="players-list">
        <div v-for="(player, index) in form.players" :key="index" class="player-row card">
          <div class="player-header">
            <strong>{{ index === 0 ? 'Leader (You)' : `Player ${index}` }}</strong>
            <button v-if="index > 0" type="button" class="btn btn-sm btn-ghost" @click="removePlayer(index)">Remove</button>
          </div>
          <div class="field" style="margin-top: 10px">
            <label>In-Game Name (IGN)</label>
            <input v-model="player.ign" type="text" placeholder="Enter IGN" maxlength="80" required />
            <p v-if="errors[`players.${index}.ign`]" class="error-text">{{ errors[`players.${index}.ign`] }}</p>
          </div>
          <div class="field">
            <label>BGMI UID</label>
            <input v-model="player.bgmi_uid" type="text" placeholder="1234567890" maxlength="12" required />
            <p class="hint">9-12 numeric digits</p>
            <p v-if="errors[`players.${index}.bgmi_uid`]" class="error-text">{{ errors[`players.${index}.bgmi_uid`] }}</p>
          </div>
          <div class="field">
            <label>Role</label>
            <select v-model="player.role" required>
              <option value="assaulter">Assaulter</option>
              <option value="support">Support</option>
              <option value="sniper">Sniper</option>
              <option value="igl">IGL</option>
              <option value="free_agent">Free Agent</option>
            </select>
          </div>
          <div class="field">
            <label>
              <input type="checkbox" v-model="player.is_sub" />
              Substitute
            </label>
          </div>
        </div>
      </div>

      <button type="button" class="btn btn-outline" @click="addPlayer" v-if="form.players.length < 5" style="margin-top: 10px">
        + Add Player
      </button>

      <div class="form-actions" style="margin-top: 20px">
        <button type="submit" class="btn btn-accent" :disabled="submitting">
          <span v-if="submitting" class="spinner"></span>
          <span v-else>Create Squad</span>
        </button>
        <router-link to="/dashboard" class="btn btn-outline">Cancel</router-link>
      </div>
    </form>
  </div>
</template>

<script setup>
import { ref, reactive, computed } from "vue";
import { useRouter } from "vue-router";
import client from "../api/client";
import { usePlayerStore } from "../store/player";
import { useToastStore } from "../store/toast";

const router = useRouter();
const playerStore = usePlayerStore();
const toast = useToastStore();

const form = reactive({
  name: "",
  tag: "",
  logo_url: "",
  players: [
    { ign: "", bgmi_uid: "", role: "igl", is_sub: false }, // Leader (current user)
  ],
});

const submitting = ref(false);
const errors = ref({});
const loading = ref(true);

async function loadPlayerInfo() {
  try {
    await playerStore.fetchMe();
    if (playerStore.player) {
      form.players[0].ign = playerStore.player.username || "";
    }
  } catch (e) {
    // Silent fail
  } finally {
    loading.value = false;
  }
}

function addPlayer() {
  if (form.players.length < 5) {
    form.players.push({ ign: "", bgmi_uid: "", role: "assaulter", is_sub: false });
  }
}

function removePlayer(index) {
  form.players.splice(index, 1);
}

function validateForm() {
  errors.value = {};
  let valid = true;

  if (!form.name.trim()) {
    errors.value.name = "Squad name is required";
    valid = false;
  }

  if (!form.tag.trim()) {
    errors.value.tag = "Squad tag is required";
    valid = false;
  } else if (!/^[A-Za-z0-9]{3,4}$/.test(form.tag)) {
    errors.value.tag = "Squad tag must be 3-4 alphanumeric characters";
    valid = false;
  }

  if (form.players.length < 4) {
    errors.value.players = "Minimum 4 players required";
    valid = false;
  }

  const seenUids = new Set();
  form.players.forEach((player, index) => {
    if (!player.ign.trim()) {
      errors.value[`players.${index}.ign`] = "IGN is required";
      valid = false;
    }
    if (!player.bgmi_uid.trim()) {
      errors.value[`players.${index}.bgmi_uid`] = "BGMI UID is required";
      valid = false;
    } else if (!/^\d{9,12}$/.test(player.bgmi_uid)) {
      errors.value[`players.${index}.bgmi_uid`] = "BGMI UID must be 9-12 numeric digits";
      valid = false;
    } else if (seenUids.has(player.bgmi_uid)) {
      errors.value[`players.${index}.bgmi_uid`] = "Duplicate BGMI UID";
      valid = false;
    }
    seenUids.add(player.bgmi_uid);
  });

  return valid;
}

async function submit() {
  if (!validateForm()) return;

  submitting.value = true;
  try {
    const squadData = {
      name: form.name.trim(),
      tag: form.tag.trim().toUpperCase(),
      logo_url: form.logo_url || null,
      players: form.players.map(p => ({
        ign: p.ign.trim(),
        bgmi_uid: p.bgmi_uid.trim(),
        role: p.role,
        is_sub: p.is_sub,
      })),
    };

    const { data } = await client.post("/squads", squadData);
    toast.success("Squad created successfully!");
    router.push(`/squads/${data.squad.id}`);
  } catch (e) {
    toast.error(e.friendlyMessage);
  } finally {
    submitting.value = false;
  }
}

loadPlayerInfo();
</script>

<style scoped>
.player-row {
  padding: 16px;
  margin-bottom: 16px;
}
.player-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
}
.players-list .field {
  margin-bottom: 10px;
}
.form-actions {
  display: flex;
  gap: 12px;
  flex-wrap: wrap;
}
</style>