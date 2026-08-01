<template>
  <div v-if="record" class="marc-editor glass-panel p-6">
    <div class="header-bar flex justify-between items-center pb-4 mb-6 border-b border-gray-700">
      <div>
        <div class="flex items-center gap-2">
          <span class="tag-marc">ID: {{ record.id }}</span>
          <span v-if="record.is_verified" class="badge-verified">
            <CheckCircle :size="14" /> Validado (Human-in-the-loop)
          </span>
          <span v-else class="badge-pending">
            <AlertCircle :size="14" /> Pendiente de revisión
          </span>
        </div>
        <h2 class="text-xl font-bold mt-2">Revisión y Edición Bibliográfica MARC21</h2>
      </div>

      <div class="flex gap-2">
        <button @click="saveChanges" class="btn-primary">
          <Save :size="18" /> Guardar Cambios
        </button>
        <button @click="$emit('close')" class="btn-secondary">
          <X :size="18" /> Cerrar
        </button>
      </div>
    </div>

    <!-- Main Editor Grid -->
    <div class="grid grid-cols-1 lg:grid-cols-3 gap-6">
      
      <!-- Metadata Form Columns (2 cols) -->
      <div class="lg:col-span-2 grid grid-cols-1 md:grid-cols-2 gap-4">
        
        <!-- ISBN / ISSN (020a) -->
        <div class="form-group">
          <label><span class="tag-marc">020 $a / 022 $a</span> Identificador Estándar (ISBN / ISSN / DOI)</label>
          <input v-model="form.marc_020a_isbn" type="text" class="form-control" placeholder="Ej. 978-9978-55-194-4" />
        </div>

        <!-- Year (264c) -->
        <div class="form-group">
          <label><span class="tag-marc">264 $c</span> Año de Publicación</label>
          <input v-model="form.marc_264c_year" type="text" class="form-control" placeholder="Ej. 2021" />
        </div>

        <!-- Main Title (245a) -->
        <div class="form-group md:col-span-2">
          <label><span class="tag-marc">245 $a</span> Título Principal *</label>
          <input v-model="form.marc_245a_title" type="text" class="form-control font-semibold text-cyan-300" placeholder="Título exacto del documento" />
        </div>

        <!-- Subtitle (245b) -->
        <div class="form-group md:col-span-2">
          <label><span class="tag-marc">245 $b</span> Subtítulo</label>
          <input v-model="form.marc_245b_subtitle" type="text" class="form-control" placeholder="Información secundaria o subtítulo" />
        </div>

        <!-- Main Author (100a) -->
        <div class="form-group">
          <label><span class="tag-marc">100 $a</span> Autor Principal (Apellidos, Nombres)</label>
          <input v-model="form.marc_100a_author_main" type="text" class="form-control" placeholder="Ej. Beltrán, Luis Ramiro" />
        </div>

        <!-- Secondary Authors (700a) -->
        <div class="form-group">
          <label><span class="tag-marc">700 $a</span> Autores Secundarios / Coautores</label>
          <input v-model="form.marc_700a_authors_sec" type="text" class="form-control" placeholder="Ej. Kaplún, Mario; Pasquali, Antonio" />
        </div>

        <!-- Place (264a) -->
        <div class="form-group">
          <label><span class="tag-marc">264 $a</span> Lugar de Publicación</label>
          <input v-model="form.marc_264a_place" type="text" class="form-control" placeholder="Ej. Quito, Ecuador" />
        </div>

        <!-- Publisher (264b) -->
        <div class="form-group">
          <label><span class="tag-marc">264 $b</span> Editorial / Entidad Responsable</label>
          <input v-model="form.marc_264b_publisher" type="text" class="form-control" placeholder="Ej. Ediciones CIESPAL" />
        </div>

        <!-- Extent / Pages (300a) -->
        <div class="form-group">
          <label><span class="tag-marc">300 $a</span> Extensión Física (Número de Páginas)</label>
          <input v-model="form.marc_300a_pages" type="text" class="form-control" placeholder="Ej. 284 p. : il. ; 24 cm" />
        </div>

        <!-- Keywords (650a) -->
        <div class="form-group">
          <label><span class="tag-marc">650 $a</span> Palabras Clave / Materias</label>
          <input v-model="form.marc_650a_keywords" type="text" class="form-control" placeholder="Ej. Comunicación Popular; Periodismo" />
        </div>

        <!-- Abstract / Summary (520a) -->
        <div class="form-group md:col-span-2">
          <label><span class="tag-marc">520 $a</span> Resumen (Abstract)</label>
          <textarea v-model="form.marc_520a_abstract" rows="4" class="form-control" placeholder="Síntesis del contenido del documento escaneado..."></textarea>
        </div>

        <!-- Document Link (856u) -->
        <div class="form-group md:col-span-2">
          <label><span class="tag-marc">856 $u</span> Enlace al Archivo PDF / Imagen Digitalizada</label>
          <input v-model="form.marc_856u_url" type="text" class="form-control text-xs font-mono text-gray-400" />
        </div>

      </div>

      <!-- Side Column: Raw OCR Text Verification View -->
      <div class="ocr-preview-column glass-panel p-4 bg-black/40">
        <h3 class="text-md font-bold mb-2 flex items-center gap-2">
          <FileText :size="18" class="text-cyan-400" /> Texto Bruto OCR (Tesseract)
        </h3>
        <p class="text-xs text-gray-400 mb-3">Utiliza este panel para contrastar y corregir posibles errores de reconocimiento óptico.</p>

        <div class="ocr-text-box bg-slate-950 p-3 rounded-lg border border-gray-800 text-xs font-mono text-gray-300 max-h-[480px] overflow-y-auto whitespace-pre-wrap">
          {{ record.raw_ocr_text || 'No hay texto bruto disponible' }}
        </div>
      </div>

    </div>
  </div>
</template>

<script setup lang="ts">
import { reactive, watch } from 'vue'
import { Save, X, CheckCircle, AlertCircle, FileText } from 'lucide-vue-next'
import { useRecordStore, MARC21Record } from '../stores/recordStore'

const props = defineProps<{
  record: MARC21Record | null
}>()

const emit = defineEmits(['saved', 'close'])
const recordStore = useRecordStore()

const form = reactive<Partial<MARC21Record>>({})

watch(() => props.record, (newRec) => {
  if (newRec) {
    Object.assign(form, newRec)
  }
}, { immediate: true })

const saveChanges = async () => {
  if (!props.record) return
  form.is_verified = true
  const updated = await recordStore.updateRecord(props.record.id, form)
  alert('Registro MARC21 validado y actualizado con éxito.')
  emit('saved', updated)
}
</script>

<style scoped>
.badge-verified {
  background: rgba(16, 185, 129, 0.15);
  color: #10b981;
  font-size: 0.75rem;
  font-weight: 600;
  padding: 2px 8px;
  border-radius: 12px;
  display: inline-flex;
  align-items: center;
  gap: 4px;
}

.badge-pending {
  background: rgba(245, 158, 11, 0.15);
  color: #f59e0b;
  font-size: 0.75rem;
  font-weight: 600;
  padding: 2px 8px;
  border-radius: 12px;
  display: inline-flex;
  align-items: center;
  gap: 4px;
}
</style>
