<template>
  <div class="app-bg">
    <div class="plano-centrado">
      <v-stage :config="stageConfig">
        <v-layer>
          <!-- Grupo que rota el plano respecto al centro -->
          <v-group :rotation="90" :x="centroX" :y="centroY">
            <!-- Cada sala, posicionada relativa al centro -->
            <v-group
              v-for="(room, idx) in rooms"
              :key="room.id"
              :x="room.x - centroX"
              :y="room.y - centroY"
            >
              <!-- Dibuja la habitación -->
              <v-rect
                :x="0"
                :y="0"
                :width="room.width"
                :height="room.height"
                :fill="room.color"
                stroke="#263238"
                :strokeWidth="4"
                :cornerRadius="10"
                :shadowBlur="8"
                :shadowColor="'rgba(0,0,0,0.1)'"
                :shadowOffset="{ x: 2, y: 2 }"
              />

              <!-- Marco LED y degradado cuando la luz está encendida -->
              <template v-if="lights[idx] && room.id !== 1">
                <!-- Marco LED completo sin huecos -->
                <v-rect
                  :x="4"
                  :y="4"
                  :width="room.width - 8"
                  :height="room.height - 8"
                  fill="transparent"
                  stroke="rgba(255,255,255,0.9)"
                  :strokeWidth="8"
                  :cornerRadius="6"
                  listening="false"
                />
                
                <!-- Borde sólido interior para reforzar el efecto -->
                <v-rect
                  :x="6"
                  :y="6"
                  :width="room.width - 12"
                  :height="room.height - 12"
                  fill="transparent"
                  stroke="rgba(255,255,255,0.7)"
                  :strokeWidth="4"
                  :cornerRadius="4"
                  listening="false"
                />
                
                <!-- Degradado desde el borde hacia el centro -->
                <v-rect
                  :x="8"
                  :y="8"
                  :width="room.width - 16"
                  :height="room.height - 16"
                  :fillLinearGradientStartPoint="{ x: 0, y: 0 }"
                  :fillLinearGradientEndPoint="{ x: room.width - 16, y: room.height - 16 }"
                  :fillLinearGradientColorStops="[
                    0, 'rgba(255, 255, 255, 0.7)',
                    0.3, 'rgba(255, 255, 255, 0.4)',
                    0.7, 'rgba(255, 255, 255, 0.1)',
                    1, 'rgba(255, 255, 255, 0)'
                  ]"
                  :cornerRadius="4"
                  listening="false"
                />
                
                <!-- Degradado radial desde los bordes hacia el centro -->
                <v-rect
                  :x="8"
                  :y="8"
                  :width="room.width - 16"
                  :height="room.height - 16"
                  :fillRadialGradientStartPoint="{ x: (room.width - 16) / 2, y: (room.height - 16) / 2 }"
                  :fillRadialGradientEndPoint="{ x: (room.width - 16) / 2, y: (room.height - 16) / 2 }"
                  :fillRadialGradientStartRadius="Math.min(room.width, room.height) / 3"
                  :fillRadialGradientEndRadius="0"
                  :fillRadialGradientColorStops="[
                    0, 'rgba(255, 255, 255, 0.5)',
                    0.6, 'rgba(255, 255, 255, 0.2)',
                    1, 'rgba(255, 255, 255, 0)'
                  ]"
                  :cornerRadius="4"
                  listening="false"
                />
              </template>

              <!-- Botón de luz -->
              <template v-if="room.id !== 1">
                <v-circle
                  @click="showLightMenu(idx, room.id, $event)"
                  style="cursor: pointer"
                  :x="room.width / 2"
                  :y="room.height / 2"
                  :radius="16"
                  :fill="lights[idx] ? '#fff9c4' : '#f5f5f5'"
                  :stroke="lights[idx] ? '#ffc107' : '#bdbdbd'"
                  :strokeWidth="lights[idx] ? 3 : 2"
                  :shadowBlur="lights[idx] ? 15 : 5"
                  :shadowColor="lights[idx] ? '#ffeb3b' : 'rgba(0,0,0,0.2)'"
                />
              </template>

              <!-- Sensores individuales -->
              <template v-for="(sensor, sidx) in room.sensores" :key="sensor.id">
                <v-group :rotation="-90">
                <v-rect
                  :x="sensor.x"
                  :y="sensor.y"
                  :width="60"
                  :height="22"
                  fill="rgba(255,255,255,0.95)"
                  :stroke="
                    sensor.tipo === 'temperatura' ? '#e53935' : '#1976d2'
                  "
                  :strokeWidth="1.5"
                  :cornerRadius="6"
                  :shadowBlur="4"
                  :shadowColor="'rgba(0,0,0,0.1)'"
                  listening="false"
                />
                <v-text
                  :x="sensor.x + 4"
                  :y="sensor.y + 6"
                  :text="sensor.tipo === 'temperatura' ? '🌡️' : '💧'"
                  :fontSize="12"
                  listening="false"
                />
                <v-text
                  :x="sensor.x + 20"
                  :y="sensor.y + 6"
                  :text="sensor.valor + sensor.unidad"
                  :fontSize="11"
                  :fill="sensor.tipo === 'temperatura' ? '#d32f2f' : '#1565c0'"
                  fontFamily="Arial, sans-serif"
                  fontStyle="bold"
                  align="left"
                  listening="false"
                />
                </v-group>
              </template>
            </v-group>
          </v-group>
        </v-layer>
      </v-stage>
    </div>

    <!-- Menú emergente para confirmar acción de luz -->
    <div v-if="showMenu" class="menu-overlay" @click="closeMenu">
      <div 
        class="menu-popup" 
        @click.stop
        :style="menuPosition"
      >
        <div class="menu-header">
          <h3>Control de Luz - Sala {{ currentRoom }}</h3>
        </div>
        <div class="menu-content">
          <p>{{ menuMessage }}</p>
        </div>
        <div class="menu-buttons">
          <button @click="confirmAction" class="btn-confirm">
            {{ confirmButtonText }}
          </button>
          <button @click="closeMenu" class="btn-cancel">
            Cancelar
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onBeforeUnmount } from "vue";

