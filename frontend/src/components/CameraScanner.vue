<template>
  <div class="camera-scanner glass-panel p-6">
    <div class="header text-center mb-6">
      <div class="icon-badge mb-3">
        <CameraIcon :size="32" class="text-cyan-400" />
      </div>
      <h2 class="text-xl font-bold">Captura de Documentos Físicos</h2>
      <p class="text-sm text-gray-400">Toma una foto de la portada, contraportada o página de derechos del documento.</p>
    </div>

    <!-- Permission Warning Alert if denied -->
    <div v-if="permissionError" class="bg-red-900/40 border border-red-500/50 rounded-xl p-4 mb-4 text-xs text-red-200 flex items-center gap-3">
      <AlertTriangle :size="24" class="text-red-400 flex-shrink-0" />
      <div>
        <p class="font-bold">Permiso de cámara no concedido</p>
        <p>{{ permissionError }}</p>
        <button @click="requestNativeCameraPermission" class="underline font-bold mt-1 block">
          Solicitar Permisos de Nuevo
        </button>
      </div>
    </div>

    <!-- Live Web Camera Preview / Capture View -->
    <div v-if="isCameraActive" class="video-container mb-4">
      <video ref="videoElement" autoplay playsinline class="video-preview"></video>
      <div class="scan-overlay">
        <div class="scanner-frame"></div>
        <p class="scan-hint">Enfoca el texto y los metadatos bibliográficos</p>
      </div>
      <div class="camera-actions mt-4 flex gap-3">
        <button @click="takePhoto" class="btn-primary flex-1">
          <Aperture :size="20" /> Capturar Foto
        </button>
        <button @click="stopCamera" class="btn-secondary">
          Cancelar
        </button>
      </div>
    </div>

    <!-- Main Action Options -->
    <div v-else class="actions-grid grid grid-cols-1 sm:grid-cols-2 gap-4">
      <button @click="openCameraWithPermissions" class="scan-card flex flex-col items-center justify-center p-6 rounded-xl border border-cyan-500/30 hover:border-cyan-400 transition cursor-pointer">
        <CameraIcon :size="40" class="text-cyan-400 mb-3" />
        <span class="font-bold text-lg">Abrir Cámara</span>
        <span class="text-xs text-gray-400 mt-1">Nativa Capacitor / Web</span>
      </button>

      <label class="scan-card flex flex-col items-center justify-center p-6 rounded-xl border border-dashed border-gray-600 hover:border-cyan-400 transition cursor-pointer">
        <UploadCloud :size="40" class="text-cyan-400 mb-3" />
        <span class="font-bold text-lg">Subir Imagen / PDF</span>
        <span class="text-xs text-gray-400 mt-1">Archivos JPG, PNG o PDF</span>
        <input type="file" accept="image/*,application/pdf" class="hidden" @change="onFileSelected" />
      </label>
    </div>

    <!-- Hidden Canvas for Photo Capture -->
    <canvas ref="canvasElement" class="hidden"></canvas>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { Camera as CameraIcon, Aperture, UploadCloud, AlertTriangle } from 'lucide-vue-next'
import { Camera, CameraResultType, CameraSource } from '@capacitor/camera'
import { useRecordStore } from '../stores/recordStore'

const emit = defineEmits(['scanned'])
const recordStore = useRecordStore()

const isCameraActive = ref(false)
const permissionError = ref('')
const videoElement = ref<HTMLVideoElement | null>(null)
const canvasElement = ref<HTMLCanvasElement | null>(null)
let mediaStream: MediaStream | null = null

const requestNativeCameraPermission = async () => {
  try {
    permissionError.value = ''
    const status = await Camera.requestPermissions({ permissions: ['camera', 'photos'] })
    if (status.camera === 'granted' || status.photos === 'granted') {
      return true
    } else {
      permissionError.value = 'Debes autorizar el uso de la cámara en los ajustes de la aplicación.'
      return false
    }
  } catch (err) {
    // Non-native fallback
    return true
  }
}

const openCameraWithPermissions = async () => {
  permissionError.value = ''
  
  // 1. Native Capacitor Camera request
  try {
    const hasPerms = await requestNativeCameraPermission()
    if (hasPerms) {
      try {
        const photo = await Camera.getPhoto({
          quality: 90,
          allowEditing: false,
          resultType: CameraResultType.Uri,
          source: CameraSource.Camera
        })

        if (photo.webPath) {
          const res = await fetch(photo.webPath)
          const blob = await res.blob()
          const record = await recordStore.uploadAndScan(blob)
          emit('scanned', record)
          return
        }
      } catch (err: any) {
        // If user cancelled native camera picker or Web fallback needed
        if (err.message && err.message.includes('User cancelled')) return
      }
    }
  } catch (err) {
    console.log('Native camera not available, falling back to WebRTC getUserMedia')
  }

  // 2. WebRTC getUserMedia Fallback
  await startWebCamera()
}

const startWebCamera = async () => {
  try {
    isCameraActive.value = true
    mediaStream = await navigator.mediaDevices.getUserMedia({
      video: { facingMode: 'environment', width: { ideal: 1920 }, height: { ideal: 1080 } }
    })
    if (videoElement.value) {
      videoElement.value.srcObject = mediaStream
    }
  } catch (err: any) {
    console.error('Error accesing web camera:', err)
    isCameraActive.value = false
    permissionError.value = 'No se pudo acceder a la cámara. Por favor autoriza el permiso en el sistema.'
  }
}

const stopCamera = () => {
  if (mediaStream) {
    mediaStream.getTracks().forEach(track => track.stop())
    mediaStream = null
  }
  isCameraActive.value = false
}

const takePhoto = async () => {
  if (!videoElement.value || !canvasElement.value) return
  const video = videoElement.value
  const canvas = canvasElement.value
  canvas.width = video.videoWidth
  canvas.height = video.videoHeight
  const ctx = canvas.getContext('2d')
  if (ctx) {
    ctx.drawImage(video, 0, 0, canvas.width, canvas.height)
    canvas.toBlob(async (blob) => {
      if (blob) {
        stopCamera()
        const record = await recordStore.uploadAndScan(blob)
        emit('scanned', record)
      }
    }, 'image/jpeg', 0.95)
  }
}

const onFileSelected = async (event: Event) => {
  const target = event.target as HTMLInputElement
  if (target.files && target.files[0]) {
    const record = await recordStore.uploadAndScan(target.files[0])
    emit('scanned', record)
  }
}
</script>

<style scoped>
.camera-scanner {
  max-width: 600px;
  margin: 0 auto;
}

.video-container {
  position: relative;
  border-radius: 12px;
  overflow: hidden;
  background: #000;
}

.video-preview {
  width: 100%;
  height: 340px;
  object-fit: cover;
}

.scan-overlay {
  position: absolute;
  top: 0; left: 0; right: 0; bottom: 60px;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  pointer-events: none;
}

.scanner-frame {
  width: 80%;
  height: 70%;
  border: 2px dashed #06b6d4;
  border-radius: 12px;
  box-shadow: 0 0 0 9999px rgba(0, 0, 0, 0.4);
}

.scan-hint {
  color: #fff;
  font-size: 0.8rem;
  margin-top: 12px;
  background: rgba(0,0,0,0.7);
  padding: 4px 12px;
  border-radius: 12px;
}

.scan-card {
  background: rgba(255, 255, 255, 0.03);
}

.scan-card:hover {
  background: rgba(6, 182, 212, 0.08);
}
</style>
