const svgContainer = document.getElementById('svg-container');
const floorSelect = document.getElementById('floor-select');
const btnUseLocation = document.getElementById('btn-use-location');
const btnSetStart = document.getElementById('btn-set-start');

let userPos = { x: 5, y: 55 };
let setStartArmed = false;
let walkerAnim = { raf: 0 };
let grid = null; // walkable grid for current floor
const GRID_W = 50, GRID_H = 30;

const ELEVATOR_POS = { 1:{x:50,y:55}, 2:{x:50,y:55}, 3:{x:50,y:55}, 4:{x:50,y:55}, 5:{x:50,y:55} };

function currentFloor(){ return parseInt(floorSelect?.value || '1', 10); }
function ensureSvg(){ return svgContainer?.querySelector('svg') || null; }

async function loadFloorSvg(floor){
	if(!svgContainer) return;
	svgContainer.innerHTML = '<div class="meta">Loading floor map…</div>';
	try{
		const res = await fetch(`/static/maps/floor${floor}.svg`);
		if(!res.ok) throw new Error('Map not found');
		const svgText = await res.text();
		svgContainer.innerHTML = svgText;
		const svg = ensureSvg();
		svg?.classList.add('fade-in');
		buildWalkGrid();
		placeUserMarker();
		attachSvgClickForStart();
	} catch(err){
		svgContainer.innerHTML = `<div class="meta">${err.message}</div>`;
	}
}

function buildWalkGrid(){
	const svg = ensureSvg(); if(!svg){ grid = null; return; }
	const vb = svg.viewBox.baseVal;
	const cells = Array.from({length: GRID_H}, ()=> Array(GRID_W).fill(true));
	const rects = [...svg.querySelectorAll('rect')];
	for(const r of rects){
		const x = parseFloat(r.getAttribute('x')||'0');
		const y = parseFloat(r.getAttribute('y')||'0');
		const w = parseFloat(r.getAttribute('width')||'0');
		const h = parseFloat(r.getAttribute('height')||'0');
		// Skip outer border by detecting large rect near edges
		if(w > vb.width*0.9 && h > vb.height*0.9) continue;
		const left = (x - vb.x) / vb.width * GRID_W;
		const top = (y - vb.y) / vb.height * GRID_H;
		const right = (x + w - vb.x) / vb.width * GRID_W;
		const bottom = (y + h - vb.y) / vb.height * GRID_H;
		for(let gy = Math.max(0, Math.floor(top)); gy < Math.min(GRID_H, Math.ceil(bottom)); gy++){
			for(let gx = Math.max(0, Math.floor(left)); gx < Math.min(GRID_W, Math.ceil(right)); gx++){
				cells[gy][gx] = false;
			}
		}
	}
	// keep elevator cell walkable
	const el = ELEVATOR_POS[currentFloor()] || {x:50,y:55};
	const egx = Math.floor(el.x/100*GRID_W), egy = Math.floor(el.y/100*GRID_H);
	if(egx>=0&&egx<GRID_W&&egy>=0&&egy<GRID_H){ cells[egy][egx] = true; }
	grid = { cells, vb };
}

function placeUserMarker(){
	const svg = ensureSvg(); if(!svg) return;
	let g = svg.querySelector('#you-marker');
	if(!g){
		g = document.createElementNS('http://www.w3.org/2000/svg','g'); g.setAttribute('id','you-marker');
		const head = document.createElementNS('http://www.w3.org/2000/svg','circle'); head.setAttribute('r','1'); head.setAttribute('fill','#ffd166'); head.setAttribute('cy','-2');
		const body = document.createElementNS('http://www.w3.org/2000/svg','rect'); body.setAttribute('x','-0.7'); body.setAttribute('y','-1.5'); body.setAttribute('width','1.4'); body.setAttribute('height','3.2'); body.setAttribute('rx','0.5'); body.setAttribute('fill','#6ea8ff');
		g.appendChild(body); g.appendChild(head); svg.appendChild(g);
	}
	g.setAttribute('transform', `translate(${userPos.x} ${userPos.y})`);
}