const SCALE = 90;
const canvasWidth = 1024;
const canvasHeight = 768;

const offsetX = (canvasWidth - 6.0 * SCALE) / 2;
const offsetY = (canvasHeight - 8.5 * SCALE) / 2;
const centroX = canvasWidth / 2;
const centroY = canvasHeight / 2;

const stageConfig = {
  width: canvasWidth,
  height: canvasHeight,
  style: "background: linear-gradient(135deg, #667eea 0%, #764ba2 100%)",
};

const DELTA_TEMP = 2;
const DELTA_HUM = 4;

const baseRooms = [
  {
    id: 1,
    x: offsetX + 4.7 * SCALE,
    y: offsetY,
    width: 1.6 * SCALE,
    height: 1.1 * SCALE,
    color: "#bfd6e6",
    sensores: [],
  },
  {
    id: 2,
    x: offsetX + 3.1 * SCALE,
    y: offsetY,
    width: 1.6 * SCALE,
    height: 1.54 * SCALE,
    color: "#c3e6fa",
    sensores: [
    {
      id: "T1S2", 
      tipo: "temperatura", 
      x: -70, 
      y: 8,
      valor: 22, 
      unidad: "ºC" 
    },
      { 
        id: "H1S2", 
        tipo: "humedad", 
        x: -70, 
        y: 115, 
        valor: 55, 
        unidad: "%" 
      },
    ],
    },
    {
      id: 3,
      x: offsetX + 3.1 * SCALE,
      y: offsetY + 1.54 * SCALE,
      width: 1.6 * SCALE,
      height: 0.9 * SCALE,
      color: "#f6b659",
      sensores: [
      { 
        id: "T1S3", 
        tipo: "temperatura", 
        x: -70, 
        y: 8, 
        valor: 22, 
        unidad: "ºC" 
      },
      { 
        id: "H1S3", 
        tipo: "humedad", 
        x: -70, 
        y: 115, 
        valor: 55, 
        unidad: "%" 
      },
    ],
    },
    {
    id: 4,
    x: offsetX + 4.7 * SCALE,
    y: offsetY + 1.54 * SCALE,
    width: 1.0 * SCALE,
    height: 2.0 * SCALE,
    color: "#f9edaf",
    sensores: [
      { 
        id: "T1S4", 
        tipo: "temperatura", 
        x: -65, 
        y: 8, 
        valor: 22, 
        unidad: "ºC" 
      },
      { 
        id: "H1S4", 
        tipo: "humedad", 
        x: -170, 
        y: 8, 
        valor: 55, 
        unidad: "%" 
      },
    ],
    },
    {
    id: 5,
    x: offsetX + 3.1 * SCALE,
    y: offsetY + 2.44 * SCALE,
    width: 1.6 * SCALE,
    height: 1.1 * SCALE,
    color: "#7be6f7",
    sensores: [
      { 
        id: "T1S5", 
        tipo: "temperatura", 
        x: -90, 
        y: 8, 
        valor: 22, 
        unidad: "ºC" 
      },
      { 
        id: "H1S5", 
        tipo: "humedad", 
        x: -90, 
        y: 115, 
        valor: 55, 
        unidad: "%" 
      },
  ],
  },
  {
    id: 6,
    x: offsetX,
    y: offsetY + 1.54 * SCALE,
    width: 3.1 * SCALE,
    height: 2.0 * SCALE,
    color: "#bfc7c7",
    sensores: [
      { 
        id: "T1S6", 
        tipo: "temperatura", 
        x: -70, 
        y: 8, 
        valor: 22, 
        unidad: "ºC" 
      },
      { 
        id: "H1S6",
        tipo: "humedad", 
        x: -70, 
        y: 35, 
        valor: 55, 
        unidad: "%" 
      },
  ],
  },
  {
    id: 7,
    x: offsetX + 3.7 * SCALE,
    y: offsetY + 3.54 * SCALE,
    width: 2.0 * SCALE,
    height: 4.7 * SCALE,
    color: "#97c35c",
    sensores: [
      {
        id: "T1S7", 
        tipo: "temperatura", 
        x: -70, 
        y: 10, 
        valor: 22, 
        unidad: "ºC" 
      },
      {
        id: "H1S7", 
        tipo: "humedad", 
        x: -70, 
        y: 35, 
        valor: 55, 
        unidad: "%" 
      },
  ],
  },
  {
    id: 8,
    x: offsetX,
    y: offsetY + 3.54 * SCALE,
    width: 3.7 * SCALE,
    height: 4.7 * SCALE,
    color: "#eb63c6",
    sensores: [
      { 
        id: "T1S8", 
        tipo: "temperatura", 
        x: -70, 
        y: 10, 
        valor: 22, 
        unidad: "ºC" 
      },
      { 
        id: "H1S8", 
        tipo: "humedad", 
        x: -70, 
        y: 35, 
        valor: 55, 
        unidad: "%" 
      },
  ],
  },
];

