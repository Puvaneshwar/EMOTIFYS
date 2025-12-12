// DOM Elements
const moodPlaylistsContainer = document.getElementById('moodPlaylists');
const playlistsContainer = document.getElementById('playlistsContainer');
const webcamPlaceholder = document.getElementById('webcamPlaceholder');
const detectionResult = document.getElementById('detectionResult');
const emotionEmoji = document.getElementById('emotionEmoji');
const emotionText = document.getElementById('emotionText');
const emotionConfidence = document.getElementById('emotionConfidence');
const currentMoodEmoji = document.getElementById('currentMoodEmoji');
const currentMoodText = document.getElementById('currentMoodText');
const currentMoodPlaylist = document.getElementById('currentMoodPlaylist');
const openCameraBtn = document.getElementById('openCameraBtn');
const openCameraBtn2 = document.getElementById('openCameraBtn2');
const closeCameraBtn = document.getElementById('closeCamera');
const flipCameraBtn = document.getElementById('flipCamera');
const captureEmotionBtn = document.getElementById('captureEmotion');
const cameraModal = document.getElementById('cameraModal');
const webcam = document.getElementById('webcam');
const faceOverlay = document.getElementById('faceOverlay');
const detectionStatus = document.getElementById('detectionStatus');

// Spotify Player Elements
const nowPlayingCover = document.getElementById('nowPlayingCover');
const nowPlayingTitle = document.getElementById('nowPlayingTitle');
const nowPlayingArtist = document.getElementById('nowPlayingArtist');
const nowPlayingAlbum = document.getElementById('nowPlayingAlbum');
const nowPlayingProgress = document.getElementById('nowPlayingProgress');
const nowPlayingCurrentTime = document.getElementById('nowPlayingCurrentTime');
const nowPlayingDuration = document.getElementById('nowPlayingDuration');
const nowPlayingBarCover = document.getElementById('nowPlayingBarCover');
const nowPlayingBarTitle = document.getElementById('nowPlayingBarTitle');
const nowPlayingBarArtist = document.getElementById('nowPlayingBarArtist');
const nowPlayingBarProgress = document.getElementById('nowPlayingBarProgress');
const nowPlayingBarCurrentTime = document.getElementById('nowPlayingBarCurrentTime');
const nowPlayingBarDuration = document.getElementById('nowPlayingBarDuration');

// Playback Control Buttons
const playBtn = document.getElementById('playBtn');
const pauseBtn = document.getElementById('pauseBtn');
const nextBtn = document.getElementById('nextBtn');
const shuffleBtn = document.getElementById('shuffleBtn');
const nowPlayingPlayPause = document.getElementById('nowPlayingPlayPause');
const nowPlayingPrev = document.getElementById('nowPlayingPrev');
const nowPlayingNext = document.getElementById('nowPlayingNext');
const nowPlayingShuffle = document.getElementById('nowPlayingShuffle');
const nowPlayingRepeat = document.getElementById('nowPlayingRepeat');
const nowPlayingBarPlayPause = document.getElementById('nowPlayingBarPlayPause');
const nowPlayingBarPrev = document.getElementById('nowPlayingBarPrev');
const nowPlayingBarNext = document.getElementById('nowPlayingBarNext');
const nowPlayingBarShuffle = document.getElementById('nowPlayingBarShuffle');
const nowPlayingBarRepeat = document.getElementById('nowPlayingBarRepeat');

// Global State
let currentEmotion = null;
let currentPlaylist = null;
let stream = null;
let isBackCamera = true;
let allPlaylists = [];
let detectionLoopActive = false;
let detectionTimer = null;
let playedEmotions = {};
let lastEmotionDetection = null;
let lastConfirmedEmotion = null;
let redirectInProgress = false;

// Face API config
const weightsPath = 'https://justadudewhohacks.github.io/face-api.js/models';
let modelsLoaded = false;

// Emotion Map
const emotionEmojis = {
  happy: '😊', sad: '😢', angry: '😠', neutral: '😐', fear: '😨',
  disgust: '🤢', surprise: '😲'
};

