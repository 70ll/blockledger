<script setup lang="ts">
defineProps<{ title: string; leftNote: string; rightNote: string }>()
</script>

<template>
  <section class="book-page" :aria-label="title">
    <div class="book-page__left">
      <h1>{{ title }}</h1>
      <slot name="left"><div class="book-page__placeholder" aria-label="左页内容占位">{{ leftNote }}</div></slot>
    </div>
    <div class="book-page__right">
      <slot name="right"><div class="book-page__placeholder" aria-label="右页内容占位">{{ rightNote }}</div></slot>
    </div>
  </section>
</template>
