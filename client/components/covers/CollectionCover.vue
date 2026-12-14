<template>
  <div class="relative rounded-xs overflow-hidden bg-primary" :style="{ width: width + 'px', height: height + 'px' }">
    <div v-if="covers.length" class="grid h-full gap-px" :style="gridStyle" aria-hidden="true">
      <img v-for="book in covers" :key="book.id" :src="coverUrl(book)" alt="" loading="lazy" class="w-full h-full min-h-0 object-cover" @error="usePlaceholder" />
    </div>
    <div v-else class="flex h-full items-center justify-center p-2 text-sm text-white/60">Empty Collection</div>
  </div>
</template>

<script>
export default {
  props: {
    bookItems: {
      type: Array,
      default: () => []
    },
    width: Number,
    height: Number,
    bookCoverAspectRatio: Number,
    coverCount: {
      type: Number,
      default: 4
    }
  },
  computed: {
    covers() {
      return (this.bookItems || []).slice(0, this.coverCount)
    },
    columns() {
      return Math.min(this.coverCount > 4 ? 4 : 2, this.covers.length || 1)
    },
    gridStyle() {
      return {
        gridTemplateColumns: `repeat(${this.columns}, minmax(0, 1fr))`,
        gridTemplateRows: `repeat(${Math.ceil(this.covers.length / this.columns)}, minmax(0, 1fr))`
      }
    }
  },
  methods: {
    coverUrl(book) {
      const store = this.$store || this.$nuxt.$store
      return store.getters['globals/getLibraryItemCoverSrc'](book)
    },
    usePlaceholder(event) {
      const store = this.$store || this.$nuxt.$store
      const placeholder = store.getters['globals/getPlaceholderCoverSrc']
      if (event.target.getAttribute('src') !== placeholder) event.target.src = placeholder
    }
  }
}
</script>
