const ioClient = io();
const grid = document.getElementById("cameraGrid");
const cameras = ["cam1", "cam2", "cam3", "cam4", "cam5"];

cameras.forEach((cam) => {
  const card = document.createElement("div");
  card.className = "card";
  card.id = cam;
  card.innerHTML = `
    <h2>${cam.toUpperCase()}</h2>
    <img src="http://localhost:5001/video/${cam}" width="100%" style="border-radius:8px;">
    <div class="status light">Loading...</div>
  `;
  card.addEventListener("click", () => openFullscreen(cam));
  grid.appendChild(card);
});

ioClient.on("traffic_update", (data) => {
  const card = document.getElementById(data.cam_id);
  if (!card) return;
  const statusDiv = card.querySelector(".status");
  statusDiv.textContent = data.traffic.toUpperCase();
  statusDiv.className = `status ${data.traffic}`;
});

function openFullscreen(cam_id) {
  const overlay = document.getElementById("fullscreenOverlay");
  const title = document.getElementById("fsTitle");
  const status = document.getElementById("fsStatus");
  const video = document.getElementById("fsVideo");

  title.textContent = cam_id.toUpperCase();
  status.textContent = document.querySelector(`#${cam_id} .status`).textContent;
  status.className = document.querySelector(`#${cam_id} .status`).className;
  video.src = `http://localhost:5001/video/${cam_id}`;
  overlay.style.display = "flex";
}

function closeFullscreen() {
  const overlay = document.getElementById("fullscreenOverlay");
  const video = document.getElementById("fsVideo");
  overlay.style.display = "none";
  video.src = "";
}
