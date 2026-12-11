import { useEffect, useMemo, useRef, useState, type CSSProperties } from 'react';
import { createRoot } from 'react-dom/client';
import './style.css';

type Step = { idx: number; distance_km: number; duration_min: number; mean_speed_kmh: number; bearing_deg: number; turn_deg: number; goal_bearing_deg: number; way_points: number[] };
type Route = { route_id: string; distance_km: number; duration_min: number; co2_kg_estimate: number; co2_method: string; geometry: number[][]; steps: Step[]; model_score: number; selected_by_model: boolean };
type SpikeWindow = { step_idx: number; counts: Record<string, number>; times_ms: Record<string, number[]>; unit_indices: Record<string, number[]> };
type Scenario = { scenario_id: string; retrieved_at: string; model: { name: string; description: string }; routes: Route[]; selection: { model_route_id: string; tie_within_2pct: boolean; margin_pct_to_second: number | null }; baselines: Record<string, string | { seed: number; route_id: string }>; agreement: Record<string, boolean>; excess_vs_best_pct: { distance: number | null; duration: number | null; co2_estimate: number | null }; spikes: { classes: string[]; per_route: Record<string, SpikeWindow[]> } };

const routeColors = ['#56c2f4', '#bd9aff', '#ffbf66', '#72d6c5'];