const emotionColors = {
  happy: '#f6e58d', sad: '#74b9ff', angry: '#ff7675', neutral: '#55efc4',
  fear: '#a29bfe', disgust: '#00b894', surprise: '#ffeaa7'
};

function hydrateEmotionState() {
  try {
    const stored = localStorage.getItem('currentEmotion');
    if (stored) {
      const lower = stored.toLowerCase();
      currentEmotion = lower;
      window.currentEmotion = lower;
      if (currentMoodEmoji) currentMoodEmoji.textContent = emotionEmojis[lower] || '😐';
      if (currentMoodText) currentMoodText.textContent = lower.charAt(0).toUpperCase() + lower.slice(1);
    }
    const playedRaw = localStorage.getItem('playedEmotions');
    if (playedRaw) {
      const parsed = JSON.parse(playedRaw);
      if (parsed && typeof parsed === 'object') {
        playedEmotions = parsed;
      }
    }
  } catch (e) {
  }
}

// Initialize
async function initApp() {
  loadPlaylists();
  setupEventListeners();
  hydrateEmotionState();
  await loadFaceAPIModels();
}

// Load face detection models
async function loadFaceAPIModels() {
  try {
    detectionStatus.textContent = 'Loading models...';
    await faceapi.nets.tinyFaceDetector.loadFromUri(weightsPath);
    await faceapi.nets.faceLandmark68Net.loadFromUri(weightsPath);
    await faceapi.nets.faceRecognitionNet.loadFromUri(weightsPath);
    await faceapi.nets.faceExpressionNet.loadFromUri(weightsPath);
    modelsLoaded = true;
    detectionStatus.textContent = 'Models loaded. Ready!';
  } catch (error) {
    detectionStatus.textContent = 'Error loading models.';
  }
}

// Fetch playlists and render UI (sidebar + grid)
async function loadPlaylists() {
  try {
    const response = await fetch('/playlists');
    const data = await response.json();
    allPlaylists = data.playlists || [];

    if (moodPlaylistsContainer) {
      moodPlaylistsContainer.innerHTML = '';
      allPlaylists.forEach(playlist => {
        const row = document.createElement('div');
        row.className = 'flex items-center p-2 rounded hover:bg-white/10 cursor-pointer transition-colors';
        row.innerHTML = `<img class="w-8 h-8 rounded mr-3" src="${playlist.cover_url || '/static/images/default-cover.jpg'}"/>
        <span class="truncate">${playlist.name}</span>`;
        row.addEventListener('click', () => selectPlaylist(playlist));
        moodPlaylistsContainer.appendChild(row);
      });
    }

    if (playlistsContainer) {
      playlistsContainer.innerHTML = '';
      allPlaylists.forEach(playlist => {
        const card = document.createElement('div');
        card.className = 'group relative bg-spotify-light-gray/40 hover:bg-spotify-light-gray/80 rounded-lg p-4 cursor-pointer transition-all duration-150';

        const coverUrl = playlist.cover_url || '/static/images/default-cover.jpg';
        const mood = playlist.emotion || '';
        const playId = playlist.playlist_id || playlist.id;

        card.innerHTML = `
          <div class="relative mb-4">
            <img src="${coverUrl}" alt="${playlist.name}" class="w-full aspect-square object-cover rounded-md shadow-lg" />
            <button class="absolute right-2 bottom-2 w-10 h-10 rounded-full bg-spotify-green hover:bg-spotify-green-hover flex items-center justify-center shadow-lg opacity-0 group-hover:opacity-100 translate-y-2 group-hover:translate-y-0 transition-all duration-150" data-play-id="${playId}">
              <span class="material-icons-round text-black">play_arrow</span>
            </button>
          </div>
          <div class="font-semibold truncate">${playlist.name}</div>
          <div class="text-xs text-spotify-lightest mt-1 capitalize">${mood}</div>
        `;

        card.addEventListener('click', () => {
          const slug = mood || playId;
          if (slug) {
            const url = `/playlist/${slug}`;
            if (window.SPA && typeof window.SPA.navigate === 'function') {
              window.SPA.navigate(url);
            } else {
              window.location.href = url;
            }
          }
        });

        const playButton = card.querySelector('[data-play-id]');
        if (playButton) {
          playButton.addEventListener('click', async (ev) => {
            ev.stopPropagation();
            if (window.EmotifyPlayer && typeof window.EmotifyPlayer.playPlaylist === 'function') {
              await window.EmotifyPlayer.playPlaylist(playId);
            }
          });
        }

        playlistsContainer.appendChild(card);
      });
    }

  } catch (error) {
    console.error(error);
  }
}

