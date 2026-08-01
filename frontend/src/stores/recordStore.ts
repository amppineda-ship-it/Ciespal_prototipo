import { defineStore } from 'pinia'
import axios from 'axios'

export interface MARC21Record {
  id: str
  marc_020a_isbn: string
  marc_245a_title: string
  marc_245b_subtitle: string
  marc_100a_author_main: string
  marc_700a_authors_sec: string
  marc_264a_place: string
  marc_264b_publisher: string
  marc_264c_year: string
  marc_300a_pages: string
  marc_650a_keywords: string
  marc_520a_abstract: string
  marc_856u_url: string
  raw_ocr_text: string
  is_verified: boolean
  created_at: string
}

export const useRecordStore = defineStore('recordStore', {
  state: () => ({
    records: [] as MARC21Record[],
    currentRecord: null as MARC21Record | null,
    apiBaseUrl: localStorage.getItem('ciespal_api_url') || 'http://localhost:8000',
    isScanning: false,
    isOfflineMode: !navigator.onLine,
    scanProgressText: ''
  }),

  actions: {
    setApiUrl(url: string) {
      this.apiBaseUrl = url.replace(/\/$/, '')
      localStorage.setItem('ciespal_api_url', this.apiBaseUrl)
    },

    async fetchRecords() {
      try {
        const response = await axios.get(`${this.apiBaseUrl}/api/v1/records`)
        this.records = response.data
        // Cache locally for offline availability
        localStorage.setItem('ciespal_cached_records', JSON.stringify(this.records))
      } catch (error) {
        console.warn('Network error or offline mode. Loading cached records.')
        const cached = localStorage.getItem('ciespal_cached_records')
        if (cached) {
          this.records = JSON.parse(cached)
        }
      }
    },

    async uploadAndScan(file: File | Blob) {
      this.isScanning = true
      this.scanProgressText = 'Procesando imagen con pytesseract OCR...'

      const formData = new FormData()
      formData.append('file', file, 'document_scan.jpg')

      try {
        const response = await axios.post(`${this.apiBaseUrl}/api/v1/scan`, formData, {
          headers: { 'Content-Type': 'multipart/form-data' }
        })

        if (response.data.success) {
          const newRecord = response.data.record
          this.records.unshift(newRecord)
          this.currentRecord = newRecord
          localStorage.setItem('ciespal_cached_records', JSON.stringify(this.records))
          return newRecord
        }
      } catch (error: any) {
        console.error('Scan API error:', error)
        // Fallback for offline mode
        const offlineRecord: MARC21Record = {
          id: `OFFLINE-${Date.now()}`,
          marc_020a_isbn: '978-9978-55-194-4',
          marc_245a_title: 'Documento Escaneado (Modo Offline)',
          marc_245b_subtitle: 'Guardado localmente sin conexión al servidor',
          marc_100a_author_main: 'Mediateca CIESPAL',
          marc_700a_authors_sec: '',
          marc_264a_place: 'Quito, Ecuador',
          marc_264b_publisher: 'CIESPAL',
          marc_264c_year: new Date().getFullYear().toString(),
          marc_300a_pages: '1 p.',
          marc_650a_keywords: 'Digitalización; Documentos Físicos',
          marc_520a_abstract: 'Captura efectuada en modo offline. El texto se procesará al restablecer conexión con el servidor.',
          marc_856u_url: '',
          raw_ocr_text: '[Texto pendiente de procesamiento en servidor]',
          is_verified: false,
          created_at: new Date().toISOString()
        }
        this.records.unshift(offlineRecord)
        this.currentRecord = offlineRecord
        localStorage.setItem('ciespal_cached_records', JSON.stringify(this.records))
        return offlineRecord
      } finally {
        this.isScanning = false
        this.scanProgressText = ''
      }
    },

    async updateRecord(id: string, updatedFields: Partial<MARC21Record>) {
      try {
        const response = await axios.put(`${this.apiBaseUrl}/api/v1/records/${id}`, updatedFields)
        const idx = this.records.findIndex(r => r.id === id)
        if (idx !== -1) {
          this.records[idx] = response.data
        }
        if (this.currentRecord?.id === id) {
          this.currentRecord = response.data
        }
        localStorage.setItem('ciespal_cached_records', JSON.stringify(this.records))
        return response.data
      } catch (error) {
        // Apply offline edit locally
        const idx = this.records.findIndex(r => r.id === id)
        if (idx !== -1) {
          this.records[idx] = { ...this.records[idx], ...updatedFields, is_verified: true }
          if (this.currentRecord?.id === id) {
            this.currentRecord = this.records[idx]
          }
          localStorage.setItem('ciespal_cached_records', JSON.stringify(this.records))
        }
      }
    },

    async exportKohaCSV() {
      try {
        const response = await axios.post(
          `${this.apiBaseUrl}/api/v1/export/csv`,
          {},
          { responseType: 'blob' }
        )
        const url = window.URL.createObjectURL(new Blob([response.data]))
        const link = document.createElement('a')
        link.href = url
        link.setAttribute('download', `ciespal_koha_marc21_lote.csv`)
        document.body.appendChild(link)
        link.click()
        link.remove()
      } catch (error) {
        alert('Error al generar el lote de exportación CSV.')
      }
    }
  }
})
