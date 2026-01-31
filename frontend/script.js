// Navigate from index to dashboard
function startApp() {
  window.location.href = 'dashboard.html';
}

let lat = null, lng = null;
let recognition = null;

// ----- Get Location -----
function getLocation() {
  const el = document.getElementById('location');
  if (!el) return;
  if (!navigator.geolocation) {
    el.textContent = 'Geolocation is not supported by this browser.';
    return;
  }
  el.textContent = 'Getting location...';
  navigator.geolocation.getCurrentPosition(
    function (pos) {
      lat = pos.coords.latitude;
      lng = pos.coords.longitude;
      el.textContent = 'Location: ' + lat.toFixed(5) + ', ' + lng.toFixed(5);
    },
    function (err) {
      el.textContent = 'Error: ' + (err.message || 'Could not get location.');
    },
    { enableHighAccuracy: true, timeout: 10000, maximumAge: 0 }
  );
}

// ----- Risk Check -----
function checkRisk() {
  const lightEl = document.getElementById('light');
  const crowdEl = document.getElementById('crowd');
  const crimeEl = document.getElementById('crime');
  const resultEl = document.getElementById('result');
  if (!lightEl || !crowdEl || !crimeEl || !resultEl) return;

  const light = parseFloat(lightEl.value) || 0.5;
  const crowd = parseFloat(crowdEl.value) || 0.5;
  const crime = parseFloat(crimeEl.value) || 0.5;

  resultEl.textContent = 'Checking...';
  fetch('http://127.0.0.1:5000/predict', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ light, crowd, crime })
  })
    .then(function (r) { return r.json(); })
    .then(function (d) {
      if (d.error) {
        resultEl.textContent = 'Error: ' + d.error;
        return;
      }
      resultEl.textContent = (d.risk ? '⚠ Unsafe' : '✅ Safe') + (d.message ? ' — ' + d.message : '');
    })
    .catch(function () {
      resultEl.textContent = 'Error: Could not reach server.';
    });
}

// ----- SOS -----
function sendSOS() {
  if (lat == null || lng == null) {
    alert('Please tap "📍 Get Location" first and allow location access.');
    return;
  }
  fetch('http://127.0.0.1:5000/sos', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ lat, lng })
  })
    .then(function (r) { return r.json(); })
    .then(function (d) {
      if (d.error) alert('SOS error: ' + d.error);
      else alert('SOS sent. Emergency contacts notified.');
    })
    .catch(function () {
      alert('SOS could not reach server. Try again.');
    });
}

// ----- Voice SOS -----
function startVoice() {
  const SpeechRecognitionAPI = window.SpeechRecognition || window.webkitSpeechRecognition;
  if (!SpeechRecognitionAPI) {
    alert('Voice recognition is not supported in this browser.');
    return;
  }
  const voiceEl = document.getElementById('voice');
  if (recognition) {
    try { recognition.stop(); } catch (e) {}
  }
  recognition = new SpeechRecognitionAPI();
  recognition.continuous = true;
  recognition.interimResults = false;
  recognition.lang = 'en-US';
  recognition.onresult = function (e) {
    const text = e.results[e.results.length - 1][0].transcript;
    if (voiceEl) voiceEl.textContent = 'Heard: ' + text;
    const t = text.toLowerCase();
    if (t.includes('help') || t.includes('save me') || t.includes('sos')) {
      sendSOS();
    }
  };
  recognition.onerror = function (e) {
    if (voiceEl) voiceEl.textContent = 'Voice: ' + (e.error || 'Error');
  };
  recognition.onend = function () {
    if (voiceEl && !voiceEl.textContent) voiceEl.textContent = 'Voice ended.';
  };
  try {
    recognition.start();
    if (voiceEl) voiceEl.textContent = 'Listening... Say "help" or "save me" for SOS.';
  } catch (err) {
    if (voiceEl) voiceEl.textContent = 'Could not start: ' + (err.message || 'unknown');
  }
}

// ----- Fake Call -----
function fakeCall() {
  const ring = document.getElementById('ring');
  if (!ring) {
    alert('Audio element not found.');
    return;
  }
  ring.currentTime = 0;
  ring.play().then(function () {
    alert('Incoming call: Mom');
  }).catch(function (e) {
    alert('Could not play ringtone. Try allowing audio or use another browser.');
  });
}

// ----- Evidence / Camera -----
function startVideo() {
  const video = document.getElementById('video');
  if (!video) return;
  if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
    alert('Camera is not supported in this browser.');
    return;
  }
  navigator.mediaDevices.getUserMedia({ video: true, audio: true })
    .then(function (stream) {
      video.srcObject = stream;
      video._stream = stream;
    })
    .catch(function (err) {
      alert('Camera error: ' + (err.message || 'Permission denied or not available.'));
    });
}

function stopVideo() {
  const video = document.getElementById('video');
  if (!video) return;
  if (video._stream) {
    video._stream.getTracks().forEach(function (t) { t.stop(); });
    video._stream = null;
  }
  video.srcObject = null;
}

// ----- AI Assistant -----
function sendChat() {
  const msgEl = document.getElementById('msg');
  const replyEl = document.getElementById('reply');
  if (!msgEl || !replyEl) return;
  const msg = (msgEl.value || '').trim();
  if (!msg) {
    replyEl.textContent = 'Please type a message.';
    return;
  }
  replyEl.textContent = '...';
  msgEl.value = '';
  fetch('http://127.0.0.1:5000/chat', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ msg })
  })
    .then(function (r) { return r.json(); })
    .then(function (d) {
      if (d.error) replyEl.textContent = 'Error: ' + d.error;
      else replyEl.textContent = d.reply || '(no reply)';
    })
    .catch(function () {
      replyEl.textContent = 'Could not reach server.';
    });
}
