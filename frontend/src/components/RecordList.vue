<template>
  <div class="record-list glass-panel p-6">
    <div class="header-section flex flex-col md:flex-row justify-between items-start md:items-center gap-4 mb-6">
      <div>
        <h2 class="text-xl font-bold flex items-center gap-2">
          <BookOpen :size="24" class="text-cyan-400" /> Acervo Digitalizado CIESPAL
        </h2>
        <p class="text-sm text-gray-400">Listado de documentos escaneados y estructurados bajo la norma MARC21.</p>
      </div>

      <div class="flex flex-wrap items-center gap-3 w-full md:w-auto">
        <button @click="recordStore.exportKohaCSV" class="btn-primary flex-1 md:flex-none">
          <Download :size="18" /> Generar Lote Exportación CSV (Koha)
        </button>
        <button @click="recordStore.fetchRecords" class="btn-secondary">
          <RefreshCw :size="18" />
        </button>
      </div>
    </div>

    <!-- Search / Filter -->
    <div class="mb-4">
      <input v-model="searchQuery" type="text" class="form-control" placeholder="Buscar por título, autor, ISBN o palabras clave..." />
    </div>

    <!-- Empty State -->
    <div v-if="filteredRecords.length === 0" class="text-center py-12 text-gray-400">
      <FileText :size="48" class="mx-auto mb-3 opacity-40" />
      <p class="text-lg">No hay registros digitalizados aún.</p>
      <p class="text-xs">Utiliza el escáner de cámara para procesar tu primer documento físico.</p>
    </div>

    <!-- Records Table / Grid -->
    <div v-else class="space-y-3">
      <div 
        v-for="rec in filteredRecords" 
        :key="rec.id"
        class="record-item p-4 rounded-xl border border-gray-800 bg-black/20 hover:border-cyan-500/50 transition flex flex-col md:flex-row justify-between items-start md:items-center gap-4"
      >
        <div class="flex-1">
          <div class="flex items-center gap-2 mb-1">
            <span class="tag-marc">245a</span>
            <span class="font-bold text-md text-white">{{ rec.marc_245a_title || 'Sin Título' }}</span>
            <span v-if="rec.is_verified" class="text-emerald-400 text-xs flex items-center gap-1 font-semibold ml-2">
              <CheckCircle :size="12" /> Validado
            </span>
          </div>

          <div class="text-xs text-gray-400 flex flex-wrap gap-x-4 gap-y-1 mt-1">
            <span><strong class="text-gray-300">Autor (100a):</strong> {{ rec.marc_100a_author_main || 'N/D' }}</span>
            <span><strong class="text-gray-300">ISBN (020a):</strong> {{ rec.marc_020a_isbn || 'N/D' }}</span>
            <span><strong class="text-gray-300">Año (264c):</strong> {{ rec.marc_264c_year || 'N/D' }}</span>
            <span><strong class="text-gray-300">Editorial (264b):</strong> {{ rec.marc_264b_publisher || 'N/D' }}</span>
          </div>
        </div>

        <div class="flex items-center gap-2">
          <button @click="$emit('select-record', rec)" class="btn-secondary text-xs">
            <Edit :size="14" /> Revisar / Editar
          </button>
        </div>
      </div>
    </div>

  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { BookOpen, Download, RefreshCw, FileText, CheckCircle, Edit } from 'lucide-vue-next'
import { useRecordStore, MARC21Record } from '../stores/recordStore'

defineEmits(['select-record'])

const recordStore = useRecordStore()
const searchQuery = ref('')

onMounted(() => {
  recordStore.fetchRecords()
})

const filteredRecords = computed(() => {
  if (!searchQuery.value.trim()) return recordStore.records
  const q = searchQuery.value.toLowerCase()
  return recordStore.records.filter((r: MARC21Record) => 
    r.marc_245a_title.toLowerCase().includes(q) ||
    r.marc_100a_author_main.toLowerCase().includes(q) ||
    r.marc_020a_isbn.toLowerCase().includes(q) ||
    r.marc_650a_keywords.toLowerCase().includes(q)
  )
})
</script>

<style scoped>
.record-item:hover {
  background: rgba(6, 182, 212, 0.04);
}
</style>
