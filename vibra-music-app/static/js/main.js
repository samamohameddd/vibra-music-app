document.addEventListener('DOMContentLoaded', () => {
  const audio = document.getElementById('audio-player');
  const playPauseBtn = document.getElementById('play-pause-btn');
  const volumeSlider = document.getElementById('volume-slider');
  const volumeBtn = document.getElementById('volume-btn');
  const prevBtn = document.getElementById('prev-btn');
  const nextBtn = document.getElementById('next-btn');
  const shuffleBtn = document.getElementById('shuffle');
  const repeatBtn = document.getElementById('repeat-btn');

  // Play/pause
  if (playPauseBtn) {
    playPauseBtn.addEventListener('click', () => {
      if (audio.paused) {
        audio.play();
        playPauseBtn.ariaLabel = 'Pause';
        playPauseBtn.title = 'Pause';
        playPauseBtn.innerHTML = '<svg class="icon-pause" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M6 4h4v16H6zM14 4h4v16h-4z"></path></svg>';
      } else {
        audio.pause();
        playPauseBtn.ariaLabel = 'Play';
        playPauseBtn.title = 'Play';
        playPauseBtn.innerHTML = '<svg class="icon-play" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M5 3v18l15-9z"></path></svg>';
      }
    });
  }

  // Volume slider
  if (volumeSlider) {
    volumeSlider.addEventListener('input', () => {
      audio.volume = volumeSlider.value / 100;
    });
  }

  // Mute button
  if (volumeBtn) {
    volumeBtn.addEventListener('click', () => {
      audio.muted = !audio.muted;
      volumeSlider.value = audio.muted ? 0 : audio.volume * 100;
    });
  }

  // Prev/next/shuffle/repeat (stubbed; add queue logic later if needed)
  if (prevBtn) prevBtn.addEventListener('click', () => console.log('Previous track'));
  if (nextBtn) nextBtn.addEventListener('click', () => console.log('Next track'));
  if (shuffleBtn) shuffleBtn.addEventListener('click', () => console.log('Shuffle toggled'));
  if (repeatBtn) repeatBtn.addEventListener('click', () => console.log('Repeat toggled'));


  // Play individual tracks (from tracklist and search results)
  function setPlayPauseButton(isPlaying) {
    if (!playPauseBtn) return;
    if (isPlaying) {
      playPauseBtn.ariaLabel = 'Pause';
      playPauseBtn.title = 'Pause';
      playPauseBtn.innerHTML = '<svg class="icon-pause" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M6 4h4v16H6zM14 4h4v16h-4z"></path></svg>';
    } else {
      playPauseBtn.ariaLabel = 'Play';
      playPauseBtn.title = 'Play';
      playPauseBtn.innerHTML = '<svg class="icon-play" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M5 3v18l15-9z"></path></svg>';
    }
  }

  function playTrack(src) {
    if (audio.src !== location.origin + src && !src.startsWith('http')) {
      audio.src = src;
    } else if (audio.src !== src && src.startsWith('http')) {
      audio.src = src;
    }
    audio.play();
    setPlayPauseButton(true);
  }

  document.querySelectorAll('.play-track, .play-btn').forEach(btn => {
    btn.addEventListener('click', () => {
      const src = btn.dataset.src;
      if (src) playTrack(src);
    });
  });

  // Keep play/pause button in sync with audio events
  if (audio) {
    audio.addEventListener('play', () => setPlayPauseButton(true));
    audio.addEventListener('pause', () => setPlayPauseButton(false));
    audio.addEventListener('ended', () => setPlayPauseButton(false));
  }

  // Create playlist (from playlists.html)
  const createBtn = document.getElementById('create-playlist');
  if (createBtn) {
    createBtn.addEventListener('click', async () => {
      const name = document.getElementById('playlist-name').value;
      if (!name) return;
      const res = await fetch('/api/playlists', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ name })
      });
      if (res.ok) {
        location.reload(); // Refresh to show new playlist
      }
    });
  }

  // Add track to playlist (from tracklist.html)
  const addTrackBtn = document.getElementById('add-track-btn');
  if (addTrackBtn) {
    addTrackBtn.addEventListener('click', async () => {
      const title = document.getElementById('track-title').value;
      const artist = document.getElementById('track-artist').value;
      const album = document.getElementById('track-album').value;
      const playlistId = document.body.dataset.playlistId;
      if (!title || !artist) return;
      const res = await fetch(`/api/playlists/${playlistId}/tracks`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ title, artist, album })
      });
      if (res.ok) {
        location.reload(); // Refresh to show new track
      }
    });
  }

  // Search (restored original logic)
  const searchForm = document.getElementById('search-form');
  if (searchForm) {
    searchForm.addEventListener('submit', function(e) {
      e.preventDefault();
      const query = document.getElementById('search-input').value;
      fetch(`/api/search?q=${encodeURIComponent(query)}`)
        .then(response => response.json())
        .then(data => {
          const resultsDiv = document.getElementById('search-results');
          resultsDiv.innerHTML = '';
          if (data.length === 0) {
            resultsDiv.innerHTML = '<p>No results found.</p>';
          } else {
            data.forEach(track => {
              const card = document.createElement('div');
              card.className = 'track-card';
              card.innerHTML = `
                <div>
                  <strong>${track.title}</strong> - ${track.artist}<br>
                  <em>${track.album || ''}</em>
                </div>
                <audio controls src="/static/audio/${track.file_path}"></audio>
              `;
              resultsDiv.appendChild(card);
            });
          }
        });
    });
  }
});
  // Playlist creation (restored original logic)
  const createPlaylistBtn = document.getElementById('create-playlist-btn');
  if (createPlaylistBtn) {
    createPlaylistBtn.addEventListener('click', function() {
      const name = prompt('Enter playlist name:');
      if (!name) return;
      fetch('/api/playlists', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({ name })
      })
      .then(response => response.json())
      .then(data => {
        if (data.success) {
          location.reload();
        } else {
          alert('Failed to create playlist.');
        }
      });
    });
  }