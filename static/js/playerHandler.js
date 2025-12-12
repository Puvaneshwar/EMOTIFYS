// static/js/playerHandler.js
// Unified Spotify playback controller for Emotify (singleton)

(function () {
  if (window.EmotifyPlayerInitialized) {
    return;
  }
  window.EmotifyPlayerInitialized = true;

  const POLL_INTERVAL_MS = 2000;
  const DEVICE_ACTIVATE_RETRIES = 5;
  const DEVICE_ACTIVATE_DELAY_MS = 1500;

  const state = {
    pollingTimer: null,
    nowPlaying: null,
    player: null,
    deviceId: null,
    deviceActivated: false,
  };

  function qs(id) {
    return document.getElementById(id);
  }

  function qsa(selector) {
    return Array.from(document.querySelectorAll(selector));
  }

  async function apiGet(url) {
    const res = await fetch(url, { credentials: 'same-origin' });
    return res.json().catch(() => ({}));
  }

  async function apiPut(url, body) {
    const opts = { method: 'PUT', credentials: 'same-origin' };
    if (body) {
      opts.headers = { 'Content-Type': 'application/json' };
      opts.body = JSON.stringify(body);
    }
    const res = await fetch(url, opts);
    return res.json().catch(() => ({}));
  }

  async function apiPost(url) {
    const res = await fetch(url, { method: 'POST', credentials: 'same-origin' });
    return res.json().catch(() => ({}));
  }

  async function spotifyRequest(endpoint, body = null, method = 'PUT') {
    let url = endpoint;
    const deviceId = state.deviceId || (window.spotifyDeviceId || null);
    if (deviceId) {
      const sep = url.includes('?') ? '&' : '?';
      url += `${sep}device_id=${encodeURIComponent(deviceId)}`;
    }

    const opts = { method, credentials: 'same-origin' };
    if (body) {
      opts.headers = { 'Content-Type': 'application/json' };
      opts.body = JSON.stringify(body);
    }

    const res = await fetch(url, opts);
    setTimeout(refreshNowPlaying, 300);
    return res;
  }

  async function ensureDeviceActivated() {
    if (state.deviceActivated && state.deviceId) return;
    // Wait until Web Playback SDK reports a device id
    let waitAttempts = 0;
    while (!state.deviceId && waitAttempts < DEVICE_ACTIVATE_RETRIES) {
      await new Promise(r => setTimeout(r, DEVICE_ACTIVATE_DELAY_MS));
      waitAttempts += 1;
    }
    if (!state.deviceId) return;

    // Try to activate this browser device via backend endpoint
    for (let i = 0; i < DEVICE_ACTIVATE_RETRIES; i++) {
      const res = await apiPost(`/player/activate/${encodeURIComponent(state.deviceId)}`);
      if (!res.error) {
        state.deviceActivated = true;
        return;
      }
      await new Promise(r => setTimeout(r, DEVICE_ACTIVATE_DELAY_MS));
    }
  }

  async function playPlaylist(playlistId) {
    if (!playlistId) return;
    await ensureDeviceActivated();
    const suffix = state.deviceId ? `?device_id=${encodeURIComponent(state.deviceId)}` : '';
    await apiPut(`/play/${playlistId}${suffix}`);
    await refreshNowPlaying();
  }

  async function playTrack(trackUri) {
    if (!trackUri) return;
    await ensureDeviceActivated();
    const suffix = state.deviceId ? `?device_id=${encodeURIComponent(state.deviceId)}` : '';
    await apiPut(`/player/play-track${suffix}`, { track_uri: trackUri });
    await refreshNowPlaying();
  }

  async function pause() {
    await apiPut('/player/pause');
    await refreshNowPlaying();
  }

  async function resume() {
    await apiPut('/player/resume');
    await refreshNowPlaying();
  }

  async function togglePlayPause() {
    const data = await apiGet('/player/now-playing');
    if (data && data.is_playing) {
      await pause();
    } else {
      await resume();
    }
  }

  async function nextTrack() {
    await fetch('/player/next', { method: 'POST' }).then(() => refreshNowPlaying());
  }

  async function previousTrack() {
    await fetch('/player/previous', { method: 'POST' }).then(() => refreshNowPlaying());
  }

  async function toggleShuffle() {
    await fetch('/player/shuffle', { method: 'POST' }).then(() => refreshNowPlaying());
  }

  async function cycleRepeat() {
    const data = await apiGet('/player/repeat');
    updateRepeatUI(data && data.repeat_state);
  }

  async function setVolume(level) {
    const value = Math.max(0, Math.min(100, parseInt(level, 10) || 0));
    await fetch(`/player/volume?value=${value}`, { method: 'PUT' }).then(() => refreshNowPlaying());
  }

  async function setVolumeFromInput(input) {
    if (!input) return;
    const value = parseInt(input.value, 10) || 0;
    await setVolume(value);
  }

  function formatTime(ms) {
    if (!ms && ms !== 0) return '0:00';
    const totalSeconds = Math.floor(ms / 1000);
    const minutes = Math.floor(totalSeconds / 60);
    const seconds = totalSeconds % 60;
    return `${minutes}:${seconds < 10 ? '0' : ''}${seconds}`;
  }

  function updateShuffleUI(isOn) {
    const buttons = [qs('nowPlayingShuffle'), qs('nowPlayingBarShuffle')].filter(Boolean);
    buttons.forEach(btn => {
      btn.classList.toggle('text-spotify-green', !!isOn);
    });
  }

  function updateRepeatUI(mode) {
    const buttons = [qs('nowPlayingRepeat'), qs('nowPlayingBarRepeat')].filter(Boolean);
    buttons.forEach(btn => {
      btn.dataset.repeatMode = mode || 'off';
      btn.classList.toggle('text-spotify-green', mode && mode !== 'off');
    });
  }

  function applyNowPlayingToDOM(data) {
    if (!data || !data.item) return;
    const item = data.item;
    const artists = (item.artists || []).map(a => a.name).join(', ');
    const album = (item.album && item.album.name) || '';
    const cover = (item.album && item.album.images && item.album.images[0] && item.album.images[0].url) || '';

    const titleEls = [qs('nowPlayingTitle'), qs('nowPlayingBarTitle')].filter(Boolean);
    const artistEls = [qs('nowPlayingArtist'), qs('nowPlayingBarArtist')].filter(Boolean);
    const albumEls = [qs('nowPlayingAlbum')].filter(Boolean);
    const coverEls = [qs('nowPlayingCover'), qs('nowPlayingBarCover')].filter(Boolean);

    titleEls.forEach(el => { el.textContent = item.name || '—'; });
    artistEls.forEach(el => { el.textContent = artists || '—'; });
    albumEls.forEach(el => { el.textContent = album || '—'; });
    coverEls.forEach(el => { if (cover) el.src = cover; });

    const durationMs = data.duration_ms || (item && item.duration_ms) || 0;
    const progressMs = data.progress_ms || 0;

    const progressEls = [qs('nowPlayingProgress'), qs('nowPlayingBarProgress')].filter(Boolean);
    const currentTimeEls = [qs('nowPlayingCurrentTime'), qs('nowPlayingBarCurrentTime')].filter(Boolean);
    const durationEls = [qs('nowPlayingDuration'), qs('nowPlayingBarDuration')].filter(Boolean);

    const pct = durationMs ? Math.min(100, Math.max(0, (progressMs / durationMs) * 100)) : 0;
    progressEls.forEach(el => {
      el.style.width = `${pct}%`;
    });
    currentTimeEls.forEach(el => { el.textContent = formatTime(progressMs); });
    durationEls.forEach(el => { el.textContent = formatTime(durationMs); });

    const isPlaying = !!data.is_playing;
    const playButtons = [qs('nowPlayingPlayPause'), qs('nowPlayingBarPlayPause'), qs('nowPlayingToggle')].filter(Boolean);
    playButtons.forEach(btn => {
      const icon = btn.querySelector('.material-icons-round') || btn;
      icon.textContent = isPlaying ? 'pause' : 'play_arrow';
    });

    updateShuffleUI(data.shuffle_state);
    updateRepeatUI(data.repeat_state);
  }

  async function refreshNowPlaying() {
    const data = await apiGet('/player/now-playing');
    if (data && !data.error) {
      state.nowPlaying = data;
      applyNowPlayingToDOM(data);
    }
    return data;
  }

  async function getNowPlaying() {
    if (state.nowPlaying) return state.nowPlaying;
    return refreshNowPlaying();
  }

  function startPolling() {
    if (state.pollingTimer) return;
    state.pollingTimer = setInterval(refreshNowPlaying, POLL_INTERVAL_MS);
    refreshNowPlaying();
  }

  function bindControls() {
    const playButtons = [qs('nowPlayingPlayPause'), qs('nowPlayingBarPlayPause'), qs('nowPlayingToggle')].filter(Boolean);
    playButtons.forEach(btn => {
      if (!btn || btn.dataset.playerBoundPlay === '1') return;
      btn.addEventListener('click', (e) => {
        e.preventDefault();
        togglePlayPause();
      });
      btn.dataset.playerBoundPlay = '1';
    });

    const nextButtons = [qs('nowPlayingNext'), qs('nowPlayingBarNext')].filter(Boolean);
    nextButtons.forEach(btn => {
      if (!btn || btn.dataset.playerBoundNext === '1') return;
      btn.addEventListener('click', (e) => {
        e.preventDefault();
        nextTrack();
      });
      btn.dataset.playerBoundNext = '1';
    });

    const prevButtons = [qs('nowPlayingPrev'), qs('nowPlayingBarPrev')].filter(Boolean);
    prevButtons.forEach(btn => {
      if (!btn || btn.dataset.playerBoundPrev === '1') return;
      btn.addEventListener('click', (e) => {
        e.preventDefault();
        previousTrack();
      });
      btn.dataset.playerBoundPrev = '1';
    });

    const shuffleButtons = [qs('nowPlayingShuffle'), qs('nowPlayingBarShuffle')].filter(Boolean);
    shuffleButtons.forEach(btn => {
      if (!btn || btn.dataset.playerBoundShuffle === '1') return;
      btn.addEventListener('click', (e) => {
        e.preventDefault();
        toggleShuffle();
      });
      btn.dataset.playerBoundShuffle = '1';
    });

    const repeatButtons = [qs('nowPlayingRepeat'), qs('nowPlayingBarRepeat')].filter(Boolean);
    repeatButtons.forEach(btn => {
      if (!btn || btn.dataset.playerBoundRepeat === '1') return;
      btn.addEventListener('click', (e) => {
        e.preventDefault();
        cycleRepeat();
      });
      btn.dataset.playerBoundRepeat = '1';
    });

    const volumeInputs = qsa('input[data-player-volume]');
    volumeInputs.forEach(input => {
      if (!input || input.dataset.playerBoundVolume === '1') return;
      input.addEventListener('input', () => setVolumeFromInput(input));
      input.dataset.playerBoundVolume = '1';
    });

    const playlistHeaderPlay = document.getElementById('playlistHeaderPlay');
    if (playlistHeaderPlay && playlistHeaderPlay.dataset.playerBoundHeader !== '1') {
      playlistHeaderPlay.addEventListener('click', async (e) => {
        e.preventDefault();
        const pid = playlistHeaderPlay.dataset.playlistId;
        await playPlaylist(pid);
      });
      playlistHeaderPlay.dataset.playerBoundHeader = '1';
    }

    const trackRows = qsa('[data-track-uri]');
    trackRows.forEach(row => {
      const uri = row.getAttribute('data-track-uri');
      if (!uri) {
        row.onclick = null;
        return;
      }
      row.onclick = async () => {
        await playTrack(uri);
      };
    });

    // Initialize lyrics functionality when controls are rebound
    initLyrics();
  }

  // Make initLyrics globally accessible for SPA navigation
  window.initLyrics = initLyrics;

  function initWebPlayback() {
    if (!window.Spotify || state.player) return;

    state.player = new Spotify.Player({
      name: 'Emotify Web Player',
      getOAuthToken: async cb => {
        const data = await apiGet('/player/web-token');
        if (data && data.access_token) {
          cb(data.access_token);
        }
      },
      volume: 0.8,
    });

    state.player.addListener('ready', ({ device_id }) => {
      state.deviceId = device_id;
      window.spotifyDeviceId = device_id;
      ensureDeviceActivated();
    });

    state.player.addListener('not_ready', ({ device_id }) => {
      if (state.deviceId === device_id) {
        state.deviceActivated = false;
      }
    });

    state.player.connect();
  }

  function initWebPlaybackOnce() {
    if (state.player || window.__spotifyPlayerInitialized) return;
    window.__spotifyPlayerInitialized = true;
    initWebPlayback();
  }

  function handleAutoplay() {
    // Prefer body dataset if provided by template
    if (document && document.body && document.body.dataset) {
      const bodyAuto = document.body.dataset.autoplay;
      const bodyPid = document.body.dataset.playlistId;
      if (bodyAuto === 'true' && bodyPid) {
        if (document.body.dataset.autoplayDone !== 'true') {
          document.body.dataset.autoplayDone = 'true';
          playPlaylist(bodyPid);
        }
        return;
      }
    }

    // Fallback: look for main tag data attributes
    const main = document.querySelector('main[data-playlist-id]');
    if (!main) return;
    const autoplay = main.dataset.autoplay;
    if (autoplay === 'true' && main.dataset.autoplayDone !== 'true') {
      const pid = main.dataset.playlistId;
      if (pid) {
        main.dataset.autoplayDone = 'true';
        playPlaylist(pid);
      }
    }
  }

  function init() {
    bindControls();
    startPolling();

    if (window.Spotify) {
      initWebPlaybackOnce();
    }

    handleAutoplay();
  }

  window.EmotifyPlayer = {
    get deviceId() { return state.deviceId; },
    playPlaylist,
    playTrack,
    setVolume,
    next: nextTrack,
    prev: previousTrack,
    toggleShuffle,
    toggleRepeat: cycleRepeat,
    togglePlayPause,
    getNowPlaying,
    rebindControls: bindControls,
    handleAutoplay,
  };

  // Backwards-compatible alias so existing code using window.Player
  // continues to reference the same singleton instance.
  window.Player = window.EmotifyPlayer;

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
  } else {
    init();
  }

  window.onSpotifyWebPlaybackSDKReady = function () {
    initWebPlaybackOnce();
  };
  // Update the fetchLyrics function to use the correct endpoint
async function fetchLyrics(artist, title) {
  if (!artist || !title) {
    console.log("Missing artist or title for lyrics");
    return "Could not get track information.";
  }
  
  console.log(`Fetching lyrics for: ${artist} - ${title}`);
  
  try {
    // Updated URL to include /lyrics prefix
    const response = await fetch(`/lyrics/get_lyrics?artist=${encodeURIComponent(artist)}&title=${encodeURIComponent(title)}`);
    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`);
    }
    const data = await response.json();
    console.log("Lyrics response:", data);
    
    // Rest of the function remains the same
    if (data.lyrics) {
      const cleanedLyrics = data.lyrics
        .replace(/^[\s\S]*?\[Verse 1\]/s, '')
        .replace(/Read More.*?\[/s, '[')
        .replace(/\s*\d+ Contributors[\s\S]*?\[/s, '')
        .replace(/\n{3,}/g, '\n\n')
        .trim();
      
      return cleanedLyrics || "Lyrics format not recognized.";
    }
    return "Lyrics not available for this track.";
  } catch (error) {
    console.error("Error fetching lyrics:", error);
    return "Could not load lyrics. Please try again later.";
  }
}

function toggleLyricsPanel(show = null) {
  const panel = document.getElementById('lyricsPanel');
  if (!panel) {
    console.error("Lyrics panel element not found");
    return;
  }
  if (show === null) {
    panel.classList.toggle('hidden');
  } else {
    panel.classList.toggle('hidden', !show);
  }
}

function initLyrics() {
    const showLyricsBtn = document.getElementById('showLyricsBtn');
    const closeLyricsBtn = document.getElementById('closeLyricsBtn');
    const lyricsContent = document.getElementById('lyricsContent');
    
    if (!showLyricsBtn || !closeLyricsBtn || !lyricsContent) {
      console.error("Missing required elements for lyrics functionality");
      return;
    }
    
    // Remove existing listeners to prevent duplicates
    const newShowBtn = showLyricsBtn.cloneNode(true);
    const newCloseBtn = closeLyricsBtn.cloneNode(true);
    showLyricsBtn.parentNode.replaceChild(newShowBtn, showLyricsBtn);
    closeLyricsBtn.parentNode.replaceChild(newCloseBtn, closeLyricsBtn);
    
    newShowBtn.addEventListener('click', async () => {
      try {
        const title = document.getElementById('nowPlayingTitle')?.textContent;
        const artist = document.getElementById('nowPlayingArtist')?.textContent;
        
        console.log("Lyrics button clicked. Track:", { title, artist });
        
        if (title && artist && title !== '—' && artist !== '—') {
          // Show loading state
          lyricsContent.innerHTML = '<div class="text-center py-4"><div class="inline-block animate-spin rounded-full h-8 w-8 border-t-2 border-b-2 border-spotify-green"></div><p class="mt-2">Loading lyrics...</p></div>';
          toggleLyricsPanel(true);
          
          const lyrics = await fetchLyrics(artist, title);
          
          // Format the lyrics with proper line breaks and styling
          const formattedLyrics = lyrics
            .split('\n')
            .map(line => line.trim() === '' ? '<br>' : `<p class="mb-2">${line}</p>`)
            .join('');
          
          lyricsContent.innerHTML = formattedLyrics;
        } else {
          lyricsContent.textContent = "No track is currently playing or track info is incomplete.";
          toggleLyricsPanel(true);
        }
      } catch (error) {
        console.error("Error in lyrics click handler:", error);
        lyricsContent.textContent = "Error loading lyrics. Please try again later.";
        toggleLyricsPanel(true);
      }
    });
    
    newCloseBtn.addEventListener('click', () => {
      toggleLyricsPanel(false);
    });
  }

// Initialize lyrics functionality when DOM is loaded
document.addEventListener('DOMContentLoaded', initLyrics);

// Clear lyrics when a new track starts playing
const originalApplyNowPlayingToDOM = window.EmotifyPlayer.applyNowPlayingToDOM;
window.EmotifyPlayer.applyNowPlayingToDOM = function(data) {
  originalApplyNowPlayingToDOM.apply(this, arguments);
  const lyricsContent = document.getElementById('lyricsContent');
  if (lyricsContent) {
    lyricsContent.textContent = "Lyrics will appear here when available.";
  }
};
    
  
})();
