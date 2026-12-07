<template>
  <span class="badge" :class="badgeClass">{{ label }}</span>
</template>

<script setup>
import { computed } from "vue";

const props = defineProps({ status: { type: String, required: true } });

const label = computed(() => {
  const labels = {
    // Scrim lifecycle
    'DRAFT': 'Draft',
    'OPEN_REGISTRATION': 'Open Registration',
    'LOCKED': 'Locked',
    'LIVE_MATCH': 'Live Match',
    'PENDING_AUDIT': 'Pending Audit',
    'COMPLETED': 'Completed',
    // Legacy
    'upcoming': 'Upcoming',
    'ongoing': 'Ongoing',
    'completed': 'Completed',
    'scheduled': 'Scheduled',
    'live': 'Live',
  };
  return labels[props.status] || props.status.charAt(0).toUpperCase() + props.status.slice(1).toLowerCase().replace(/_/g, ' ');
});

const badgeClass = computed(() => {
  const classes = {
    // Scrim lifecycle
    'DRAFT': 'badge-default',
    'OPEN_REGISTRATION': 'badge-info',
    'LOCKED': 'badge-warning',
    'LIVE_MATCH': 'badge-success',
    'PENDING_AUDIT': 'badge-warning',
    'COMPLETED': 'badge-default',
    // Legacy
    'upcoming': 'badge-info',
    'ongoing': 'badge-success',
    'completed': 'badge-default',
    'scheduled': 'badge-info',
    'live': 'badge-success',
  };
  return classes[props.status] || 'badge-default';
});
</script>

<style scoped>
/* Badge styles are in global CSS */
</style>