function selectPlaylist(playlist) {
  currentPlaylist = playlist;
  if (currentMoodPlaylist) {
    currentMoodPlaylist.textContent = playlist.name;
  }

  const rows = document.querySelectorAll('#moodPlaylists > div');
  rows.forEach(el => {
    el.classList.remove('bg-spotify-green/20', 'text-white');
    if (el.textContent.includes(playlist.name)) {
      el.classList.add('bg-spotify-green/20', 'text-white');
    }
  });

  const slug = playlist.emotion || playlist.playlist_id || playlist.id;
  if (slug) {
    const url = `/playlist/${slug}`;
    if (window.SPA && typeof window.SPA.navigate === 'function') {
      window.SPA.navigate(url);
    } else {
      window.location.href = url;
    }
  }
}

async function playCurrentPlaylist() {
  if (!currentPlaylist) return;
  const spotifyId = currentPlaylist.playlist_id || currentPlaylist.id;
  if (!spotifyId) return;

  if (window.EmotifyPlayer && typeof window.EmotifyPlayer.playPlaylist === 'function') {
    await window.EmotifyPlayer.playPlaylist(spotifyId);
  }
}

function setupEventListeners() {
  if (openCameraBtn) {
    openCameraBtn.addEventListener('click', openCameraModal);
  }
  if (openCameraBtn2) {
    openCameraBtn2.addEventListener('click', openCameraModal);
  }
  if (closeCameraBtn) {
    closeCameraBtn.addEventListener('click', closeCameraModal);
  }
  if (flipCameraBtn) {
    flipCameraBtn.addEventListener('click', async () => {
      isBackCamera = !isBackCamera;
      await startCamera();
    });
  }
  if (captureEmotionBtn) {
    captureEmotionBtn.addEventListener('click', detectFromWebcam);
  }

  // Quick Action buttons removed; primary playback controls are handled by the global player bar.
}

function openCameraModal() {
  if (!cameraModal) return;
  cameraModal.classList.remove('hidden');
  startCamera();
}

function closeCameraModal() {
  if (!cameraModal) return;
  cameraModal.classList.add('hidden');
  stopCamera();
}

async function startCamera() {
  if (!webcam || !navigator.mediaDevices) return;
  try {
    if (stream) {
      stream.getTracks().forEach(t => t.stop());
    }
    stream = await navigator.mediaDevices.getUserMedia({
      video: { facingMode: isBackCamera ? 'environment' : 'user' },
      audio: false
    });
    webcam.srcObject = stream;
    await webcam.play();
    if (detectionStatus) {
      detectionStatus.textContent = 'Camera ready. Detecting mood...';
    }
    startContinuousDetection();
  } catch (err) {
    if (detectionStatus) {
      detectionStatus.textContent = 'Unable to access camera.';
    }
  }
}

function stopCamera() {
  if (stream) {
    stream.getTracks().forEach(t => t.stop());
    stream = null;
  }
  stopContinuousDetection();

  // Reset emotion detection state so next open can detect again cleanly
  lastEmotionDetection = null;
  lastConfirmedEmotion = null;
  redirectInProgress = false;
}

