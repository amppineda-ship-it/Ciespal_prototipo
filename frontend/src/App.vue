<template>
  <div class="app-container min-h-screen pb-12">
    <!-- Navbar Header -->
    <header class="navbar glass-panel sticky top-0 z-50 mb-6 rounded-none border-x-0 border-t-0 px-6 py-4">
      <div class="max-w-7xl mx-auto flex flex-col sm:flex-row justify-between items-center gap-4">
        <div class="brand flex items-center gap-3">
          <div class="logo-box bg-gradient-to-tr from-cyan-500 to-blue-600 p-2.5 rounded-xl shadow-lg">
            <BookMarked :size="26" class="text-white" />
          </div>
          <div>
            <h1 class="text-xl font-black tracking-tight text-white font-heading">
              Mediateca <span class="text-cyan-400">CIESPAL</span>
            </h1>
            <p class="text-xs text-gray-400 font-medium">Digitalizador MARC21 / ISBD para Koha</p>
          </div>
        </div>

        <!-- Navigation Tabs -->
        <nav class="nav-links flex items-center gap-2 bg-black/40 p-1.5 rounded-xl border border-gray-800">
          <button 
            @click="activeTab = 'scanner'" 
            :class="['nav-btn', activeTab === 'scanner' ? 'active' : '']"
          >
            <Camera :size="16" /> Escáner
          </button>
          <button 
            @click="activeTab = 'records'" 
            :class="['nav-btn', activeTab === 'records' ? 'active' : '']"
          >
            <Library :size="16" /> Registros ({{ recordStore.records.length }})
          </button>
          <button 
            @click="showApiSettings = !showApiSettings" 
            class="nav-btn text-gray-400 hover:text-cyan-300"
            title="Configurar Servidor Backend"
          >
            <Settings :size="16" />
          </button>
        </nav>
      </div>
    </header>

    <!-- Backend Server Connection Modal / Bar -->
    <div v-if="showApiSettings" class="max-w-7xl mx-auto px-6 mb-6">
      <div class="glass-panel p-4 flex flex-col sm:flex-row items-center gap-3">
        <Wifi :size="20" class="text-cyan-400 flex-shrink-0" />
        <span class="text-xs text-gray-300 whitespace-nowrap">URL Backend:</span>
        <input 
          v-model="tempApiUrl" 
          type="text" 
          class="form-control text-xs font-mono py-1.5" 
          placeholder="http://192.168.1.50:8000" 
        />
        <button @click="saveServerUrl" class="btn-primary text-xs py-1.5 px-4 whitespace-nowrap">
          Guardar Servidor
        </button>
      </div>
    </div>

    <!-- Main Content Area -->
    <main class="max-w-7xl mx-auto px-6">
      
      <!-- OCR Loading Scanning Overlay -->
      <div v-if="recordStore.isScanning" class="glass-panel p-12 text-center my-8">
        <div class="spinner-box mx-auto mb-4">
          <Loader2 :size="48" class="animate-spin text-cyan-400" />
        </div>
        <h3 class="text-xl font-bold text-cyan-300">Extrayendo Metadatos Bibliográficos...</h3>
        <p class="text-sm text-gray-400 mt-2">{{ recordStore.scanProgressText }}</p>
        <p class="text-xs text-gray-500 mt-4">Ejecutando Tesseract OCR & NLP Regex Parser para normas MARC21/ISBD...</p>
      </div>

      <!-- Human-in-the-loop MARC Editor -->
      <div v-else-if="selectedRecord">
        <MarcEditor 
          :record="selectedRecord" 
          @saved="onRecordSaved" 
          @close="selectedRecord = null" 
        />
      </div>

      <!-- Scanner View -->
      <div v-else-if="activeTab === 'scanner'">
        <CameraScanner @scanned="onDocumentScanned" />
      </div>

      <!-- Catalog Records View -->
      <div v-else-if="activeTab === 'records'">
        <RecordList @select-record="onSelectRecord" />
      </div>

    </main>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { BookMarked, Camera, Library, Settings, Wifi, Loader2 } from 'lucide-vue-next'
import CameraScanner from './components/CameraScanner.vue'
import MarcEditor from './components/MarcEditor.vue'
import RecordList from './components/RecordList.vue'
import { useRecordStore, MARC21Record } from './stores/recordStore'

const recordStore = useRecordStore()
const activeTab = ref<'scanner' | 'records'>('scanner')
const selectedRecord = ref<MARC21Record | null>(null)
const showApiSettings = ref(false)
const tempApiUrl = ref(recordStore.apiBaseUrl)

const saveServerUrl = () => {
  recordStore.setApiUrl(tempApiUrl.value)
  showApiSettings.value = false
  recordStore.fetchRecords()
}

const onDocumentScanned = (record: MARC21Record) => {
  selectedRecord.value = record
}

const onSelectRecord = (record: MARC21Record) => {
  selectedRecord.value = record
}

const onRecordSaved = () => {
  selectedRecord.value = null
  activeTab.value = 'records'
}
</script>

<style scoped>
.nav-btn {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 8px 16px;
  border-radius: 8px;
  font-size: 0.85rem;
  font-weight: 600;
  color: var(--text-muted);
  border: none;
  background: transparent;
  cursor: pointer;
  transition: all 0.2s ease;
}

.nav-btn.active {
  background: var(--primary-gradient);
  color: #fff;
  box-shadow: 0 2px 10px rgba(2, 132, 199, 0.4);
}
</style>
