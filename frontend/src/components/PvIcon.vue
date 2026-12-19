<template>
  <svg
    :width="size"
    :height="size"
    viewBox="0 0 24 24"
    fill="none"
    stroke="currentColor"
    stroke-width="1.65"
    stroke-linecap="round"
    stroke-linejoin="round"
    aria-hidden="true"
  >
    <path v-for="(d, i) in paths[name] || paths.layers" :key="i" :d="d" />
  </svg>
</template>
<script setup>
defineProps({ name: String, size: { type: [Number, String], default: 19 } });
const paths = {
  layers: ["m12 3 9 5-9 5-9-5Z", "m3 12 9 5 9-5", "m3 16 9 5 9-5"],
  upload: ["M12 16V3", "m7 8 5-5 5 5", "M4 15v5h16v-5"],
  check: ["m5 12 4 4L19 6"],
  chevron: ["m9 5 7 7-7 7"],
  down: ["m6 9 6 6 6-6"],
  arrow: ["M4 12h16", "m14 6 6 6-6 6"],
  close: ["m6 6 12 12", "M18 6 6 18"],
  plus: ["M12 5v14", "M5 12h14"],
  search: ["M20 20l-4-4", "M17 10a7 7 0 1 1-14 0 7 7 0 0 1 14 0"],
  map: ["m3 6 6-3 6 3 6-3v15l-6 3-6-3-6 3Z", "M9 3v15", "M15 6v15"],
  archive: ["M4 9h16v12H4Z", "M3 3h18v6H3Z", "M9 13h6"],
  settings: [
    "M12 8a4 4 0 1 0 0 8 4 4 0 0 0 0-8",
    "M12 2v3",
    "M12 19v3",
    "M2 12h3",
    "M19 12h3",
    "m5 5 2 2",
    "m17 17 2 2",
    "m5 19 2-2",
    "m17 7 2-2",
  ],
  sun: [
    "M12 7a5 5 0 1 0 0 10 5 5 0 0 0 0-10",
    "M12 2v2",
    "M12 20v2",
    "M2 12h2",
    "M20 12h2",
    "m4 4 2 2",
    "m18 18 2 2",
    "m4 20 2-2",
    "m18 6 2-2",
  ],
  bot: [
    "M7 6h10a4 4 0 0 1 4 4v8H3v-8a4 4 0 0 1 4-4Z",
    "M12 2v4",
    "M8 11v2",
    "M16 11v2",
    "M9 17h6",
  ],
  download: ["M12 3v12", "m7 10 5 5 5-5", "M4 17v4h16v-4"],
  refresh: [
    "M20 7V3l-3 3",
    "M4 17v4l3-3",
    "M20 7a8 8 0 0 0-14-2",
    "M4 17a8 8 0 0 0 14 2",
  ],
  info: ["M12 11v6", "M12 7h.01", "M22 12a10 10 0 1 1-20 0 10 10 0 0 1 20 0"],
  clock: ["M12 7v5l3 2", "M22 12a10 10 0 1 1-20 0 10 10 0 0 1 20 0"],
  file: ["M14 3H5v18h14V8Z", "M14 3v5h5", "M8 12h8", "M8 16h6"],
  grid: ["M3 3h7v7H3Z", "M14 3h7v7h-7Z", "M3 14h7v7H3Z", "M14 14h7v7h-7Z"],
  logout: ["M10 4H4v16h6", "M10 12h11", "m16 7 5 5-5 5"],
  shield: ["m12 3 8 3v6c0 5-8 9-8 9s-8-4-8-9V6Z", "m8 12 3 3 5-6"],
};
</script>
