import { defineStore } from "pinia";
import client from "../api/client";

export const usePlayerStore = defineStore("player", {
  state: () => ({
    token: localStorage.getItem("player_token") || null,
    player: JSON.parse(localStorage.getItem("player_data") || "null"),
    squads: [],
    bookings: [],
  }),

  getters: {
    isLoggedIn: (state) => !!state.token,
  },

  actions: {
    async login({ email, password }) {
      const { data } = await client.post("/auth/login", { email, password });
      this.token = data.access_token;
      this.player = data.user;
      localStorage.setItem("player_token", data.access_token);
      localStorage.setItem("player_data", JSON.stringify(data.user));
      return data;
    },

    async register({ username, email, password, role }) {
      const { data } = await client.post("/auth/register", { username, email, password, role });
      this.token = data.access_token;
      this.player = data.user;
      localStorage.setItem("player_token", data.access_token);
      localStorage.setItem("player_data", JSON.stringify(data.user));
      return data;
    },

    async fetchMe() {
      const { data } = await client.get("/auth/me");
      this.player = data;
      localStorage.setItem("player_data", JSON.stringify(data));
      return data;
    },

    async fetchSquads() {
      const { data } = await client.get("/squads/my");
      this.squads = data.squad ? [data.squad] : [];
      return this.squads;
    },

    async createSquad(squadData) {
      const { data } = await client.post("/squads", squadData);
      this.squads = data.squad ? [data.squad] : [];
      return data;
    },

    async fetchBookings() {
      const { data } = await client.get("/slots/my");
      this.bookings = data;
      return data;
    },

    async bookSlot(tournamentId) {
      if (!this.squads.length) throw new Error("No squad available");
      const squadId = this.squads[0].id;
      const { data } = await client.post("/slots/book", { tournament_id: tournamentId, squad_id: squadId });
      await this.fetchBookings();
      return data;
    },

    async cancelBooking(bookingId) {
      await client.delete(`/slots/${bookingId}`);
      await this.fetchBookings();
    },

    async getLobby(tournamentId) {
      const { data } = await client.get(`/tournaments/${tournamentId}/lobby`);
      return data;
    },

    async submitResult(resultData) {
      const { data } = await client.post("/standings/submit", resultData);
      return data;
    },

    async getStandings(tournamentId) {
      const { data } = await client.get(`/standings/${tournamentId}`);
      return data;
    },

    logout() {
      this.token = null;
      this.player = null;
      this.squads = [];
      this.bookings = [];
      localStorage.removeItem("player_token");
      localStorage.removeItem("player_data");
    },
  },
});