import { useState, useRef, useEffect } from 'react';
import './App.css';

function App() {
  const videoRef = useRef(null);
  const audioRef = useRef(null);
  const mediaRecorderRef = useRef(null);
  const fileInputRef = useRef(null);

  const [mode, setMode] = useState('webcam');
  const [personality, setPersonality] = useState('savage');
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [listening, setListening] = useState(false);
  const [speaking, setSpeaking] = useState(false);
  const [preview, setPreview] = useState(null);
  const [cameraError, setCameraError] = useState('');

  const startCamera = async () => {
    try {
      setCameraError('');
      const stream = await navigator.mediaDevices.getUserMedia({ video: { facingMode: 'user' } });
      if (videoRef.current) videoRef.current.srcObject = stream;
    } catch (err) {
      setCameraError('Camera access denied.');
    }
  };

  useEffect(() => {
    if (mode === 'webcam') startCamera();
    return () => {
      if (videoRef.current?.srcObject) {
        videoRef.current.srcObject.getTracks().forEach(t => t.stop());
      }
    };
  }, [mode]);

  const speakText = async (text) => {
    if (!text) return;
    setSpeaking(true);
    try {
      const formData = new FormData();
      formData.append('text', text);
      formData.append('voice', 'en-US-AriaNeural');
      const res = await fetch('http://127.0.0.1:8000/speak', { method: 'POST', body: formData });
      const blob = await res.blob();
      const url = URL.createObjectURL(blob);
      if (audioRef.current) {
        audioRef.current.src = url;
        audioRef.current.onended = () => setSpeaking(false);
        audioRef.current.play();
      }
    } catch (err) {
      setSpeaking(false);
    }
  };

  const analyze = async (imageBlob) => {
    setLoading(true);
    setResult(null);
    const formData = new FormData();
    formData.append('image', imageBlob, 'outfit.jpg');
    formData.append('personality', personality);
    formData.append('occasion', 'casual');

    try {
      const res = await fetch('http://127.0.0.1:8000/analyze', { method: 'POST', body: formData });
      const data = await res.json();
      setResult(data);
      speakText(data.ai_response);
    } catch (err) {
      alert('Error: ' + err);
    }
    setLoading(false);
  };

  const startListening = async () => {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      const recorder = new MediaRecorder(stream);
      mediaRecorderRef.current = recorder;
      const chunks = [];
      recorder.ondataavailable = (e) => chunks.push(e.data);
      recorder.onstop = async () => {
        const blob = new Blob(chunks, { type: 'audio/webm' });
        const formData = new FormData();
        formData.append('audio', blob, 'question.webm');
        formData.append('personality', personality);
        try {
          const res = await fetch('http://127.0.0.1:8000/ask', { method: 'POST', body: formData });
          const data = await res.json();
          setResult(prev => ({ ...prev, ai_response: data.response }));
          speakText(data.response);
        } catch (err) {}
      };
      recorder.start();
      setListening(true);
    } catch (err) {
      alert('Microphone needed');
    }
  };

  const stopListening = () => {
    if (mediaRecorderRef.current && listening) {
      mediaRecorderRef.current.stop();
      setListening(false);
    }
  };

  const captureWebcam = () => {
    const video = videoRef.current;
    if (!video?.videoWidth) return;
    const canvas = document.createElement('canvas');
    canvas.width = video.videoWidth;
    canvas.height = video.videoHeight;
    canvas.getContext('2d').drawImage(video, 0, 0);
    canvas.toBlob(blob => analyze(blob), 'image/jpeg', 0.9);
  };

  const handleUpload = (e) => {
    const file = e.target.files[0];
    if (file) {
      setPreview(URL.createObjectURL(file));
      analyze(file);
    }
  };

  // Extract short key points
  const keyPoints = result?.ai_response
    ? result.ai_response.split('\n').filter(line => line.trim().startsWith('-') || line.trim().startsWith('•') || line.trim().match(/^\d+\./)).slice(0, 4)
    : [];

  return (
    <div className="app">
      <audio ref={audioRef} />

      <div className="camera-panel">
        {mode === 'webcam' ? (
          <>
            <video ref={videoRef} autoPlay playsInline muted className="preview" />
            {cameraError && <div className="error">{cameraError}</div>}
            <div className="controls">
              <button onClick={() => setMode('upload')}>Upload</button>
              <button className="primary" onClick={captureWebcam}>Analyze</button>
            </div>
          </>
        ) : (
          <>
            <input type="file" accept="image/*" ref={fileInputRef} onChange={handleUpload} style={{ display: 'none' }} />
            {preview ? <img src={preview} className="preview" alt="preview" /> : (
              <div className="preview placeholder" onClick={() => fileInputRef.current.click()}>Click to upload</div>
            )}
            <div className="controls">
              <button onClick={() => { setMode('webcam'); setPreview(null); }}>Webcam</button>
              <button className="primary" onClick={() => fileInputRef.current.click()}>Choose Image</button>
            </div>
          </>
        )}
      </div>

      <div className="results-panel">
        <div className="brand">Modex</div>
        <div className="subtitle">AI Fashion Stylist</div>

        <select value={personality} onChange={e => setPersonality(e.target.value)}>
          <option value="savage">Savage</option>
          <option value="professional">Professional</option>
          <option value="best_friend">Best Friend</option>
          <option value="fashion_judge">Fashion Judge</option>
        </select>

        {/* Glowing Speaker Orb */}
        <div className={`orb ${speaking ? 'active' : ''}`}>
          <div className="orb-ring"></div>
          <div className="orb-ring delay"></div>
          <div className="orb-core">
            <div className="dot left"></div>
            <div className="dot right"></div>
          </div>
        </div>
        <div className="avatar-name">Modex AI</div>

        {loading && <div className="loading">Analyzing...</div>}

        {result && (
          <>
            <div className="score-box">
              <div className="score-number">{result.score?.overall || '--'}</div>
              <div className="score-label">SCORE</div>
            </div>

            <div className="section-title">KEY POINTS</div>
            <ul className="key-points">
              {keyPoints.length > 0 ? keyPoints.map((p, i) => <li key={i}>{p.replace(/^[-•\d.]+\s*/, '')}</li>) : (
                <li>Improve color balance</li>
              )}
            </ul>

            <button
              className="speak-btn"
              onMouseDown={startListening}
              onMouseUp={stopListening}
              onTouchStart={startListening}
              onTouchEnd={stopListening}
            >
              {listening ? 'Listening...' : 'Hold to Talk'}
            </button>
          </>
        )}

        {!loading && !result && <div className="empty-state">Analyze an outfit</div>}
      </div>
    </div>
  );
}

export default App;