export function App() {
  const [list, setList] = useState<{ scenario_id: string }[]>([]);
  const [data, setData] = useState<Scenario | null>(null);
  const [error, setError] = useState('');
  const [godotAvailable, setGodotAvailable] = useState(false);

  useEffect(() => {
    fetch('/api/scenarios')
      .then((response) => { if (!response.ok) throw new Error('Scenario API unavailable'); return response.json(); })
      .then(async (rows: { scenario_id: string }[]) => {
        setList(rows);
        const initial = rows.find((item) => item.scenario_id === 'ATLAS_KAGITHANE_MECIDIYEKOY')
          || rows.find((item) => item.scenario_id === 'KAGITHANE_MECIDIYEKOY') || rows[0];
        if (initial) {
          const response = await fetch(`/api/scenarios/${initial.scenario_id}`);
          if (!response.ok) throw new Error('Could not load the selected scenario');
          setData(await response.json());
        }
      })
      .catch(() => setError('Saved scenario API unavailable. Start the local FastAPI backend to load the real ORS snapshots.'));

    fetch('/godot/export-manifest.json').then((response) => setGodotAvailable(response.ok)).catch(() => setGodotAvailable(false));
  }, []);

  const selected = useMemo(() => data?.routes.find((route) => route.route_id === data.selection.model_route_id), [data]);

  async function choose(id: string) {
    setError('');
    try {
      const response = await fetch(`/api/scenarios/${id}`);
      if (!response.ok) throw new Error('Scenario could not be loaded');
      setData(await response.json());
    } catch {
      setError(`Could not load scenario: ${id}`);
    }
  }

    return <>
    <main id="top">
      <div className="pageIntro">
        <div><p className="eyebrow">M2-v2 · SINGLE SCENARIO VIEW</p><h1>Route selection dashboard</h1><p>3D fruit-fly neuron reconstruction, route selection, and baseline comparisons.</p></div>
        {data && <label className="picker">Scenario<select aria-label="Choose saved route scenario" value={data.scenario_id} onChange={(event) => void choose(event.target.value)}>{list.map((item) => <option value={item.scenario_id} key={item.scenario_id}>{item.scenario_id.replaceAll('_', ' ')}</option>)}</select></label>}
      </div>

      <details className="modelnote"><summary>What this model does</summary><p>{data?.model.description || 'M2-v2 is an exploratory deterministic LIF spiking prototype. It has nine named neuron-class populations. hΔB is recorded in parallel and does not contribute to the decision score. Distance and CO₂ are evaluation measures, not score inputs. The model is not biologically validated.'}</p></details>
      {error && <p className="notice">{error}</p>}
      {!data ? <section className="panel loading">Loading saved route snapshots…</section> : <>
        <div className="heroGrid">
          <section id="simulation" className="panel simPanel">
            <Panel icon="⌖" title="Simulation" sub={godotAvailable && data.scenario_id === 'ATLAS_KAGITHANE_MECIDIYEKOY' ? 'Kağıthane 3D · Atlas Üniversitesi → Mecidiyeköy' : '3D route visualisation · Visualisation only'} />
            <div className="mapStage">{godotAvailable && data.scenario_id === 'ATLAS_KAGITHANE_MECIDIYEKOY' ? <iframe className="godotFrame" src="/godot/index.html?v=20261211-220522" title="Kağıthane 3D route visualization" allow="fullscreen" /> : <><RouteMap routes={data.routes} /><span className="mapTag">{data.scenario_id === 'ATLAS_KAGITHANE_MECIDIYEKOY' ? '3D Web build not exported · route map fallback' : 'OpenRouteService · OpenStreetMap'}</span></>}</div>
            <div className="mapFooter"><div className="legend">{data.routes.map((route, index) => <span key={route.route_id}><i style={{ background: routeColors[index % routeColors.length] }} />{route.route_id}{route.selected_by_model ? ' · M2' : ''}</span>)}</div><small>Retrieved {new Date(data.retrieved_at).toLocaleString()}</small></div>
          </section>

          <section id="connectome" className="panel connectomePanel">
            <Panel icon="✳" title="3D Fly Connectome" sub="94,032 neuron coordinates · WebGL" />
            <ConnectomeViewer />
            <div className="connectomeLegend">
              <span><i className="connectomeDot sensory" /> Sensory</span>
              <span><i className="connectomeDot central" /> Central / other</span>
              <span><i className="connectomeDot motor" /> Motor</span>
            </div>
            <p className="compactNote">Real neuron coordinates · quieter point rendering · drag to explore</p>
          </section>

          <section id="pathways" className="panel pathwayPanel">
            <Panel icon="⌘" title="Neural Pathway" sub="SNN populations & verified class-level edges" />
            <PathwayNetwork spikeWindows={data.spikes.per_route[data.selection.model_route_id] ?? []} />
          </section>
        </div>

        <div className="bottomGrid" id="routes">
          <section className="panel decision"><Panel icon="◎" title="Route selection" sub="M2 decision output" /><div className="decisionCard"><span className="decisionMark">M2</span><div><b>Selected route: {data.selection.model_route_id}</b><small>Exploratory output · not a quality claim</small></div></div>{data.selection.tie_within_2pct ? <p className="notice">Difference within 2% — not a reliable preference. Route ID is the tie-break.</p> : <p className="footnote">Score margin to next route: {data.selection.margin_pct_to_second?.toFixed(2) ?? '—'}%</p>}<div className="score"><span>M2 route score</span><b>{selected?.model_score.toFixed(6) ?? '—'}</b></div></section>
          <section className="panel overviewPanel"><Panel icon="▤" title="Route overview" sub="Candidate routes and evaluation measures" />
            <div className="overviewMetrics">{selected && <><Metric label="Selected distance" value={`${selected.distance_km.toFixed(2)} km`} /><Metric label="Duration" value={`${selected.duration_min.toFixed(2)} min`} /><Metric label="Estimated CO₂" value={`${selected.co2_kg_estimate.toFixed(3)} kg`} /></>}</div>
            <div className="tableWrap"><table><thead><tr><th>Route</th><th>Distance km</th><th>Duration min</th><th>Estimated CO₂ kg</th><th>Score</th></tr></thead><tbody>{data.routes.map((route, index) => <tr key={route.route_id}><th><i className="routeDot" style={{ background: routeColors[index % routeColors.length] }} />{route.route_id}{route.selected_by_model ? ' · M2' : ''}</th><td>{route.distance_km.toFixed(2)}</td><td>{route.duration_min.toFixed(2)}</td><td>{route.co2_kg_estimate.toFixed(3)}</td><td>{route.model_score.toFixed(5)}</td></tr>)}</tbody></table></div>
            <p className="footnote">CO₂ estimate method: {data.routes[0]?.co2_method}. Distance and CO₂ are evaluation measures, not SNN score inputs.</p>
          </section>
        </div>
      </>}
    </main>
  </>;
}