function attachSvgClickForStart(){
	const svg = ensureSvg(); if(!svg) return;
	svg.onmousedown = (ev)=>{
		if(!setStartArmed) return;
		const pt = svg.createSVGPoint(); pt.x=ev.clientX; pt.y=ev.clientY; const ctm = svg.getScreenCTM(); if(!ctm) return;
		const loc = pt.matrixTransform(ctm.inverse()); const vb = svg.viewBox.baseVal;
		const xPct = (loc.x - vb.x)/vb.width*100, yPct = (loc.y - vb.y)/vb.height*100;
		userPos = { x: Math.max(0, Math.min(100, xPct)), y: Math.max(0, Math.min(100, yPct)) };
		placeUserMarker(); setStartArmed=false; btnSetStart?.classList.remove('pill--active');
	};
}

function clearRouteAndWalker(){
	const svg = ensureSvg(); if(!svg) return;
	if(walkerAnim.raf){ cancelAnimationFrame(walkerAnim.raf); walkerAnim.raf = 0; }
	svg.querySelectorAll('.route, .walker').forEach(n=>n.remove());
}

function aStar(fromPct, toPct){
	if(!grid) return [];
	const start = { x: Math.floor(fromPct.x/100*GRID_W), y: Math.floor(fromPct.y/100*GRID_H) };
	const goal = { x: Math.floor(toPct.x/100*GRID_W), y: Math.floor(toPct.y/100*GRID_H) };
	const cells = grid.cells;
	function key(p){ return `${p.x},${p.y}`; }
	function h(p){ return Math.abs(p.x-goal.x)+Math.abs(p.y-goal.y); }
	function neighbors(p){
		const dirs = [[1,0],[-1,0],[0,1],[0,-1]]; const out=[];
		for(const [dx,dy] of dirs){ const nx=p.x+dx, ny=p.y+dy; if(nx>=0&&nx<GRID_W&&ny>=0&&ny<GRID_H&&cells[ny][nx]) out.push({x:nx,y:ny}); }
		return out;
	}
	const open = new Map(); const gScore = new Map(); const fScore = new Map(); const came = new Map();
	open.set(key(start), start); gScore.set(key(start), 0); fScore.set(key(start), h(start));
	while(open.size){
		let currentK=null, current=null, best=Infinity;
		for(const [k,p] of open){ const f=fScore.get(k)??Infinity; if(f<best){ best=f; currentK=k; current=p; } }
		if(!current) break;
		if(current.x===goal.x && current.y===goal.y){
			const path=[]; let ck=currentK;
			while(ck){ const p = ck.split(',').map(Number); path.push({x:p[0], y:p[1]}); ck=came.get(ck); }
			path.reverse();
			return path;
		}
		open.delete(currentK);
		for(const nb of neighbors(current)){
			const nk = key(nb); const tentative = (gScore.get(currentK)??Infinity)+1;
			if(tentative < (gScore.get(nk)??Infinity)){
				came.set(nk, currentK); gScore.set(nk, tentative); fScore.set(nk, tentative + h(nb)); open.set(nk, nb);
			}
		}
	}
	return [];
}

function gridPathToPolyline(path){
	if(!grid || !path.length) return null;
	const pts = path.map(p=>{
		const xPct = (p.x+0.5)/GRID_W*100; const yPct = (p.y+0.5)/GRID_H*100; return `${xPct},${yPct}`;
	}).join(' ');
	const svg = ensureSvg(); if(!svg) return null;
	const poly = document.createElementNS('http://www.w3.org/2000/svg','polyline');
	poly.setAttribute('points', pts);
	poly.setAttribute('fill','none'); poly.setAttribute('stroke','#6ea8ff'); poly.setAttribute('stroke-width','0.8'); poly.setAttribute('stroke-dasharray','2 2'); poly.setAttribute('class','route');
	let offset=0; (function dash(){ if(!poly.isConnected) return; offset=(offset+0.6)%4; poly.setAttribute('stroke-dashoffset', String(offset)); requestAnimationFrame(dash); })();
	svg.appendChild(poly);
	return poly;
}