function startContinuousDetection() {
  if (detectionTimer || !webcam) return;
  detectionLoopActive = true;
  const run = async () => {
    if (!detectionLoopActive || !modelsLoaded) return;
    try {
      if (webcam.readyState >= 2) {
        const result = await faceapi
          .detectSingleFace(webcam, new faceapi.TinyFaceDetectorOptions())
          .withFaceExpressions();
        if (result && result.expressions) {
          handleDetectionResult(result.expressions);
        }
      }
    } catch (e) {
    }
    if (detectionLoopActive) {
      detectionTimer = setTimeout(run, 2000);
    }
  };
  run();
}

function stopContinuousDetection() {
  detectionLoopActive = false;
  if (detectionTimer) {
    clearTimeout(detectionTimer);
    detectionTimer = null;
  }
}

// Helper wrappers to allow restarting emotion detection flow without
// reloading the page or rebinding all event listeners.
function startEmotionDetection() {
  startContinuousDetection();
}

function stopEmotionDetection() {
  stopContinuousDetection();
}

function restartEmotionFlow() {
  stopEmotionDetection();
  startEmotionDetection();
}

async function detectFromWebcam() {
  if (!modelsLoaded || !webcam) return;
  try {
    const result = await faceapi
      .detectSingleFace(webcam, new faceapi.TinyFaceDetectorOptions())
      .withFaceExpressions();
    if (!result) {
      if (detectionStatus) detectionStatus.textContent = 'No face detected.';
      return;
    }
    handleDetectionResult(result.expressions);
  } catch (e) {
    if (detectionStatus) detectionStatus.textContent = 'Error during detection.';
  }
}

function handleDetectionResult(expressions) {
  if (!expressions) return;
  let bestEmotion = 'neutral';
  let bestValue = 0;
  Object.keys(expressions).forEach(key => {
    const value = expressions[key];
    if (value > bestValue) {
      bestValue = value;
      bestEmotion = key;
    }
  });

  const confidencePercent = Math.round(bestValue * 100);
  const lower = bestEmotion.toLowerCase();

   // Record that we detected something, but gate redirect separately
  lastEmotionDetection = Date.now();

  if (detectionResult) detectionResult.classList.remove('hidden');
  if (emotionEmoji) emotionEmoji.textContent = emotionEmojis[lower] || '😐';
  if (emotionText) emotionText.textContent = lower;
  if (emotionConfidence) emotionConfidence.textContent = `${confidencePercent}% confidence`;
  if (currentMoodEmoji) currentMoodEmoji.textContent = emotionEmojis[lower] || '😐';
  if (currentMoodText) currentMoodText.textContent = lower.charAt(0).toUpperCase() + lower.slice(1);

  currentEmotion = lower;
  window.currentEmotion = lower;
  try {
    localStorage.setItem('currentEmotion', lower);
  } catch (e) {
  }

  const matching = allPlaylists.find(
    p => (p.emotion || '').toLowerCase() === lower || (p.name || '').toLowerCase().includes(lower)
  );
  if (matching) {
    currentPlaylist = matching;
    if (currentMoodPlaylist) currentMoodPlaylist.textContent = matching.name;
  }

  try {
    fetch('/emotion-detected', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ emotion: lower, confidence: confidencePercent })
    });
  } catch (e) {
    // ignore
  }
  // Require reasonable confidence before we consider redirecting
  if (confidencePercent < 50) {
    if (detectionStatus) {
      detectionStatus.textContent = 'Low confidence. Try adjusting lighting or distance.';
    }
    return;
  }

  // Avoid spamming redirects: do not redirect more than once every 6 seconds
  const now = Date.now();
  if (lastConfirmedEmotion === lower && lastEmotionDetection && now - lastEmotionDetection < 6000) {
    return;
  }

  // Prevent double redirects while navigation is in progress
  if (redirectInProgress) {
    return;
  }

  lastConfirmedEmotion = lower;
  redirectInProgress = true;

  // Stop any further camera activity and continuous detection before redirect
  stopCamera();

  setTimeout(() => {
    window.location.href = `/playlist/${lower}?auto=1`;
  }, 300);
}

document.addEventListener('DOMContentLoaded', initApp);