function Panel({ icon, title, sub }: { icon: string; title: string; sub?: string }) { return <div className="panelTitle"><span>{icon}</span><div><h2>{title}</h2>{sub && <small>{sub}</small>}</div></div>; }
function Metric({ label, value }: { label: string; value: string }) { return <div className="metric"><span>{label}</span><b>{value}</b></div>; }

function RouteMap({ routes }: { routes: Route[] }) {
  const points = routes.flatMap((route) => route.geometry);
  if (!points.length) return <div className="emptyMap">No route geometry available.</div>;
  const minX = Math.min(...points.map((point) => point[0]));
  const maxX = Math.max(...points.map((point) => point[0]));
  const minY = Math.min(...points.map((point) => point[1]));
  const maxY = Math.max(...points.map((point) => point[1]));
  const latitude = ((minY + maxY) / 2) * Math.PI / 180;
  const width = Math.max((maxX - minX) * Math.cos(latitude), 1e-8);
  const height = Math.max(maxY - minY, 1e-8);
  const scale = Math.min(740 / width, 380 / height);
  const left = (800 - width * scale) / 2;
  const top = (440 - height * scale) / 2;
  const xy = (point: number[]) => `${left + (point[0] - minX) * Math.cos(latitude) * scale},${top + (maxY - point[1]) * scale}`;
  return <svg className="routeMap" viewBox="0 0 800 440" role="img" aria-label="Route geometry plot, not a street map"><defs><pattern id="grid" width="32" height="32" patternUnits="userSpaceOnUse"><path d="M32 0H0V32" fill="none" stroke="#ffffff0b" /></pattern></defs><rect width="800" height="440" fill="url(#grid)" />{routes.map((route, index) => <polyline key={route.route_id} points={route.geometry.map(xy).join(' ')} fill="none" stroke={routeColors[index % routeColors.length]} strokeWidth={route.selected_by_model ? 5 : 3} strokeDasharray={index === 1 ? '10 7' : index === 2 ? '3 6' : undefined} strokeLinecap="round" strokeLinejoin="round" />)}{routes[0]?.geometry.length > 1 && <><circle cx={xy(routes[0].geometry[0]).split(',')[0]} cy={xy(routes[0].geometry[0]).split(',')[1]} r="8" fill="#f2f5ff" stroke="#15213a" strokeWidth="4" /><circle cx={xy(routes[0].geometry.at(-1)!).split(',')[0]} cy={xy(routes[0].geometry.at(-1)!).split(',')[1]} r="8" fill="#15213a" stroke="#f2f5ff" strokeWidth="3" /></>}</svg>;
}

