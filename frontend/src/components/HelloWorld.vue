<script setup>
defineProps({
  msg: {
    type: String,
    required: true,
  },
})
</script>

<template>
  <main>
    <img src="/vite.svg" class="logo" alt="Vite logo" />
    <img src="/src/assets/vue.svg" class="logo vue" alt="Vue logo" />
    <h1>{{ msg }}</h1>

    <p>
      Edit
      <code>src/components/HelloWorld.vue</code>
      to test hot module replacement.
    </p>
  </main>
</template>

<style scoped>
main {
  min-height: 100vh;
  display: grid;
  place-content: center;
  gap: 1.5rem;
  text-align: center;
  font-family: Inter, system-ui, Avenir, Helvetica, Arial, sans-serif;
}

.logo {
  height: 6em;
  padding: 1.5em;
  will-change: filter;
  transition: filter 300ms;
}

.logo:hover {
  filter: drop-shadow(0 0 2em #646cffaa);
}

.logo.vue:hover {
  filter: drop-shadow(0 0 2em #42b883aa);
}
</style>
