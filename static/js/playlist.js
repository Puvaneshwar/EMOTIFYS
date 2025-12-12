// static/js/playlist.js
document.addEventListener('DOMContentLoaded', function() {
    // Get playlist ID and mood from template
    const playlistId = window.playlistId;
    const mood = window.playlistMood;
    
    // Spotify Web Playback SDK
    let player;
    let deviceId;
    let currentTrack = 0;
    let tracks = [];
    let isPlaying = false;
    let progressInterval;
    let currentTrackId = null;

    // DOM Elements
    const playButton = document.getElementById('playButton');
    const playPauseButton = document.getElementById('playPauseButton');
    const nextButton = document.getElementById('nextButton');
    const prevButton = document.getElementById('prevButton');
    const shuffleButton = document.getElementById('shuffleButton');
    const repeatButton = document.getElementById('repeatButton');
    const trackList = document.getElementById('trackList');
    const nowPlayingTitle = document.getElementById('nowPlayingTitle');
    const nowPlayingArtist = document.getElementById('nowPlayingArtist');
    const nowPlayingArt = document.getElementById('nowPlayingArt');
    const progressBar = document.getElementById('progressBar');
    const currentTimeEl = document.getElementById('currentTime');
    const durationEl = document.getElementById('duration');

    // Initialize the app
    async function init() {
        await loadSpotifySDK();
        await loadPlaylist(playlistId);
        setupEventListeners();
    }

    // Load Spotify Web Playback SDK
    function loadSpotifySDK() {
        return new Promise((resolve) => {
            window.onSpotifyWebPlaybackSDKReady = () => {
                player = new Spotify.Player({
                    name: 'Emotion Player',
                    getOAuthToken: cb => {
                        fetch('/get_token')
                            .then(res => res.json())
                            .then(data => cb(data.access_token));
                    }
                });

                // Connect to the player
                player.connect().then(success => {
                    if (success) {
                        console.log('Connected to Spotify Web Playback SDK');
                        resolve();
                    }
                });

                // Playback status updates
                player.addListener('player_state_changed', state => {
                    if (!state) return;
                    
                    const { current_track, position, duration } = state;
                    if (current_track) {
                        updateNowPlaying(current_track);
                        updateProgress(position, duration);
                    }
                });
            };

            // Add the SDK script if not already loaded
            if (!document.querySelector('script[src="https://sdk.scdn.co/spotify-player.js"]')) {
                const script = document.createElement('script');
                script.src = 'https://sdk.scdn.co/spotify-player.js';
                document.body.appendChild(script);
            }
        });
    }

    // Load playlist tracks
    async function loadPlaylist(playlistId) {
        try {
            const response = await fetch(`/get_playlist_tracks/${playlistId}`);
            const data = await response.json();
            
            if (data.tracks) {
                tracks = data.tracks;
                renderTrackList();
                
                // Auto-play first track if it's a mood playlist
                if (mood && tracks.length > 0) {
                    playTrack(0);
                }
            }
        } catch (error) {
            console.error('Error loading playlist:', error);
        }
    }

    // Render track list
    function renderTrackList() {
        trackList.innerHTML = '';
        
        tracks.forEach((track, index) => {
            const tr = document.createElement('tr');
            tr.className = 'track-row hover:bg-gray-800 cursor-pointer group';
            tr.innerHTML = `
                <td class="px-4 py-3 text-center text-gray-400">${index + 1}</td>
                <td class="px-4 py-3">
                    <div class="flex items-center">
                        <div class="flex-shrink-0 h-10 w-10 mr-3 relative">
                            <img src="${track.album.images[0]?.url || ''}" 
                                 alt="${track.name}" 
                                 class="h-full w-full rounded">
                            <button class="absolute inset-0 flex items-center justify-center opacity-0 group-hover:opacity-100 bg-black bg-opacity-50">
                                <span class="material-icons-round text-white">play_arrow</span>
                            </button>
                        </div>
                        <div>
                            <div class="text-white font-medium">${track.name}</div>
                            <div class="text-gray-400 text-sm">${track.artists.map(a => a.name).join(', ')}</div>
                        </div>
                    </div>
                </td>
                <td class="px-4 py-3 text-right text-gray-400">${formatDuration(track.duration_ms)}</td>
            `;
            
            tr.addEventListener('click', () => playTrack(index));
            trackList.appendChild(tr);
        });
    }

    // Play a specific track
    function playTrack(trackIndex) {
        if (trackIndex < 0 || trackIndex >= tracks.length) return;
        
        currentTrack = trackIndex;
        const track = tracks[trackIndex];
        currentTrackId = track.id;
        
        fetch(`/play_track/${track.uri}`, { method: 'POST' })
            .then(() => {
                updateNowPlaying(track);
                highlightCurrentTrack();
            });
    }

    // Update now playing info
    function updateNowPlaying(track) {
        nowPlayingTitle.textContent = track.name;
        nowPlayingArtist.textContent = track.artists.map(a => a.name).join(', ');
        nowPlayingArt.src = track.album.images[0]?.url || '';
    }

    // Update progress bar
    function updateProgress(position, duration) {
        const progress = (position / duration) * 100;
        progressBar.style.width = `${progress}%`;
        currentTimeEl.textContent = formatMs(position);
        durationEl.textContent = formatMs(duration);
    }

    // Format milliseconds to MM:SS
    function formatMs(ms) {
        const seconds = Math.floor(ms / 1000);
        const minutes = Math.floor(seconds / 60);
        const remainingSeconds = seconds % 60;
        return `${minutes}:${remainingSeconds.toString().padStart(2, '0')}`;
    }

    // Format duration in milliseconds to MM:SS
    function formatDuration(ms) {
        const seconds = Math.floor(ms / 1000);
        const minutes = Math.floor(seconds / 60);
        const remainingSeconds = seconds % 60;
        return `${minutes}:${remainingSeconds.toString().padStart(2, '0')}`;
    }

    // Highlight current track in the list
    function highlightCurrentTrack() {
        document.querySelectorAll('.track-row').forEach((row, index) => {
            if (index === currentTrack) {
                row.classList.add('bg-gray-800');
                row.querySelector('td:first-child').innerHTML = 
                    `<span class="text-green-500">${index + 1}</span>`;
            } else {
                row.classList.remove('bg-gray-800');
                row.querySelector('td:first-child').textContent = index + 1;
            }
        });
    }

    // Set up event listeners
    function setupEventListeners() {
        // Play/Pause button
        playPauseButton.addEventListener('click', () => {
            if (isPlaying) {
                player.pause();
            } else {
                player.resume();
            }
            isPlaying = !isPlaying;
            updatePlayPauseIcon();
        });

        // Next track
        nextButton.addEventListener('click', () => {
            playTrack((currentTrack + 1) % tracks.length);
        });

        // Previous track
        prevButton.addEventListener('click', () => {
            playTrack((currentTrack - 1 + tracks.length) % tracks.length);
        });

        // Play button in header
        playButton.addEventListener('click', () => {
            if (tracks.length > 0) {
                playTrack(0);
            }
        });

        // Shuffle
        shuffleButton.addEventListener('click', () => {
            // Implement shuffle logic
            const shuffled = [...tracks].sort(() => Math.random() - 0.5);
            tracks = shuffled;
            renderTrackList();
            highlightCurrentTrack();
        });

        // Repeat
        let repeatMode = 'off'; // 'off', 'context', 'track'
        repeatButton.addEventListener('click', () => {
            const modes = ['off', 'context', 'track'];
            const currentIndex = modes.indexOf(repeatMode);
            repeatMode = modes[(currentIndex + 1) % modes.length];
            // Update UI to show current repeat mode
        });
    }

    // Update play/pause button icon
    function updatePlayPauseIcon() {
        const icon = playPauseButton.querySelector('span');
        icon.textContent = isPlaying ? 'pause' : 'play_arrow';
    }

    // Initialize the app
    init();
});