function ConnectomeViewer() {
  const canvasRef = useRef<HTMLCanvasElement | null>(null);
  const [status, setStatus] = useState('Loading neuron coordinates…');
  const [count, setCount] = useState(0);
  const [autoRotate, setAutoRotate] = useState(true);
  const autoRotateRef = useRef(true);

  useEffect(() => { autoRotateRef.current = autoRotate; }, [autoRotate]);

  useEffect(() => {
    const canvas = canvasRef.current as HTMLCanvasElement | null;
    if (!canvas) return;
    const viewCanvas: HTMLCanvasElement = canvas;
    let gl: WebGLRenderingContext | null = null;
    let animation = 0;
    let disposed = false;
    let program: WebGLProgram | null = null;
    let positionBuffer: WebGLBuffer | null = null;
    let colorBuffer: WebGLBuffer | null = null;
    let rotX = -0.16;
    let rotY = 0.2;
    let zoom = 1;
    let drag: { x: number; y: number } | null = null;
    let last = 0;
    let pointCount = 0;

    const vertexSource = `
      attribute vec3 aPosition;
      attribute vec3 aColor;
      uniform mat4 uMatrix;
      uniform float uPointSize;
      uniform float uTime;
      varying vec3 vColor;
      void main() {
        vec4 p = uMatrix * vec4(aPosition, 1.0);
        gl_Position = p;
        float depth = max(0.35, 1.5 - p.z);
        gl_PointSize = clamp(uPointSize / depth, 1.0, 3.2);
        vColor = aColor;
      }
    `;
    const fragmentSource = `
      precision mediump float;
      varying vec3 vColor;
      void main() {
        vec2 p = gl_PointCoord - vec2(0.5);
        float d = dot(p, p);
        if (d > 0.25) discard;
        float alpha = 1.0 - smoothstep(0.08, 0.25, d);
        gl_FragColor = vec4(vColor, alpha * 0.76);
      }
    `;
    const compile = (type: number, source: string) => {
      const shader = gl!.createShader(type);
      if (!shader) throw new Error('Could not create WebGL shader');
      gl!.shaderSource(shader, source);
      gl!.compileShader(shader);
      if (!gl!.getShaderParameter(shader, gl!.COMPILE_STATUS)) throw new Error(gl!.getShaderInfoLog(shader) || 'Shader compilation failed');
      return shader;
    };
    const matrix = (width: number, height: number) => {
      const f = 1 / Math.tan(0.38);
      const aspect = width / Math.max(1, height);
      const near = 0.1, far = 20;
      const projection = [f / aspect, 0, 0, 0, 0, f, 0, 0, 0, 0, (far + near) / (near - far), -1, 0, 0, (2 * far * near) / (near - far), 0];
      const cX = Math.cos(rotX), sX = Math.sin(rotX), cY = Math.cos(rotY), sY = Math.sin(rotY);
      const distance = -2.4 / zoom;
      const rotation = [cY, sX * sY, -cX * sY, 0, 0, cX, sX, 0, sY, -sX * cY, cX * cY, 0, 0, 0, distance, 1];
      const out = new Float32Array(16);
      for (let i = 0; i < 4; i++) for (let j = 0; j < 4; j++) {
        let value = 0;
        for (let k = 0; k < 4; k++) value += rotation[i * 4 + k] * projection[k * 4 + j];
        out[i * 4 + j] = value;
      }
      return out;
    };

    const onDown = (event: PointerEvent) => {
      drag = { x: event.clientX, y: event.clientY };
      viewCanvas.setPointerCapture(event.pointerId);
    };
    const onMove = (event: PointerEvent) => {
      if (!drag) return;
      rotY += (event.clientX - drag.x) * 0.008;
      rotX = Math.max(-1.35, Math.min(1.35, rotX + (event.clientY - drag.y) * 0.008));
      drag = { x: event.clientX, y: event.clientY };
    };
    const onUp = () => { drag = null; };
    const onWheel = (event: WheelEvent) => {
      event.preventDefault();
      zoom = Math.max(0.55, Math.min(3.2, zoom * (event.deltaY < 0 ? 1.08 : 0.925)));
    };
    viewCanvas.addEventListener('pointerdown', onDown);
    viewCanvas.addEventListener('pointermove', onMove);
    viewCanvas.addEventListener('pointerup', onUp);
    viewCanvas.addEventListener('pointercancel', onUp);
    viewCanvas.addEventListener('wheel', onWheel, { passive: false });

    async function initialize() {
      try {
        gl = viewCanvas.getContext('webgl', { antialias: true, alpha: false, powerPreference: 'high-performance' });
        if (!gl) throw new Error('WebGL is not available in this browser.');
        const response = await fetch('/neurons.bin', { cache: 'force-cache' });
        if (!response.ok) throw new Error('Could not load /neurons.bin');
        const buffer = await response.arrayBuffer();
        if (buffer.byteLength < 4) throw new Error('Neuron data file is incomplete.');
        const view = new DataView(buffer);
        const n = view.getUint32(0, true);
        const expected = 4 + n * 8;
        if (n < 1 || buffer.byteLength !== expected) throw new Error(`Unexpected neuron binary layout (${buffer.byteLength} bytes; expected ${expected}).`);
        const rawPositions = new Int16Array(buffer, 4, n * 3);
        const groups = new Uint8Array(buffer, 4 + n * 6, n);
        const roles = new Uint8Array(buffer, 4 + n * 7, n);
        const positions = new Float32Array(n * 3);
        const colors = new Float32Array(n * 3);
        const palette = [
          [0.25, 0.48, 0.70], [0.76, 0.56, 0.27], [0.70, 0.34, 0.31],
          [0.57, 0.38, 0.68], [0.28, 0.62, 0.55], [0.42, 0.50, 0.69],
        ];
        for (let i = 0; i < n; i++) {
          positions[i * 3] = rawPositions[i * 3] / 32767;
          positions[i * 3 + 1] = rawPositions[i * 3 + 1] / 32767;
          positions[i * 3 + 2] = rawPositions[i * 3 + 2] / 32767;
          const color = roles[i] === 1 ? [0.43, 0.70, 0.59] : roles[i] === 2 ? [0.72, 0.38, 0.34] : (palette[groups[i]] || palette[5]);
          colors.set(color, i * 3);
        }
        const vertex = compile(gl.VERTEX_SHADER, vertexSource);
        const fragment = compile(gl.FRAGMENT_SHADER, fragmentSource);
        program = gl.createProgram();
        if (!program) throw new Error('Could not create WebGL program');
        gl.attachShader(program, vertex);
        gl.attachShader(program, fragment);
        gl.linkProgram(program);
        if (!gl.getProgramParameter(program, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(program) || 'WebGL program link failed');
        gl.useProgram(program);
        positionBuffer = gl.createBuffer();
        colorBuffer = gl.createBuffer();
        if (!positionBuffer || !colorBuffer) throw new Error('Could not create WebGL buffers');
        gl.bindBuffer(gl.ARRAY_BUFFER, positionBuffer);
        gl.bufferData(gl.ARRAY_BUFFER, positions, gl.STATIC_DRAW);
        const positionLocation = gl.getAttribLocation(program, 'aPosition');
        gl.enableVertexAttribArray(positionLocation);
        gl.vertexAttribPointer(positionLocation, 3, gl.FLOAT, false, 0, 0);
        gl.bindBuffer(gl.ARRAY_BUFFER, colorBuffer);
        gl.bufferData(gl.ARRAY_BUFFER, colors, gl.STATIC_DRAW);
        const colorLocation = gl.getAttribLocation(program, 'aColor');
        gl.enableVertexAttribArray(colorLocation);
        gl.vertexAttribPointer(colorLocation, 3, gl.FLOAT, false, 0, 0);
        gl.enable(gl.BLEND);
        gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA);
        gl.enable(gl.DEPTH_TEST);
        pointCount = n;
        setCount(n);
        setStatus('LIVE · AUTO-ROTATING');
        const render = (now: number) => {
          if (disposed || !gl || !program) return;
          const dt = Math.min(50, now - (last || now));
          last = now;
          if (autoRotateRef.current) rotY += dt * 0.00012;
          const dpr = Math.min(window.devicePixelRatio || 1, 2);
          const width = Math.max(1, Math.floor(viewCanvas.clientWidth * dpr));
          const height = Math.max(1, Math.floor(viewCanvas.clientHeight * dpr));
          if (viewCanvas.width !== width || viewCanvas.height !== height) { viewCanvas.width = width; viewCanvas.height = height; }
          gl.viewport(0, 0, width, height);
          gl.clearColor(0.012, 0.022, 0.045, 1);
          gl.clear(gl.COLOR_BUFFER_BIT);
          gl.useProgram(program);
          gl.uniformMatrix4fv(gl.getUniformLocation(program, 'uMatrix'), false, matrix(width, height));
          gl.uniform1f(gl.getUniformLocation(program, 'uPointSize'), Math.max(1.15, dpr * 1.45));
          gl.uniform1f(gl.getUniformLocation(program, 'uTime'), now * 0.001);
          gl.drawArrays(gl.POINTS, 0, pointCount);
          animation = window.requestAnimationFrame(render);
        };
        animation = window.requestAnimationFrame(render);
      } catch (error) {
        setStatus(error instanceof Error ? error.message : 'Connectome could not be loaded.');
      }
    }
    void initialize();
    return () => {
      disposed = true;
      window.cancelAnimationFrame(animation);
      viewCanvas.removeEventListener('pointerdown', onDown);
      viewCanvas.removeEventListener('pointermove', onMove);
      viewCanvas.removeEventListener('pointerup', onUp);
      viewCanvas.removeEventListener('pointercancel', onUp);
      viewCanvas.removeEventListener('wheel', onWheel);
      if (gl) {
        if (positionBuffer) gl.deleteBuffer(positionBuffer);
        if (colorBuffer) gl.deleteBuffer(colorBuffer);
        if (program) gl.deleteProgram(program);
      }
    };
  }, []);

  return <div className="connectomeVisual">
    <canvas ref={canvasRef} aria-label="Interactive 3D point-cloud view of 94,032 Drosophila neurons" />
    <div className="connectomeHud"><span className="liveDot" />{status}<b>{count.toLocaleString()} neurons</b></div>
    <div className="connectomeControls"><button type="button" onClick={() => setAutoRotate((value) => !value)}>{autoRotate ? 'Pause rotation' : 'Resume rotation'}</button><span>Drag to rotate · Scroll to zoom</span></div>
  </div>;
}