// Inicializa las salas con sus sensores
const rooms = ref(
  baseRooms.map((room) => ({
    ...room,
    sensores: room.sensores.map((s) => ({
      ...s,
      valorBase: s.valor,
    })),
  }))
);

console.log("ROOMS");
console.dir(rooms.value);

onMounted(() => {
  const eventSource = new EventSource('/eventReader.cgi');

  eventSource.onmessage = (event) => {
    console.log("EVENT");
    console.dir(event);
    console.log("event.data ",event.data);
    if(event.data && event.data.includes(":")) {
      const [sensorId, value] = event.data.split(":");
      console.log("sensorId: ",sensorId);
      console.log("value: ",value);
      rooms.value = rooms.value.map(room => ({
        ...room,
        sensores: room.sensores.map(sensor => 
          sensor.id === sensorId 
          ? {...sensor, valor:value}
          :sensor
        )
        
      }))
      console.log("ROOMS");
      console.dir(rooms.value);

    }
  }
})

const lights = ref(baseRooms.map((room) => (room.id === 1 ? null : false)));

// Variables para el menú emergente
const showMenu = ref(false);
const currentLightIndex = ref(null);
const currentRoom = ref(null);
const menuMessage = ref('');
const confirmButtonText = ref('');
const menuPosition = ref({});

