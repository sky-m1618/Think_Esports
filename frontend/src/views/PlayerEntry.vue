<template>
  <div class="container entry-page">
    <div class="card entry-card">
      <h2>{{ heading }}</h2>
      <p v-if="mode === 'login'">Sign in to your account.</p>
      <p v-else>Create your account to start competing.</p>

      <!-- Login Form -->
      <form v-if="mode === 'login'" @submit.prevent="submitLogin">
        <div class="field" :class="{ 'has-error': errors.email }">
          <label>Email</label>
          <input v-model="form.email" type="email" placeholder="you@example.com" required autocomplete="email" />
          <p v-if="errors.email" class="error-text">{{ errors.email }}</p>
        </div>

        <div class="field" :class="{ 'has-error': errors.password }">
          <label>Password</label>
          <input v-model="form.password" type="password" placeholder="Enter password" required autocomplete="current-password" />
          <p v-if="errors.password" class="error-text">{{ errors.password }}</p>
        </div>

        <button class="btn btn-primary btn-block" :disabled="loading">
          <span v-if="loading" class="spinner"></span>
          <span v-else>Sign In</span>
        </button>

        <button type="button" class="btn btn-outline btn-block" style="margin-top: 10px" @click="switchToRegister">
          Create account
        </button>
      </form>

      <!-- Register Form -->
      <form v-else @submit.prevent="submitRegister">
        <div class="field" :class="{ 'has-error': errors.username }">
          <label>Username</label>
          <input v-model="form.username" type="text" placeholder="Choose a username" maxlength="30" required autocomplete="username" />
          <p class="hint">3-30 characters, used for display</p>
          <p v-if="errors.username" class="error-text">{{ errors.username }}</p>
        </div>

        <div class="field" :class="{ 'has-error': errors.email }">
          <label>Email</label>
          <input v-model="form.email" type="email" placeholder="you@example.com" required autocomplete="email" />
          <p v-if="errors.email" class="error-text">{{ errors.email }}</p>
        </div>

        <div class="field" :class="{ 'has-error': errors.password }">
          <label>Password</label>
          <input v-model="form.password" type="password" placeholder="Create password" required minlength="8" autocomplete="new-password" />
          <p class="hint">Minimum 8 characters</p>
          <p v-if="errors.password" class="error-text">{{ errors.password }}</p>
        </div>

        <div class="field" :class="{ 'has-error': errors.confirmPassword }">
          <label>Confirm Password</label>
          <input v-model="form.confirmPassword" type="password" placeholder="Confirm password" required autocomplete="new-password" />
          <p v-if="errors.confirmPassword" class="error-text">{{ errors.confirmPassword }}</p>
        </div>

        <button class="btn btn-primary btn-block" :disabled="loading">
          <span v-if="loading" class="spinner"></span>
          <span v-else>Create Account</span>
        </button>

        <button type="button" class="btn btn-outline btn-block" style="margin-top: 10px" @click="switchToLogin">
          Already have an account? Sign in
        </button>
      </form>
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from "vue";
import { useRouter, useRoute } from "vue-router";
import { usePlayerStore } from "../store/player";
import { useToastStore } from "../store/toast";

const router = useRouter();
const route = useRoute();
const playerStore = usePlayerStore();
const toast = useToastStore();

const mode = ref("login"); // "login" | "register"
const loading = ref(false);
const errors = ref({});

const form = ref({
  username: "",
  email: "",
  password: "",
  confirmPassword: "",
});

const heading = computed(() => (mode.value === "login" ? "Welcome Back" : "Create Account"));

function switchToRegister() {
  mode.value = "register";
  errors.value = {};
}

function switchToLogin() {
  mode.value = "login";
  errors.value = {};
}

function validateLogin() {
  errors.value = {};
  let valid = true;

  if (!form.value.email.trim()) {
    errors.value.email = "Email is required";
    valid = false;
  } else if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(form.value.email)) {
    errors.value.email = "Enter a valid email address";
    valid = false;
  }

  if (!form.value.password) {
    errors.value.password = "Password is required";
    valid = false;
  }

  return valid;
}

function validateRegister() {
  errors.value = {};
  let valid = true;

  if (!form.value.username.trim()) {
    errors.value.username = "Username is required";
    valid = false;
  } else if (form.value.username.length < 3 || form.value.username.length > 30) {
    errors.value.username = "Username must be 3-30 characters";
    valid = false;
  }

  if (!form.value.email.trim()) {
    errors.value.email = "Email is required";
    valid = false;
  } else if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(form.value.email)) {
    errors.value.email = "Enter a valid email address";
    valid = false;
  }

  if (!form.value.password) {
    errors.value.password = "Password is required";
    valid = false;
  } else if (form.value.password.length < 8) {
    errors.value.password = "Password must be at least 8 characters";
    valid = false;
  }

  if (form.value.password !== form.value.confirmPassword) {
    errors.value.confirmPassword = "Passwords do not match";
    valid = false;
  }

  return valid;
}

async function submitLogin() {
  if (!validateLogin()) return;

  loading.value = true;
  try {
    await playerStore.login({ email: form.value.email, password: form.value.password });
    toast.success(`Welcome back, ${playerStore.player.username}!`);
    router.push(route.query.redirect || "/dashboard");
  } catch (e) {
    errors.value.password = "Invalid email or password";
    toast.error(e.friendlyMessage);
  } finally {
    loading.value = false;
  }
}

async function submitRegister() {
  if (!validateRegister()) return;

  loading.value = true;
  try {
    await playerStore.register({
      username: form.value.username.trim(),
      email: form.value.email.trim().toLowerCase(),
      password: form.value.password,
      role: "player",
    });
    toast.success(`Welcome, ${playerStore.player.username}!`);
    router.push(route.query.redirect || "/dashboard");
  } catch (e) {
    if (e.friendlyMessage?.includes("email")) {
      errors.value.email = e.friendlyMessage;
    } else if (e.friendlyMessage?.includes("username")) {
      errors.value.username = e.friendlyMessage;
    } else {
      toast.error(e.friendlyMessage);
    }
  } finally {
    loading.value = false;
  }
}
</script>

<style scoped>
.entry-page {
  display: flex;
  justify-content: center;
  padding: 60px 20px;
}
.entry-card {
  max-width: 440px;
  width: 100%;
}
</style>