function animateWalkerAlong(path){
	return new Promise(resolve => {
		const svg = ensureSvg(); if(!svg || !path){ resolve(); return; }
		const walker = document.createElementNS('http://www.w3.org/2000/svg','g'); walker.setAttribute('class','walker');
		const head = document.createElementNS('http://www.w3.org/2000/svg','circle'); head.setAttribute('r','1'); head.setAttribute('fill','#ffd166'); head.setAttribute('cy','-2');
		const body = document.createElementNS('http://www.w3.org/2000/svg','rect'); body.setAttribute('x','-0.7'); body.setAttribute('y','-1.5'); body.setAttribute('width','1.4'); body.setAttribute('height','3.2'); body.setAttribute('rx','0.5'); body.setAttribute('fill','#6ea8ff');
		walker.appendChild(body); walker.appendChild(head); svg.appendChild(walker);
		const pts = path.getAttribute('points').trim().split(/\s+/).map(p=>p.split(',').map(parseFloat));
		let segs=[]; for(let i=0;i<pts.length-1;i++){ segs.push([pts[i], pts[i+1]]); }
		const lengths = segs.map(([a,b])=> Math.hypot(b[0]-a[0], b[1]-a[1])); const total = lengths.reduce((s,l)=>s+l,0);
		const speed = 12; let t0;
		function step(ts){ if(!t0) t0=ts; const dt=(ts-t0)/1000; let d=Math.min(total, dt*speed);
			let acc=0, idx=0; for(let i=0;i<lengths.length;i++){ if(acc+lengths[i]>=d){ idx=i; break; } acc+=lengths[i]; }
			const L=lengths[idx]||0.0001, seg=segs[idx]||segs[segs.length-1]; const r=Math.max(0,Math.min(1,(d-acc)/L));
			const x=seg[0][0]+(seg[1][0]-seg[0][0])*r; const y=seg[0][1]+(seg[1][1]-seg[0][1])*r; walker.setAttribute('transform',`translate(${x} ${y})`);
			walkerAnim.raf = requestAnimationFrame(total-d>0.01?step:()=>{ walker.remove(); resolve(); }); }
		walkerAnim.raf = requestAnimationFrame(step);
	});
}

function highlightLocation(coords){
	const svg = ensureSvg(); if(!svg) return; const marker=document.createElementNS('http://www.w3.org/2000/svg','circle');
	marker.setAttribute('cx', String(coords.x)); marker.setAttribute('cy', String(coords.y)); marker.setAttribute('r','2.8'); marker.setAttribute('fill','#7ef0c8'); marker.setAttribute('opacity','0.95'); marker.setAttribute('class','blip');
	svg.appendChild(marker); marker.animate([{transform:'scale(0.8)',opacity:0.6},{transform:'scale(1.4)',opacity:1},{transform:'scale(1.0)',opacity:0.9}],{duration:700,easing:'ease-out'});
}

function routeTo(to){
	clearRouteAndWalker();
	const pathCells = aStar(userPos, to);
	const poly = gridPathToPolyline(pathCells);
	if(poly){ animateWalkerAlong(poly); }
}

async function routeAcrossFloors(targetFloor, to){
	let startFloor = currentFloor(); if(targetFloor === startFloor){ return routeTo(to); }
	clearRouteAndWalker();
	const startConnector = ELEVATOR_POS[startFloor]||{x:50,y:55};
	let poly = gridPathToPolyline(aStar(userPos, startConnector)); if(poly) await animateWalkerAlong(poly);
	userPos = { ...startConnector }; placeUserMarker();
	const step = targetFloor>startFloor?1:-1;
	for(let f=startFloor+step; f!==targetFloor; f+=step){ floorSelect.value=String(f); await loadFloorSvg(f); userPos = { ...(ELEVATOR_POS[f]||{x:50,y:55}) }; placeUserMarker(); }
	floorSelect.value=String(targetFloor); await loadFloorSvg(targetFloor); userPos = { ...(ELEVATOR_POS[targetFloor]||{x:50,y:55}) }; placeUserMarker();
	highlightLocation(to);
	poly = gridPathToPolyline(aStar(userPos, to)); if(poly) await animateWalkerAlong(poly);
}

function startGeolocation(){ if(!navigator.geolocation){ alert('Geolocation not supported'); return; } alert('For indoor guidance, tap "Set Start on Map" and click your position on the floor plan.'); }

if(floorSelect){ loadFloorSvg(floorSelect.value); floorSelect.addEventListener('change', ()=> loadFloorSvg(floorSelect.value)); }
btnUseLocation?.addEventListener('click', startGeolocation);
btnSetStart?.addEventListener('click', ()=>{ setStartArmed=true; btnSetStart.classList.add('pill--active'); alert('Click on the map to set your start location.'); });

window.MapAPI = { loadFloorSvg, highlightLocation, routeTo, routeAcrossFloors };