// Función para mostrar el menú de confirmación
function showLightMenu(idx, roomId, event) {
  if (baseRooms[idx].id !== 1) {
    currentLightIndex.value = idx;
    currentRoom.value = roomId;
    
    // Calcular posición del menú cerca de la sala
    const room = baseRooms[idx];
    const roomCenterX = room.x - centroX + room.width / 2;
    const roomCenterY = room.y - centroY + room.height / 2;
    
    // Convertir coordenadas teniendo en cuenta la rotación
    const rotatedX = -roomCenterY + centroX;
    const rotatedY = roomCenterX + centroY;
    
    // Posicionar el menú cerca de la sala
    menuPosition.value = {
      position: 'absolute',
      left: `${rotatedX + 50}px`,
      top: `${rotatedY - 100}px`,
      transform: 'none'
    };
    
    const isLightOn = lights.value[idx];
    
    if (isLightOn) {
      menuMessage.value = '¿Estás seguro de que quieres apagar la luz?';
      confirmButtonText.value = 'Apagar';
    } else {
      menuMessage.value = '¿Estás seguro de que quieres encender la luz?';
      confirmButtonText.value = 'Encender';
    }
    
    showMenu.value = true;
  }
}

// Función para confirmar la acción
function confirmAction() {
  if (currentLightIndex.value !== null) {
    lights.value[currentLightIndex.value] = !lights.value[currentLightIndex.value];
  }
  closeMenu();
}

// Función para cerrar el menú
function closeMenu() {
  showMenu.value = false;
  currentLightIndex.value = null;
  currentRoom.value = null;
  menuMessage.value = '';
  confirmButtonText.value = '';
  menuPosition.value = {};
}

// Mantener la función original por compatibilidad (aunque no se use directamente)
function toggleLight(idx) {
  if (baseRooms[idx].id !== 1) {
    lights.value[idx] = !lights.value[idx];
  }
}
</script>

<style scoped>
.app-bg {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background-color: #ffffff;
}

.plano-centrado {
  display: flex;
  flex-direction: column;
  align-items: center;
}

/* Estilos para el menú emergente */
.menu-overlay {
  position: fixed;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background-color: rgba(0, 0, 0, 0.4);
  z-index: 1000;
}

.menu-popup {
  background: white;
  border-radius: 8px;
  padding: 20px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.15);
  width: 280px;
  text-align: center;
  border: 1px solid #ddd;
  animation: slideIn 0.2s ease-out;
  font-family: Arial, sans-serif;
}

@keyframes slideIn {
  0% {
    transform: scale(0.9);
    opacity: 0;
  }
  100% {
    transform: scale(1);
    opacity: 1;
  }
}

.menu-header h3 {
  margin: 0 0 15px 0;
  color: #333;
  font-size: 16px;
  font-weight: normal;
  font-family: Arial, sans-serif;
}

.menu-content p {
  margin: 0 0 20px 0;
  color: #666;
  font-size: 14px;
  line-height: 1.4;
  font-family: Arial, sans-serif;
}

.menu-buttons {
  display: flex;
  gap: 10px;
  justify-content: center;
}

.btn-confirm,
.btn-cancel {
  padding: 8px 16px;
  border: 1px solid #ccc;
  border-radius: 4px;
  font-size: 14px;
  font-weight: normal;
  cursor: pointer;
  transition: all 0.2s ease;
  min-width: 80px;
  font-family: Arial, sans-serif;
}

.btn-confirm {
  background: #f0f8ff;
  color: #333;
  border-color: #4CAF50;
}

.btn-confirm:hover {
  background: #e8f5e8;
}

.btn-cancel {
  background: #fff5f5;
  color: #333;
  border-color: #f44336;
}

.btn-cancel:hover {
  background: #ffebee;
}

.btn-confirm:active,
.btn-cancel:active {
  transform: scale(0.98);
}
</style>