function PathwayNetwork({ spikeWindows }: { spikeWindows: SpikeWindow[] }) {
  const classes = [
    { id: 'E-PG', color: '#7596df', description: 'Heading representation' },
    { id: 'P-EN', color: '#4caeaa', description: 'Heading update' },
    { id: 'Delta7', color: '#a78acb', description: 'Central-complex inhibition' },
    { id: 'FC2', color: '#c69d5c', description: 'Steering-related input' },
    { id: 'hDeltaB', color: '#58a5b5', description: 'Parallel pathway' },
    { id: 'PFL3', color: '#cf8068', description: 'Descending steering' },
    { id: 'PFL2', color: '#bd78a0', description: 'Descending pathway' },
    { id: 'DNa02', color: '#8ead69', description: 'Descending output' },
    { id: 'DNa03', color: '#b6a45f', description: 'Descending output' },
  ];
  const totals = new Map<string, number>();
  for (const window of spikeWindows) for (const [name, count] of Object.entries(window.counts ?? {})) totals.set(name, (totals.get(name) ?? 0) + count);
  const maxCount = Math.max(1, ...totals.values());
  const edges = [
    { from: 'E-PG', to: 'PFL3', count: 1182 }, { from: 'FC2', to: 'PFL3', count: 7690 },
    { from: 'P-EN', to: 'hDeltaB', count: 24522 }, { from: 'hDeltaB', to: 'PFL3', count: 32 },
    { from: 'PFL3', to: 'DNa02', count: 736 }, { from: 'PFL3', to: 'DNa03', count: 468 },
    { from: 'PFL2', to: 'DNa03', count: 1571 }, { from: 'DNa03', to: 'DNa02', count: 552 },
  ];
  return <div className="pathwayExplorer">
    <div className="populationLegend">
      {classes.map((item) => {
        const count = totals.get(item.id) ?? 0;
        const active = count > 0;
        return <div key={item.id} className={`populationChip ${active ? 'isActive' : ''}`} style={{ '--population-color': item.color, '--pulse-strength': `${0.45 + 0.55 * count / maxCount}` } as CSSProperties} title={item.description}>
          <i /> <span>{item.id}</span><b>{count.toLocaleString()}</b>
        </div>;
      })}
    </div>
    <div className="edgeListHeading"><b>Pathway connections</b><small>Class-level edge counts</small></div>
    <div className="edgeList">{edges.map((edge) => <div className="edgeRow" key={`${edge.from}-${edge.to}`}><span>{edge.from}</span><i>→</i><span>{edge.to}</span><b>{edge.count.toLocaleString()}</b></div>)}</div>
  </div>;
}

const root = document.getElementById('root');
if (root) createRoot(root).render(<App />);
