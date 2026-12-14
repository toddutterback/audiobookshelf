<template>
  <div class="w-full bg-primary/40">
    <div class="flex flex-wrap items-center gap-x-3 gap-y-2 px-4 md:px-6 py-3 bg-primary">
      <p class="font-semibold">{{ $strings.HeaderCollectionItems }}</p>

      <button type="button" class="inline-flex items-center gap-1 rounded-full px-2 py-1 text-sm tabular-nums hover:bg-white/20 focus-visible:outline-2 focus-visible:outline-offset-2" :class="unreadOnly ? 'bg-success/25' : 'bg-white/10'" :aria-pressed="unreadOnly" :title="unreadOnly ? 'Show all books' : 'Show unfinished books only'" @click="unreadOnly = !unreadOnly">
        <span class="material-symbols text-base leading-none" aria-hidden="true">filter_list</span>
        <span aria-live="polite">{{ unreadBooks.length }}/{{ books.length }} unread</span>
      </button>
      <div class="grow" />
      <p v-if="totalDuration" class="text-sm text-gray-200">{{ totalDurationPretty }}</p>
      <div class="flex gap-1" role="group" aria-label="Collection view">
        <button v-for="option in ['Grid', 'List']" :key="option" type="button" :aria-pressed="view === option" class="rounded-sm px-3 py-1 text-sm hover:bg-white/15" :class="view === option ? 'bg-white/15' : 'text-gray-300'" @click="setView(option)">{{ option }}</button>
      </div>
    </div>
    <p v-if="unreadOnly && !visibleBooks.length" class="p-4 text-sm text-gray-300">No unfinished books in this collection.</p>
    <div v-else-if="view === 'Grid'" class="collection-grid p-4">
      <tables-collection-book-table-row v-for="book in visibleBooks" :key="book.id" grid :book="book" :collection-id="collectionId" :book-cover-aspect-ratio="bookCoverAspectRatio" @edit="editBook" />
    </div>
    <div v-else-if="unreadOnly" class="list-group">
      <tables-collection-book-table-row v-for="book in visibleBooks" :key="book.id" :book="book" :collection-id="collectionId" :book-cover-aspect-ratio="bookCoverAspectRatio" hide-drag-handle class="item" @edit="editBook" />
    </div>
    <draggable v-else v-model="booksCopy" v-bind="dragOptions" class="list-group" handle=".drag-handle" draggable=".item" tag="div" @start="drag = true" @end="drag = false" @update="draggableUpdate">
      <transition-group type="transition" :name="!drag ? 'collection-book' : null">
        <template v-for="book in booksCopy">
          <tables-collection-book-table-row :key="book.id" :is-dragging="drag" :book="book" :collection-id="collectionId" :book-cover-aspect-ratio="bookCoverAspectRatio" class="item" :class="drag ? '' : 'collection-book-item'" @edit="editBook" />
        </template>
      </transition-group>
    </draggable>
  </div>
</template>

<script>
import draggable from 'vuedraggable'

export default {
  components: {
    draggable
  },
  props: {
    collectionId: String,
    books: {
      type: Array,
      default: () => []
    }
  },
  data() {
    return {
      drag: false,
      dragOptions: {
        animation: 200,
        group: 'description',
        ghostClass: 'ghost'
      },
      booksCopy: [],
      view: 'Grid',
      unreadOnly: false
    }
  },
  watch: {
    books: {
      handler(newVal) {
        this.init()
      }
    }
  },
  computed: {
    unreadBooks() {
      const progress = this.$store.getters['user/getUserMediaProgress']
      return this.booksCopy.filter((book) => !progress(book.id)?.isFinished)
    },
    visibleBooks() {
      return this.unreadOnly ? this.unreadBooks : this.booksCopy
    },
    bookCoverAspectRatio() {
      return this.$store.getters['libraries/getBookCoverAspectRatio']
    },
    totalDuration() {
      var _total = 0
      this.visibleBooks.forEach((book) => {
        _total += book.media.duration
      })
      return _total
    },
    totalDurationPretty() {
      return this.$elapsedPrettyExtended(this.totalDuration)
    }
  },
  methods: {
    setView(view) {
      this.view = view
      localStorage.setItem('abs.collection.view', view)
    },
    draggableUpdate() {
      var collectionUpdate = {
        books: this.booksCopy.map((b) => b.id)
      }
      this.$axios
        .$patch(`/api/collections/${this.collectionId}`, collectionUpdate)
        .then((collection) => {
          console.log('Collection updated', collection)
        })
        .catch((error) => {
          console.error('Failed to update collection', error)
          this.$toast.error(this.$strings.ToastFailedToUpdate)
        })
    },
    editBook(book) {
      var bookIds = this.books.map((b) => b.id)
      this.$store.commit('setBookshelfBookIds', bookIds)
      this.$store.commit('showEditModal', book)
    },
    init() {
      this.booksCopy = this.books.map((b) => ({ ...b }))
    }
  },
  mounted() {
    if (localStorage.getItem('abs.collection.view') === 'List') this.view = 'List'
    this.init()
  }
}
</script>

<style>
.collection-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(min(100%, 145px), 1fr));
  gap: 1rem;
}

.collection-book-item {
  transition: all 0.4s ease;
}

.collection-book-enter-from,
.collection-book-leave-to {
  opacity: 0;
  transform: translateX(30px);
}

.collection-book-leave-active {
  position: absolute;
}
</style>
